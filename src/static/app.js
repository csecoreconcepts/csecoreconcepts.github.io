/* Progress, spaced review, search, code buttons. Everything the learner saves stays in this browser. */
{
const root=document.documentElement.dataset.root||'',$=(q,e=document)=>e.querySelector(q),$$=(q,e=document)=>[...e.querySelectorAll(q)];
const KEY='blueprint-for-cs';let P={done:{},cards:{},notes:{},log:{},days:{},str:{},best:{},plan:{},can:{},last:null};
try{P={...P,...JSON.parse(localStorage.getItem(KEY)||'{}')}}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(P))}catch(e){}};
const today=()=>{const d=new Date();return Math.floor((d-d.getTimezoneOffset()*6e4)/864e5)};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const load=f=>new Promise((ok,no)=>{const s=document.createElement('script');s.src=root+'assets/'+f;s.onload=ok;s.onerror=no;document.head.append(s)});
/* display: page colour, font, size, spacing, line length */
const H=document.documentElement,panel=$('#display'),dsp=$('#dsp'),DARK=['dark','black'],isDark=()=>DARK.includes(P.theme)||(P.theme==='auto'&&matchMedia('(prefers-color-scheme:dark)').matches);
const look=()=>{for(const k of['theme','font','lh','wd'])P[k]?H.dataset[k]=P[k]:delete H.dataset[k];P.fs?H.style.setProperty('--fs',P.fs+'px'):H.style.removeProperty('--fs');
  $$('[data-set]').forEach(r=>$$('button',r).forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===(P[r.dataset.set]||(r.dataset.set==='theme'?'light':'')))));$('#mode')?.setAttribute('aria-pressed',isDark());const z=$('#fsz');if(z)z.value=P.fs||parseFloat(getComputedStyle(H).getPropertyValue('--fs'));const m=$('meta[name=theme-color]');if(m)m.content=getComputedStyle(document.body).backgroundColor};
