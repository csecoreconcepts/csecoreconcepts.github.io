/* Simulation player. Each simulation is SIM.<id> = {
     t: title, d: one-line description,
     i: inputs [[key, label, default, type, ...]]  type: 's' text, 'l' list of whole numbers, 'n' slider (min, max), 'o' choice ([value,label]...)
     f(v): returns steps [[html, note], ...]          -> play / step controls
  or L(v): returns html                               -> redraws as inputs change
  or G: {s(v) state, b(state) buttons [[id,label,disabled]], a(state,id), h(state) html, n(state) note} -> the learner decides
}  Add a new simulation by adding one entry, then name it in content/sims.json. */
const SIM={};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cls=c=>c?' '+c:'';
/* drawing helpers: every one escapes its text */
const cells=(a,c={},p={},ix=1)=>`<div class="cells">${a.map((x,i)=>`<div class="cw"><span class="ptr">${esc(p[i]??'')}</span><b class="cell${cls(c[i])}">${esc(x)}</b>${ix?`<small>${i}</small>`:''}</div>`).join('')}</div>`;
const lab=(t,h)=>`<div class="lab"><span>${esc(t)}</span><div>${h}</div></div>`;
const kv=o=>`<div class="kv">${Object.entries(o).map(([k,v])=>`<span><small>${esc(k)}</small><b>${esc(v)}</b></span>`).join('')}</div>`;
const tbl=(h,r,c=()=>'')=>`<div class="scroll"><table class="grid">${h?`<thead><tr>${h.map(x=>`<th>${esc(x)}</th>`).join('')}</tr></thead>`:''}<tbody>${r.map((q,i)=>`<tr>${q.map((x,j)=>`<td class="${c(i,j)||''}">${esc(x)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const bars=(a,c={},max=Math.max(...a,1))=>`<div class="bars">${a.map((x,i)=>`<div class="bar${cls(c[i])}"><i style="height:calc((100% - 28px)*${Math.max(.02,x/max)})"></i><b>${esc(x)}</b></div>`).join('')}</div>`;
const hbar=(rows,max)=>{max=max||Math.max(...rows.map(r=>r[1]),1e-9);return `<div class="hbar">${rows.map(([l,v,t,c])=>`<div><span>${esc(l)}</span><i><u class="${c||''}" style="width:${Math.min(100,Math.max(.6,100*v/max))}%"></u></i><b>${esc(t??v)}</b></div>`).join('')}</div>`};
const chips=(a,c={})=>`<div class="chips">${a.length?a.map((x,i)=>`<b class="${c[i]||''}">${esc(x)}</b>`).join(''):'<em>empty</em>'}</div>`;
const lane=(rows,T)=>`<div class="lanes">${rows.map(([n,seg])=>`<div><span>${esc(n)}</span><i>${seg.map(([s,e,t,c])=>`<u class="${c||''}" style="left:${100*s/T}%;width:${100*(e-s)/T}%">${esc(t)}</u>`).join('')}</i></div>`).join('')}<div class="tick"><span></span><i><small>0</small><small>${esc(T)}</small></i></div></div>`;
const svg=(w,h,b)=>`<svg viewBox="0 0 ${w} ${h}" style="max-width:${w}px" role="img" aria-hidden="true"><defs><marker id="arh" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" class="arh"/></marker></defs>${b}</svg>`;
const node=(x,y,t,c='',r=19,sub='')=>`<g class="nd${cls(c)}"><circle cx="${x}" cy="${y}" r="${r}"/><text x="${x}" y="${y+5}">${esc(t)}</text>${sub!==''?`<text class="sub" x="${x}" y="${y+r+15}">${esc(sub)}</text>`:''}</g>`;
const edge=(a,b,t='',c='',dir=0,r=19)=>{const[x,y]=a,[X,Y]=b,L=Math.hypot(X-x,Y-y)||1,u=(X-x)/L,v=(Y-y)/L,x1=x+u*r,y1=y+v*r,x2=X-u*(r+(dir?5:0)),y2=Y-v*(r+(dir?5:0));
  return `<g class="eg${cls(c)}"><path d="M${x1} ${y1}L${x2} ${y2}"/>${dir?`<path class="hd" d="M${x2+u*4} ${y2+v*4}l${-u*10-v*5} ${-v*10+u*5}l${v*10} ${-u*10}z"/>`:''}${t!==''?`<text x="${(x+X)/2-v*11}" y="${(y+Y)/2+u*11+4}">${esc(t)}</text>`:''}</g>`};
const graph=(N,E,nc={},ec={},sub={},dir=0,w=560,h=250)=>svg(w,h,E.map((e,i)=>edge(N[e[0]],N[e[1]],e[2]??'',ec[i]||'',dir)).join('')+Object.keys(N).map(k=>node(...N[k],k,nc[k],19,sub[k]??'')).join(''));
const box=(x,y,w,h,t,c='')=>`<g class="bx${cls(c)}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="4"/><text x="${x+w/2}" y="${y+h/2+5}">${esc(t)}</text></g>`;
const seqs=(A,M,k)=>`<div class="seq" style="--n:${A.length}"><div class="act">${A.map(a=>`<b>${esc(a)}</b>`).join('')}</div>${M.slice(0,k).map(([s,e,l,,c],i)=>`<div class="msg ${s===e?'self':e>s?'r':'l'}${i===k-1?' new':''}${cls(c)}" style="--a:${Math.min(s,e)};--b:${Math.max(s,e)}"><span>${esc(l)}</span><i></i></div>`).join('')}</div>`;
/* sequence simulation from data: messages [from, to, label, explanation, class] */
const SEQ=(t,d,A,sets)=>{const many=!Array.isArray(sets);return {t,d,i:many?[['w','Scenario',Object.keys(sets)[0],'o',...Object.keys(sets).map(k=>[k,k])]]:[],f(v){const M=many?sets[v.w]:sets;return M.map((m,i)=>[seqs(A,M,i+1),m[3]])}}};
const ints=s=>String(s).split(/[\s,]+/).filter(x=>x!==''&&!isNaN(x)).map(Number).map(x=>Math.trunc(Math.max(-9999,Math.min(9999,x))));
{
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
function mount(el){
  const id=el.dataset.sim,S=SIM[id]; if(!S||el.querySelector('.stage'))return;
  const u=id.replace(/\W/g,''),k=`${u}-${mount.n=(mount.n||0)+1}`;
  const inp=(S.i||[]).map(([key,l,def,ty,...r])=>{const n=`${k}-${key}`;
    if(ty==='o')return `<label for="${n}">${esc(l)}<select id="${n}" data-k="${key}">${r.map(([a,b])=>`<option value="${esc(a)}"${a===def?' selected':''}>${esc(b)}</option>`).join('')}</select></label>`;
    if(ty==='n')return `<label for="${n}"><span>${esc(l)} <output>${def}</output></span><input type="range" id="${n}" data-k="${key}" min="${r[0]}" max="${r[1]}" step="${r[2]||1}" value="${def}"></label>`;
    return `<label for="${n}">${esc(l)}<input id="${n}" data-k="${key}" value="${esc(def)}" maxlength="${ty==='l'?60:r[0]||40}" autocomplete="off" spellcheck="false"></label>`}).join('');
  el.innerHTML=`<header><h3>${esc(S.t)}</h3><p>${esc(S.d)}</p></header>${inp?`<form class="inp">${inp}</form>`:''}<div class="stage" tabindex="-1"></div><p class="note" aria-live="polite"></p><div class="ctl"></div>`;
  const $=q=>el.querySelector(q),st=$('.stage'),nt=$('.note'),ct=$('.ctl');
  const vals=()=>{const v={};(S.i||[]).forEach(([key,,def,ty,...r])=>{const e=el.querySelector(`[data-k=${key}]`);let x=e.value;
    if(ty==='n'){x=+x;e.previousElementSibling.querySelector('output').textContent=x}
    if(ty==='l'){x=ints(x).slice(0,r[0]||12);if(!x.length)x=ints(def)}
    if(ty==='s'&&!x.trim()&&!r[1])x=String(def);v[key]=x});return v};
  let F=[],p=0,T=null,G=null;
  const stop=()=>{clearInterval(T);T=null;const b=$('[data-c=play]');if(b){b.textContent='Play';b.classList.remove('on')}};
  const show=()=>{st.innerHTML=F[p][0];nt.textContent=F[p][1];$('.pos').textContent=`${p+1} / ${F.length}`;$('[type=range].seek').value=p;$('[data-c=back]').disabled=!p;$('[data-c=next]').disabled=p>=F.length-1};
  const go=d=>{p=Math.max(0,Math.min(F.length-1,p+d));show();if(p===F.length-1)stop()};
  const gdraw=()=>{st.innerHTML=S.G.h(G);nt.textContent=S.G.n(G);ct.innerHTML=S.G.b(G).map(([a,l,x,c])=>`<button type="button" data-g="${esc(a)}" class="${c||''}"${x?' disabled':''}>${esc(l)}</button>`).join('')+'<button type="button" data-g="_reset" class="ghost">Start again</button>'};
  const run=()=>{stop();let v=vals();try{
    if(S.L){st.innerHTML=S.L(v);nt.textContent=S.n?S.n(v):'';nt.hidden=!S.n;ct.hidden=true}
    else if(S.G){G=S.G.s(v);gdraw()}
    else{F=S.f(v);p=0;$('.seek').max=F.length-1;show()}
  }catch(e){console.error(id,e);nt.hidden=false;nt.textContent='That input does not work here. Change it and try again.'}};
  if(S.f){ct.innerHTML=`<button type="button" data-c="back" aria-label="Previous step">Back</button><button type="button" data-c="play" class="go">Play</button><button type="button" data-c="next" aria-label="Next step">Next</button><input class="seek" type="range" min="0" value="0" aria-label="Step"><span class="pos"></span><label class="sp">Speed<select data-c="speed" aria-label="Speed"><option value="1600">slow</option><option value="900" selected>normal</option><option value="350">fast</option></select></label>`;
    const play=()=>{if(T)return stop();if(p===F.length-1)p=-1,go(1);const b=$('[data-c=play]');b.textContent='Pause';b.classList.add('on');T=setInterval(()=>go(1),+$('[data-c=speed]').value)};
    ct.addEventListener('click',e=>{const c=e.target.dataset?.c;if(c==='back'){stop();go(-1)}if(c==='next'){stop();go(1)}if(c==='play')play()});
    ct.addEventListener('input',e=>{if(e.target.classList.contains('seek')){stop();p=+e.target.value;show()}});
    ct.addEventListener('change',e=>{if(e.target.dataset.c==='speed'&&T){stop();play()}})}
  if(S.G)ct.addEventListener('click',e=>{const a=e.target.dataset?.g;if(!a)return;if(a==='_reset')G=S.G.s(vals());else S.G.a(G,a);gdraw()});
  const f=$('form');if(f){f.addEventListener('submit',e=>e.preventDefault());f.addEventListener('input',run)}
  run();
  if('auto' in el.dataset&&S.f&&!calm)$('[data-c=play]').click();
}
addEventListener('DOMContentLoaded',()=>document.querySelectorAll('[data-sim]').forEach(mount));
window.mountSim=mount;
}
