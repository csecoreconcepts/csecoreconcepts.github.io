/* Practice page: daily challenge, quick quiz, output, pairs, explain aloud, review. Uses the helpers in app.js. */
window.practice=()=>{const{P,save,today,rate,card,choice,mix,daily,load,esc,paint,root,$,$$}=window.KIT;
const lobby=$('#lobby'),play=$('#play'),deck=$('#deck'),pos=$('#pos'),tape=$('#ptape'),sub=$('#sub');let R=[],Q=[],k=0,mode='',clock,gen=0,ar='cs';const AN={cs:'Computer Science',ml:'Machine Learning'};
const NAME={daily:'Today’s challenge',quiz:'Quick quiz',code:'What does it print?',pairs:'Match the pairs',talk:'Explain it aloud',due:'Review'};
/* progress is a tape with a reading head, like the logo */
const cells=(e,A,h)=>e.innerHTML=A.map((x,i)=>`<i class="${x}${i===h?' head':''}"></i>`).join('');
const streak=()=>{let n=0,d=today();if(!P.days[d])d--;while(P.days[d]){n++;d--}return n};
const dd=n=>new Date(n*864e5);
function home(){gen++;clearInterval(clock);play.hidden=true;lobby.hidden=false;const t=today(),n=streak(),D=P.days[t];
  cells($('#week'),Array.from({length:7},(_,i)=>P.days[t-6+i]?'ok':''),6);$('#streak').textContent=n?`${n} day${n>1?'s':''} in a row${D?'.':'. Keep it going today.'}`:'Finish today’s challenge to start a streak.';
  $$('.daily').forEach(b=>{const x=P.dd?.[t]?.[b.dataset.a];$('em',b).textContent=x?`Done: ${x[0]} of ${x[1]}`:'Start'});
  /* 12 weeks, one square a day */
  const wd=(dd(t).getUTCDay()+6)%7,start=t-wd-77,mx=Math.max(8,...Object.values(P.log));let h='';for(let i=0;i<84;i++){const d=start+i,v=P.log[d]||0;h+=d>t?'<i class="no"></i>':`<i title="${dd(d).toLocaleDateString('en-IN',{day:'numeric',month:'short',timeZone:'UTC'})}: ${v} question${v===1?'':'s'}" style="--v:${v?Math.round(25+75*v/mx):0}%"></i>`}$('#heat').innerHTML=h;
  const A=Object.values(P.log).reduce((a,b)=>a+b,0);$('#stat').textContent=A?`${A} questions answered on ${Object.keys(P.log).length} day${Object.keys(P.log).length>1?'s':''}. ${Object.keys(P.done).length} lessons done.`:'Every question you answer fills in today’s square.';
  const C=window.COURSES||{},S=Object.entries(P.str).filter(([c])=>C[c]).sort((a,b)=>a[1][0]/a[1][1]-b[1][0]/b[1][1]);$('#strong').innerHTML=S.length?S.map(([c,[a,b]])=>`<div data-s="${esc(c)}"><span>${esc(C[c])}</span><u><i style="width:${100*a/b}%"></i></u><small>${a} of ${b} right</small></div>`).join('')+'<p class="muted">Weakest first, so you know where to go next.</p>':'<p class="muted">Answer a few questions and your weakest course will show up here first.</p>';paint()}
function start(m,L){mode=m;Q=L;k=0;R=L.map(()=>'');gen++;lobby.hidden=true;play.hidden=false;$('#pname').textContent=m==='daily'?AN[ar]:NAME[m];scrollTo(0,0);draw()}
const head=()=>{cells(tape,R,k<Q.length?k:-1);pos.textContent=k<Q.length?`${k+1} of ${Q.length}`:''};
function next(where){const b=document.createElement('button');b.type='button';b.className='btn fill';b.textContent=k+1<Q.length?'Next':'See the result';b.onclick=()=>{k++;draw()};where.append(b);b.focus({preventScroll:true})}
function draw(){clearInterval(clock);head();deck.innerHTML='';if(k>=Q.length)return end();const q=Q[k],g=gen;
  if(mode==='pairs')return pairs(q);
  if(q.o){const e=document.createElement('div');deck.append(e);choice(e,q,{where:window.COURSES[q.c],done:(ok,y)=>{R[k]=ok?'ok':'bad';head();next(y)}});return}
  const e=card(q);deck.append(e);
  if(mode==='talk'){$('.q',e).textContent='';$('.q',e).innerHTML=q.q;let s=120;const t=document.createElement('p');t.className='clock';const f=()=>t.textContent=s>0?`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`:'Time';f();e.prepend(t);const h=document.createElement('p');h.className='said';h.textContent='Say it out loud, as if someone asked you. Then compare.';$('.q',e).after(h);clock=setInterval(()=>{s--;f();if(s<=0)clearInterval(clock)},1000);e.addEventListener('click',x=>x.target.dataset.a==='show'&&clearInterval(clock),true)}
  const p=document.createElement('p');p.className='said';p.innerHTML=`<a href="${root+q.u}">${esc(q.t)}</a>`;e.append(p);
  e.addEventListener('rated',x=>{R[k]=x.detail?'ok':'bad';setTimeout(()=>{if(g===gen){k++;draw();$('button',deck)?.focus({preventScroll:true})}},650)})}
/* pairs: choose a term, then its meaning */
function pairs(q){const rows=mix(q.r).slice(0,5),T0=Date.now();let sel=null,left=5,miss=0;const e=document.createElement('div');e.className='pairs';
  e.innerHTML=`<p class="said">${esc(window.COURSES[q.c])}: ${esc(q.t)}</p><p class="q">Choose an idea, then what it means.</p><div class="pg"><div>${mix(rows.map((r,i)=>[r[0],i])).map(([t,i])=>`<button type="button" class="tm" data-i="${i}">${esc(t)}</button>`).join('')}</div><div>${mix(rows.map((r,i)=>[r[1],i])).map(([t,i])=>`<button type="button" class="mn" data-i="${i}">${esc(t)}</button>`).join('')}</div></div><p class="clock" aria-live="off">0 s</p><div class="why" hidden></div>`;deck.append(e);
  clock=setInterval(()=>$('.clock',e).textContent=Math.floor((Date.now()-T0)/1000)+' s',500);
  e.onclick=x=>{const b=x.target.closest('.pg button');if(!b||b.disabled)return;if(!sel||sel.className[0]===b.className[0]){sel?.setAttribute('aria-pressed',false);sel=b;b.setAttribute('aria-pressed',true);return}
    if(sel.dataset.i===b.dataset.i){[sel,b].forEach(z=>{z.disabled=true;z.setAttribute('aria-pressed',false);z.classList.add('ok')});sel=null;if(!--left){clearInterval(clock);const s=Math.max(1,Math.round((Date.now()-T0)/1000)),old=P.best.pairs;R[k]=miss?'half':'ok';P.log[today()]=(P.log[today()]||0)+1;if(!old||s+miss*5<old)P.best.pairs=s+miss*5;save();head();const w=$('.why',e);w.hidden=false;w.innerHTML=`<p><b>${s} seconds${miss?`, plus ${miss*5} for ${miss} wrong pair${miss>1?'s':''}`:', no mistakes'}.</b> ${old&&s+miss*5<old?'Your best so far.':P.best.pairs?`Your best is ${P.best.pairs}.`:''}</p><p class="said"><a href="${root+q.u}">Review sheet: ${esc(q.t)}</a></p>`;next(w)}}
    else{miss++;const z=[sel,b];z.forEach(y=>y.classList.add('bad'));sel.setAttribute('aria-pressed',false);sel=null;setTimeout(()=>z.forEach(y=>y.classList.remove('bad')),500)}}}
function end(){const g=R.filter(x=>x==='ok').length,n=Q.length;if(!n){deck.innerHTML=`<p class="lead">${mode==='due'?'Nothing is waiting for you today. That is a good sign.':'There is nothing here for this course yet. Try all courses.'}</p>`;return}
  if(mode==='daily'){const t=today(),d=P.dd?.[t]||{};if(!d[ar]){d[ar]=[g,n];P.dd={[t]:d};P.days[t]||=[g,n];save()}}const bad=Q.filter((q,i)=>R[i]==='bad'),seen=new Set();
  deck.innerHTML=`<div class="fin"><p class="score">${g} <span>of ${n}</span></p><p class="lead">${g===n?'All of them. Come back tomorrow for a new set.':g>=n*.7?'Strong. The ones you missed return tomorrow.':'Good practice. Mistakes are what this page is for, and they return tomorrow.'}</p>${bad.length?`<h3>Worth reading</h3><ul>${bad.filter(q=>!seen.has(q.u)&&seen.add(q.u)).map(q=>`<li><a href="${root+q.u}">${esc(q.t)}</a></li>`).join('')}</ul>`:''}<div class="row">${mode==='daily'?'<button type="button" class="btn fill" data-x="share">Copy my result</button>':'<button type="button" class="btn fill" data-x="more">Play again</button>'}<button type="button" class="btn" data-x="home">All practice</button><span id="cp" aria-live="polite"></span></div></div>`;
  deck.firstChild.onclick=e=>{const x=e.target.dataset.x;if(x==='home')home();if(x==='more')go(mode);if(x==='share'){const t=`CSE Concepts, ${AN[ar]}, ${new Date().toLocaleDateString('en-IN',{day:'numeric',month:'long'})}: ${g} of ${n}\n${R.map(r=>r==='ok'?'🟨':'⬛').join('')}\n${location.href.split('#')[0]}#daily`;navigator.clipboard?.writeText(t).then(()=>$('#cp').textContent='Copied.',()=>$('#cp').textContent=t)}}}
async function go(m,a){if(a)ar=a;const s=sub.value,ok=c=>s==='all'||c===s||window.AREAS[c]===s;await load1();if(m==='due'||m==='talk')await load2();
  if(m==='daily'){const d=daily(window.QS,ar)[0];return start(m,d)}
  if(m==='quiz')return start(m,mix(window.QS.filter(q=>ok(q.c)&&!q.code)).sort((a,b)=>(P.cards[a.i]?1:0)-(P.cards[b.i]?1:0)).slice(0,10));
  if(m==='code')return start(m,mix(window.QS.filter(q=>ok(q.c)&&q.code)).slice(0,8));
  if(m==='pairs')return start(m,mix(window.PAIRS.filter(q=>ok(q.c))).slice(0,3));
  const C=window.CARDS;if(m==='talk')return start(m,mix(C.filter(q=>q.k==='talk'&&ok(q.s))).slice(0,5));
  start(m,mix([...C.filter(q=>ok(q.s)),...window.QS.filter(q=>ok(q.c))].filter(q=>P.cards[q.i]?.d<=today())).slice(0,20))}
let a,b;const load1=()=>a??=load('questions.js'),load2=()=>b??=load('cards.js');
$$('[data-play]').forEach(x=>x.onclick=()=>go(x.dataset.play,x.dataset.a));$('#quit').onclick=home;
addEventListener('keydown',e=>{if(!deck.isConnected||play.hidden||e.ctrlKey||e.metaKey||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))return;const i='1234'.indexOf(e.key),j='abcd'.indexOf(e.key.toLowerCase()),n=i<0?j:i;if(n>=0){const z=$$('.opts4 button',deck)[n];if(z){e.preventDefault();e.stopImmediatePropagation();if(!z.disabled)z.click()}}},true);
load1().then(()=>{home();const h=window.SEC||location.hash.slice(1);if(h==='daily')go('daily',P.last?.a||'cs');else if([...sub.options].some(o=>o.value===h))sub.value=h});
$('#export').onclick=()=>{const t=$('#code');t.value=JSON.stringify(P);t.select();navigator.clipboard?.writeText(t.value).then(()=>$('#moved').textContent='Copied.',()=>$('#moved').textContent='Select the text and copy it.')};
$('#import').onclick=()=>{try{const x=JSON.parse($('#code').value),ok=/^[\w\-]+$/,I=v=>Math.max(0,v|0);if(typeof x.done!=='object'||typeof x.cards!=='object')throw 0;for(const i in x.done)if(ok.test(i))P.done[i]=+x.done[i]||today();
  for(const i in x.cards){const c=x.cards[i];if(ok.test(i)&&(!P.cards[i]||c.b>P.cards[i].b))P.cards[i]={b:Math.min(5,I(c.b)),d:I(c.d)}}
  for(const i in x.notes||{}){const n=x.notes[i];if(ok.test(i)&&n&&typeof n.t==='string'&&!P.notes[i])P.notes[i]={t:n.t.slice(0,20000),u:String(n.u),n:String(n.n)}}
  for(const d in x.log||{})if(/^\d+$/.test(d))P.log[d]=Math.max(P.log[d]||0,I(x.log[d]));for(const d in x.days||{})if(/^\d+$/.test(d)&&!P.days[d]&&Array.isArray(x.days[d]))P.days[d]=[I(x.days[d][0]),I(x.days[d][1])];
  for(const c in x.str||{})if(ok.test(c)&&Array.isArray(x.str[c])&&(P.str[c]?.[1]||0)<x.str[c][1])P.str[c]=[I(x.str[c][0]),I(x.str[c][1])];for(const c in x.plan||{}){const p=x.plan[c];if(ok.test(c)&&p&&(!P.plan[c]||I(p.n)>P.plan[c].n))P.plan[c]={s:I(p.s),n:Math.min(5,I(p.n))}}for(const c in x.can||{})if(ok.test(c))P.can[c]=I(x.can[c]);save();home();$('#moved').textContent='Progress added.'}catch(e){$('#moved').textContent='That text is not a progress code.'}};
};