$$('[data-set]').forEach(r=>r.onclick=e=>{const b=e.target.closest('button');if(!b)return;P[r.dataset.set]=b.dataset.v;if(r.dataset.set==='theme')DARK.includes(b.dataset.v)?P.dk=b.dataset.v:b.dataset.v!=='auto'&&(P.lt=b.dataset.v);save();look()});
const flip=()=>{P.theme=isDark()?P.lt||'light':P.dk||'dark';save();look()};$('#mode')?.addEventListener('click',flip);
$('#fsz')?.addEventListener('input',e=>{P.fs=+e.target.value;save();look()});$('#dreset')?.addEventListener('click',()=>{for(const k of['theme','font','fs','lh','wd','lt','dk'])delete P[k];save();look()});
const shut=()=>{panel.hidden=true;dsp.setAttribute('aria-expanded',false)};dsp?.addEventListener('click',()=>{panel.hidden=!panel.hidden;dsp.setAttribute('aria-expanded',!panel.hidden)});
if(panel){const here=panel;document.addEventListener('click',e=>{if(here.isConnected&&!here.hidden&&!here.contains(e.target)&&!dsp.contains(e.target))shut()});addEventListener('keydown',e=>{if(!here.isConnected)return;if(e.key==='Escape'&&!here.hidden){shut();dsp.focus()}if(e.key==='d'&&!e.altKey&&!e.ctrlKey&&!e.metaKey&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)&&!$('dialog[open]'))flip()});look()}
const quick=$('#quick');if(quick){const set=()=>{document.body.classList.toggle('quick',!!P.quick);quick.setAttribute('aria-pressed',!!P.quick);quick.textContent=P.quick?'Full lesson':'Short version'};set();quick.onclick=()=>{P.quick=!P.quick;save();set()}}
/* progress */
function paint(){
  $$('[data-l]').forEach(e=>e.classList.toggle('is-done',!!P.done[e.dataset.l]));
  $$('[data-ls]').forEach(e=>{const L=e.dataset.ls.split(' '),n=L.filter(x=>P.done[x]).length;const b=$('.pbar i',e);if(b)b.style.width=100*n/L.length+'%';const t=$('.cnt',e);if(t){t.dataset.t||=t.textContent;t.textContent=n?`${n} of ${L.length} lessons done`:t.dataset.t}e.classList.toggle('begun',n>0);if(e.classList.contains('st'))e.classList.toggle('is-done',n===L.length)});
  const d=$('#done');if(d){const on=!!P.done[d.dataset.id];d.setAttribute('aria-pressed',on);d.textContent=on?'Done':'Mark as done'}
  const due=$$('.due'),n=Object.values(P.cards).filter(c=>c.d<=today()).length;due.forEach(e=>e.textContent=n?`${n} question${n>1?'s':''} waiting for you today.`:'Nothing is due. Questions you miss will come back here.');
}
$('#done')?.addEventListener('click',e=>{const i=e.target.dataset.id;P.done[i]?delete P.done[i]:P.done[i]=today();save();paint()});
const page=document.body.dataset.lesson;if(page){P.last={u:document.body.dataset.url,t:document.body.dataset.title};save()}
const cont=$('#cont');if(cont&&P.last?.u&&/^[\w\-/.]+$/.test(P.last.u)){cont.href=root+P.last.u;cont.textContent='Continue: '+P.last.t}
const cs=$('#cstart');if(cs){const o=cs.dataset.order.split(' ').map(x=>x.split(':')),n=o.find(x=>!P.done[x[0]]);if(!n)cs.textContent='Read it again';else if(n!==o[0]){cs.href=n[1]+'.html';cs.textContent='Continue the course'}}
const mn=$('#mynotes');if(mn){mn.value=P.notes[page]?.t||'';mn.oninput=()=>{mn.value.trim()?P.notes[page]={t:mn.value.slice(0,20000),u:P.last.u,n:P.last.t}:delete P.notes[page];save()}}
/* questions: what you miss returns the next day, what you know after 1, 3, 7, 16 and 35 days */
const GAP=[0,1,3,7,16,35];
const rate=(id,ok,course)=>{const c=P.cards[id]||{b:0};c.b=ok?Math.min(5,c.b+1):0;c.d=today()+(ok?GAP[c.b]:1);P.cards[id]=c;const t=today();P.log[t]=(P.log[t]||0)+1;if(course){const s=P.str[course]||=[0,0];s[0]+=ok?1:0;s[1]++}save();paint();return ok&&GAP[c.b]>1?`in ${GAP[c.b]} days`:'tomorrow'};
function card(q){ // trusted html from the site's own data
  const e=document.createElement('div');e.className='qa';e.innerHTML=`<p class="q">${q.q}</p><div class="ans" hidden><p>${q.a}</p>${q.n?`<p class="said"><b>Expect next:</b> ${q.n}</p>`:''}</div><div class="row"><button type="button" data-a="show">Show answer</button></div>`;wire(e,q.i,q.s);return e}
function wire(e,id,course=document.body.dataset.s){e.addEventListener('click',ev=>{const a=ev.target.dataset?.a;if(!a)return;const r=$('.row',e);
  if(a==='show'){$('.ans',e).hidden=false;r.innerHTML='<button type="button" class="yes" data-a="yes">I knew it</button><button type="button" class="no" data-a="no">Not yet</button>';r.firstChild.focus();return}
  const w=rate(id,a==='yes',course);r.innerHTML=`<span class="said">Comes back ${w} in Practice.</span>`;e.dispatchEvent(new CustomEvent('rated',{bubbles:true,detail:a==='yes'}))})}
const mix=(a,r=Math.random)=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
/* one choice question; the right answer is first in the data and is shuffled here */
function choice(e,q,o={}){e.classList.add('mcq');e.innerHTML=`${o.where?`<p class="said">${esc(o.where)}</p>`:''}<p class="q">${esc(q.q)}</p>${q.code?`<pre tabindex="0"><code>${esc(q.code)}</code></pre>`:''}<div class="opts4${q.o.every(x=>x.length<16)?' short':''}">${mix(q.o.map((t,k)=>[t,k]),o.rnd).map(([t,k],n)=>`<button type="button" data-k="${k}"><i>${'ABCD'[n]}</i><span>${esc(t)}</span></button>`).join('')}</div><div class="why" hidden></div>`;
  $('.opts4',e).onclick=ev=>{const b=ev.target.closest('button');if(!b||e.dataset.did)return;e.dataset.did=1;const ok=b.dataset.k==='0';$$('.opts4 button',e).forEach(x=>{x.disabled=true;if(x.dataset.k==='0')x.classList.add('right');else if(x===b)x.classList.add('wrong')});const w=rate(q.i,ok,q.c),y=$('.why',e);y.hidden=false;y.innerHTML=`<p><b>${ok?'Yes.':'Not quite.'}</b> ${esc(q.w)}</p><p class="said">${ok?'':`Comes back ${w}. `}${o.link===false?'':`<a href="${root+q.u}">Lesson: ${esc(q.t)}</a>`}</p>`;o.done?.(ok,y)}}
