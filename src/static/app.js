/* Progress, spaced review, search, code buttons. Everything the learner saves stays in this browser. */
{
const root=document.documentElement.dataset.root||'',$=(q,e=document)=>e.querySelector(q),$$=(q,e=document)=>[...e.querySelectorAll(q)];
const KEY='blueprint-for-cs';let P={done:{},cards:{},notes:{},last:null};
try{P={...P,...JSON.parse(localStorage.getItem(KEY)||'{}')}}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(P))}catch(e){}};
const today=()=>{const d=new Date();return Math.floor((d-d.getTimezoneOffset()*6e4)/864e5)};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const load=f=>new Promise((ok,no)=>{const s=document.createElement('script');s.src=root+'assets/'+f;s.onload=ok;s.onerror=no;document.head.append(s)});
/* theme and quick view */
$$('[data-set]').forEach(r=>{const k=r.dataset.set,cur=()=>document.documentElement.dataset[k]||(k==='theme'?'light':''),mark=()=>$$('button',r).forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===cur()));mark();
  r.onclick=e=>{const b=e.target.closest('button');if(!b)return;P[k]=b.dataset.v;b.dataset.v?document.documentElement.dataset[k]=b.dataset.v:delete document.documentElement.dataset[k];save();mark()}});
document.addEventListener('click',e=>{const a=$('.aa[open]');if(a&&!a.contains(e.target))a.open=false});
const quick=$('#quick');if(quick){const set=()=>{document.body.classList.toggle('quick',!!P.quick);quick.setAttribute('aria-pressed',!!P.quick);quick.textContent=P.quick?'Full lesson':'Short version'};set();quick.onclick=()=>{P.quick=!P.quick;save();set()}}
/* progress */
function paint(){
  $$('[data-l]').forEach(e=>e.classList.toggle('is-done',!!P.done[e.dataset.l]));
  $$('[data-ls]').forEach(e=>{const L=e.dataset.ls.split(' '),n=L.filter(x=>P.done[x]).length;const b=$('.pbar i',e);if(b)b.style.width=100*n/L.length+'%';const t=$('.cnt',e);if(t)t.textContent=n?`${n} of ${L.length} done`:t.dataset.t||(t.dataset.t=t.textContent);if(e.classList.contains('st'))e.classList.toggle('is-done',n===L.length)});
  const d=$('#done');if(d){const on=!!P.done[d.dataset.id];d.setAttribute('aria-pressed',on);d.textContent=on?'Done':'Mark as done'}
  const due=$$('.due'),n=Object.values(P.cards).filter(c=>c.d<=today()).length;due.forEach(e=>e.textContent=n?`${n} question${n>1?'s':''} due today`:'No questions due today');
}
$('#done')?.addEventListener('click',e=>{const i=e.target.dataset.id;P.done[i]?delete P.done[i]:P.done[i]=today();save();paint()});
const page=document.body.dataset.lesson;if(page){P.last={u:document.body.dataset.url,t:document.body.dataset.title};save()}
const cont=$('#cont');if(cont&&P.last?.u&&/^[\w\-/.]+$/.test(P.last.u)){cont.href=root+P.last.u;cont.textContent='Continue: '+P.last.t}
const mn=$('#mynotes');if(mn){mn.value=P.notes[page]?.t||'';mn.oninput=()=>{mn.value.trim()?P.notes[page]={t:mn.value.slice(0,20000),u:P.last.u,n:P.last.t}:delete P.notes[page];save()}}
/* question cards, reviewed after 1, 3, 7, 16 and 35 days */
const GAP=[0,1,3,7,16,35];
function card(q){ // q = {i,q,a,n?,s?,u?} with trusted html from the site's own data
  const e=document.createElement('div');e.className='qa';e.innerHTML=`<p class="q">${q.q}</p><div class="ans" hidden><p>${q.a}</p>${q.n?`<p class="said"><b>Expect next:</b> ${q.n}</p>`:''}</div><div class="row"><button type="button" data-a="show">Show answer</button></div>`;wire(e,q.i);return e}
function wire(e,id){e.addEventListener('click',ev=>{const a=ev.target.dataset?.a;if(!a)return;const r=$('.row',e);
  if(a==='show'){$('.ans',e).hidden=false;r.innerHTML='<button type="button" class="yes" data-a="yes">I knew it</button><button type="button" class="no" data-a="no">Not yet</button>';r.firstChild.focus();return}
  const c=P.cards[id]||{b:0};c.b=a==='yes'?Math.min(5,c.b+1):0;c.d=today()+(a==='yes'?GAP[c.b]:1);P.cards[id]=c;save();r.innerHTML=`<span class="said">Comes back ${a==='yes'&&GAP[c.b]>1?`in ${GAP[c.b]} days`:'tomorrow'} in Practice.</span>`;paint();e.dispatchEvent(new CustomEvent('rated',{bubbles:true}))})}