$$('.mcq[data-q]').forEach(e=>choice(e,JSON.parse(e.dataset.q),{link:false}));
const daily=(QS,day=today())=>{let s=day*2654435761>>>0;const r=()=>{s=s+0x6D2B79F5>>>0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},seen={},out=[];for(const q of mix(QS,r)){if((seen[q.c]||0)>=1)continue;seen[q.c]=1;out.push(q);if(out.length===8)break}return[out,r]};
const oh=$('#onehome');if(oh)load('questions.js').then(()=>{const[q]=daily(window.QS);choice(oh,q.find(x=>!x.code)||q[0],{where:window.COURSES[q.find(x=>!x.code).c]})});
/* home page: change the simulation */
const tabs=$('.tabs');if(tabs)tabs.onclick=async e=>{const b=e.target.closest('button');if(!b)return;$$('button',tabs).forEach(x=>x.setAttribute('aria-pressed',x===b));if(!$(`script[src$="${b.dataset.f}"]`))await load('sims/'+b.dataset.f);const o=$('.demo .sim'),n=document.createElement('div');n.className='sim';n.dataset.sim=b.dataset.demo;n.dataset.auto='';n.innerHTML=`<header><h3>${b.dataset.t}</h3><p>${b.dataset.d}</p></header>`;o.replaceWith(n);mountSim(n)};
$$('.qa[data-i]').forEach(e=>wire(e,e.dataset.i));
const an=$('#allnotes');if(an){const N=Object.values(P.notes);an.innerHTML=N.length?'':'<p class="muted">Notes you write at the end of a lesson are collected here.</p>';N.forEach(x=>{const d=document.createElement('div'),a=document.createElement('a'),t=document.createElement('p');d.className='qa';a.href=root+(/^[\w\-/.]+$/.test(x.u)?x.u:'');a.textContent=x.n;t.style.whiteSpace='pre-wrap';t.textContent=x.t;d.append(a,t);an.append(d)})}
/* handbooks: five revisions after 1, 3, 7, 16 and 35 days, recall mode, outcomes */
const RD=[1,3,7,16,35],dstr=(d,o={day:'numeric',month:'short'})=>new Date(d*864e5).toLocaleDateString('en-IN',{...o,timeZone:'UTC'}),due=c=>{const p=P.plan[c];return p&&p.n<5&&p.s+RD[p.n]<=today()};
const drawPlan=(ol,c)=>{const p=P.plan[c];[...ol.children].forEach((e,i)=>{e.className=p?(i<p.n?'ok':i===p.n?'head':''):'';if(!ol.classList.contains('mini'))e.innerHTML=p?`<span>${dstr(p.s+RD[i])}</span>`:`<span>day ${RD[i]}</span>`})};
$$('[data-plan]').forEach(o=>drawPlan(o,o.dataset.plan));
const pl=$('#plan5');if(pl){const c=pl.dataset.c,go=$('#pgo'),f=()=>{const p=P.plan[c];drawPlan($('.days',pl),c);go.hidden=false;if(!p){go.textContent='Start my plan today';$('#pmsg').textContent='Read it today, then return after 1, 3, 7, 16 and 35 days.'}else if(p.n>=5){$('#pmsg').textContent='All five done. A look every few months will keep it.';go.textContent='Start again'}else if(due(c)){$('#pmsg').textContent=`Revision ${p.n+1} is due. Hide the answers and go through it once.`;go.textContent='I revised it today'}else{$('#pmsg').textContent=`Next revision: ${dstr(p.s+RD[p.n],{weekday:'long',day:'numeric',month:'long'})}.`;go.hidden=true}};
  go.onclick=()=>{const p=P.plan[c],t=today();if(!p||p.n>=5)P.plan[c]={s:t,n:0};else{const late=t-(p.s+RD[p.n]);if(late>0)p.s+=late;p.n++}save();f()};f()}
const hd=$('#hbdue');if(hd){const N={};$$('.hbl').forEach(a=>N[a.parentNode.dataset.s]=a);const show=()=>{const A=Object.keys(P.plan).filter(due);if(!A.length)return;const nm=c=>window.COURSES?.[c]||$('b',N[c])?.textContent;hd.hidden=false;hd.textContent='Due today: ';A.filter(nm).forEach((c,i)=>{const a=document.createElement('a');a.href=N[c]?N[c].getAttribute('href'):root+'handbooks.html';a.textContent=nm(c);hd.append(i?', ':'',a)});hd.append('. Ten minutes each.')};window.practice&&$('#lobby')?load('questions.js').then(show):show()}
const rc=$('#recall');if(rc){const hb=$('.hb');const A=$$('.a',hb);rc.onclick=()=>{const on=hb.classList.toggle('hide');rc.setAttribute('aria-pressed',on);rc.textContent=on?'Show the answers':'Hide the answers';A.forEach(a=>{a.classList.remove('seen');if(on){a.tabIndex=0;a.setAttribute('role','button');a.setAttribute('aria-label','Hidden answer. Press to show.')}else for(const k of['tabindex','role','aria-label'])a.removeAttribute(k)})};
  const see=e=>{const a=e.target.closest('.a');if(a&&hb.classList.contains('hide')&&!a.classList.contains('seen')){a.classList.add('seen');a.removeAttribute('aria-label');a.removeAttribute('role');e.preventDefault()}};hb.addEventListener('click',see);hb.addEventListener('keydown',e=>(e.key==='Enter'||e.key===' ')&&see(e))}
$$('[data-can]').forEach(x=>{x.checked=!!P.can[x.dataset.can];x.onchange=()=>{if(x.checked)P.can[x.dataset.can]=today();else delete P.can[x.dataset.can];save()}});
/* the practice page builds on these */
window.KIT={P,save,today,rate,card,choice,mix,daily,load,esc,paint,root,$,$$};if($('#lobby'))window.practice?.();
/* paths: goal and planner */
const goals=$('.goals');if(goals){const st=$$('.st'),line=$('.line'),hrs=$('#hrs'),R=$$('input',goals);const f=()=>{const o=R.find(x=>x.checked)||R[0],M=o.dataset.m.split(' ');let h=0,l=0;st.forEach(s=>{const k=M.indexOf(s.dataset.m);s.classList.toggle('off',k<0);if(k>=0){s.style.order=k;const L=s.dataset.ls.split(' ');h+=s.dataset.h*L.filter(x=>!P.done[x]).length/L.length;l+=L.length}});M.forEach(m=>line.append(st.find(s=>s.dataset.m===m)));const w=Math.max(1,+hrs.value),wk=Math.ceil(h/w),d=new Date();d.setDate(d.getDate()+wk*7);$('#hv').textContent=w;$('#plan').textContent=h<1?'You have finished this path.':`${l} lessons and about ${Math.round(h)} hours left, exercises included. You would finish in ${wk} week${wk>1?'s':''}, around ${d.toLocaleDateString('en-IN',{day:'numeric',month:'long',year:'numeric'})}.`;P.goal=o.value;P.hrs=w;save()};
  if(P.hrs)hrs.value=P.hrs;const want=window.SEC||location.hash.slice(1),r=R.find(x=>x.value===want)||R.find(x=>x.value===P.goal);if(r)r.checked=true;goals.onchange=f;hrs.oninput=f;f()}