$$('.qa[data-i]').forEach(e=>wire(e,e.dataset.i));
const an=$('#allnotes');if(an){const N=Object.values(P.notes);an.innerHTML=N.length?'':'<p class="muted">Notes you write at the end of a lesson are collected here.</p>';N.forEach(x=>{const d=document.createElement('div'),a=document.createElement('a'),t=document.createElement('p');d.className='qa';a.href=root+(/^[\w\-/.]+$/.test(x.u)?x.u:'');a.textContent=x.n;t.style.whiteSpace='pre-wrap';t.textContent=x.t;d.append(a,t);an.append(d)})}
/* practice page */
const deck=$('#deck');if(deck)load('cards.js').then(()=>{const C=window.CARDS,by=new Map(C.map(c=>[c.i,c]));let mode='due',sub='all',Q=[],k=0;
  const draw=()=>{deck.innerHTML='';if(k>=Q.length){deck.innerHTML=`<p class="lead">${Q.length?'That is the whole set. Well done.':mode==='due'?'Nothing is due. Answer questions in a lesson, or choose "Random questions".':'No cards here yet.'}</p>`;$('#pos').textContent='';return}$('#pos').textContent=`${k+1} of ${Q.length}`;const q=Q[k],e=card(q);deck.append(e);const p=document.createElement('p');p.innerHTML=`<a href="${root+q.u}">${esc(q.t)}</a>`;p.className='said';e.append(p);
    if(mode==='talk'){let s=120;const t=document.createElement('p');t.className='bigmsg';const f=()=>{if(!t.isConnected&&s<120)return clearInterval(T);t.textContent=`Say it aloud: ${s>0?`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`:'time is up'}`;s--};e.insertBefore(t,$('.ans',e));f();const T=setInterval(()=>{if(s<0||!t.isConnected)clearInterval(T);else f()},1000)}};
  const pick=()=>{let L=C.filter(c=>sub==='all'||c.s===sub);if(mode==='due')L=L.filter(c=>P.cards[c.i]&&P.cards[c.i].d<=today());else{L=L.filter(c=>mode==='talk'?c.k==='talk':c.k!=='talk');for(let i=L.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[L[i],L[j]]=[L[j],L[i]]}L=L.slice(0,20)}Q=L;k=0;draw()};
  $$('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;$$('[data-mode]').forEach(x=>x.setAttribute('aria-pressed',x===b));pick()});$('#sub').onchange=e=>{sub=e.target.value;pick()};
  deck.addEventListener('rated',()=>setTimeout(()=>{k++;draw();$('button',deck)?.focus()},700));$('#skip').onclick=()=>{if(k<Q.length){k++;draw()}};
  const known=Object.values(P.cards);$('#stat').textContent=`Lessons done: ${Object.keys(P.done).length}. Questions answered: ${known.length}. Known well: ${known.filter(c=>c.b>=3).length}.`;
  if(!known.some(c=>c.d<=today())){mode='mix';$$('[data-mode]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.mode==='mix'))}pick();
  $('#export').onclick=()=>{const t=$('#code');t.value=JSON.stringify(P);t.select();navigator.clipboard?.writeText(t.value).then(()=>$('#moved').textContent='Copied.',()=>$('#moved').textContent='Select the text and copy it.')};
  $('#import').onclick=()=>{try{const x=JSON.parse($('#code').value),ok=/^[\w\-]+$/;if(typeof x.done!=='object'||typeof x.cards!=='object')throw 0;Object.keys(x.done).filter(i=>ok.test(i)).forEach(i=>P.done[i]=+x.done[i]||today());Object.entries(x.cards).forEach(([i,c])=>{if(by.has(i)&&(!P.cards[i]||c.b>P.cards[i].b))P.cards[i]={b:Math.max(0,Math.min(5,c.b|0)),d:c.d|0}});Object.entries(x.notes||{}).forEach(([i,n])=>{if(ok.test(i)&&n&&typeof n.t==='string'&&!P.notes[i])P.notes[i]={t:n.t.slice(0,20000),u:String(n.u),n:String(n.n)}});save();paint();$('#moved').textContent='Progress added.'}catch(e){$('#moved').textContent='That text is not a progress code.'}};
});
/* roadmap: goal and planner */
const goal=$('#goal');if(goal){const st=$$('.st'),hrs=$('#hrs');const f=()=>{const o=goal.selectedOptions[0],M=o.dataset.m.split(' ');let h=0,l=0;st.forEach(s=>{const on=M.includes(s.dataset.m);s.classList.toggle('off',!on);if(on){const L=s.dataset.ls.split(' '),left=L.filter(x=>!P.done[x]).length/L.length;h+=s.dataset.h*left;l+=L.length}});$$('.line').forEach(u=>u.hidden=!u.querySelector('.st:not(.off)'));$$('.stage-h').forEach(u=>u.hidden=u.nextElementSibling.hidden);const w=Math.max(1,+hrs.value),wk=Math.ceil(h/w),d=new Date();d.setDate(d.getDate()+wk*7);$('#hv').textContent=w;$('#plan').textContent=h<1?'You have finished this route.':`${M.length} modules, ${l} lessons, about ${Math.round(h)} hours of study left. At ${w} hours a week you finish in about ${wk} week${wk>1?'s':''}, around ${d.toLocaleDateString('en-IN',{day:'numeric',month:'long',year:'numeric'})}.`;$('#abt').textContent=o.dataset.a;P.goal=goal.value;P.hrs=w;save()};
  if(P.hrs)hrs.value=P.hrs;const hs=window.SEC||location.hash.slice(1);if([...goal.options].some(o=>o.value===hs))goal.value=hs;else if(P.goal)goal.value=P.goal;goal.onchange=f;hrs.oninput=f;f()}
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