/* simulation list filter */
const sf=$('#sf');if(sf)sf.oninput=()=>{const q=sf.value.toLowerCase().trim();$$('.simlist a').forEach(a=>a.hidden=q&&!a.textContent.toLowerCase().includes(q));$$('.simg').forEach(g=>g.hidden=![...g.querySelectorAll('a')].some(a=>!a.hidden))};
/* code */
$$('.code').forEach(c=>{const pre=$('pre',c),cap=$('figcaption',c);if(!cap)return;const b=document.createElement('button');b.type='button';b.textContent='Copy';b.onclick=()=>navigator.clipboard.writeText(pre.textContent).then(()=>{b.textContent='Copied';setTimeout(()=>b.textContent='Copy',1500)},()=>{getSelection().selectAllChildren(pre);b.textContent='Selected'});cap.append(b);
  if('run' in c.dataset){const L={cpp:['c++','g142','-std=c++20 -O2 -pthread'],python:['python','python312',''],java:['java','java2700','']}[c.dataset.lang],a=document.createElement('a');a.textContent='Edit and run ↗';a.target='_blank';a.rel='noopener';a.title='Opens this program in Compiler Explorer';
    const src=$('.full',c)?.textContent.replace(/<\\\//g,'</')||pre.textContent,s0=c.dataset.lang==='java'?src.replace(/^public class/m,'class'):src,s=JSON.stringify({sessions:[{id:1,language:L[0],source:s0,compilers:[],executors:[{arguments:'',stdin:'',compiler:{id:L[1],libs:[],options:L[2]}}]}]}).replace(/[\u007F-\uFFFF]/g,x=>'\\u'+x.charCodeAt(0).toString(16).padStart(4,'0'));
    a.href='https://godbolt.org/clientstate/'+encodeURIComponent(btoa(s));cap.append(a)}});
/* video, loaded only when asked */
$('#watch')?.addEventListener('click',e=>{const f=document.createElement('iframe');f.className='vid';f.allowFullscreen=true;f.allow='autoplay; encrypted-media; picture-in-picture';f.title='Lesson video';f.src='https://www.youtube-nocookie.com/embed/'+e.target.dataset.v+'?autoplay=1';e.target.replaceWith(f)});
/* contents list follows the page */
const tl=$$('.toc nav a[href^="#"]');if(tl.length&&'IntersectionObserver' in window){const io=new IntersectionObserver(E=>E.forEach(x=>{if(x.isIntersecting)tl.forEach(a=>a.classList.toggle('on',a.hash==='#'+x.target.id))}),{rootMargin:'-15% 0px -75%'});tl.forEach(a=>{const t=document.getElementById(a.hash.slice(1));if(t)io.observe(t)})}
/* arrow keys turn the page */
addEventListener('keydown',e=>{if(e.altKey||e.ctrlKey||e.metaKey||/INPUT|TEXTAREA|SELECT|BUTTON/.test(document.activeElement.tagName)||$('dialog[open]'))return;const a=e.key==='ArrowRight'?$('.pager .nx'):e.key==='ArrowLeft'?$('.pager a:not(.nx)'):null;if(a)a.click()});
/* lessons you have opened can be read again without a connection */
if('serviceWorker' in navigator&&$('link[rel=manifest]')&&location.protocol==='https:')navigator.serviceWorker.register(root+'sw.js').catch(()=>{});
/* search */
const dlg=$('#search'),si=$('#si'),hits=$('#hits');let ready;
const find=()=>{const T=si.value.toLowerCase().split(/\s+/).filter(Boolean);if(!T.length||!window.INDEX){hits.innerHTML='';return}const R=[];for(const x of INDEX){let s=0;const t=x.t.toLowerCase(),b=x.x.toLowerCase();for(const w of T){const a=t.includes(w),c=b.includes(w);if(!a&&!c){s=-1;break}s+=a?(t.startsWith(w)?6:4):1}if(s>0)R.push([s+(x.k||0),x])}R.sort((a,b)=>b[0]-a[0]);hits.innerHTML=R.slice(0,14).map(([,x])=>`<a href="${root+x.u}"><b>${esc(x.t)}</b><small>${esc(x.w)}</small></a>`).join('')||'<p style="padding:0 18px">Nothing found. Try one simpler word.</p>'};
const open=()=>{dlg.showModal();si.focus();ready??=load('index.js').then(find)};$$('.sbtn').forEach(b=>b.onclick=open);
addEventListener('keydown',e=>{if(!dlg.isConnected)return;if((e.key==='k'&&(e.ctrlKey||e.metaKey))||(e.key==='/'&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))){e.preventDefault();if(!dlg.open)open()}});
si?.addEventListener('input',find);$('form',dlg)?.addEventListener('submit',e=>{e.preventDefault();$('a',hits)?.click()});$('#sx')?.addEventListener('click',()=>dlg.close());dlg?.addEventListener('click',e=>{if(e.target===dlg||e.target.closest('#hits a'))dlg.close()});
paint();
}
