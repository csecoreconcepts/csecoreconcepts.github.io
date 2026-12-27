/* Sign in, and the same progress on every device. Loaded only when content/site.json names a Supabase project. */
{
const {P,paint,esc,root,$,$$,load,today}=KIT,D=document.currentScript.dataset,BASE='cse-base',AUTH='cse-auth';
const get=(s,k)=>{try{return JSON.parse(s.getItem(k))}catch(e){return null}},put=(s,k,v)=>{try{v===null?s.removeItem(k):s.setItem(k,JSON.stringify(v))}catch(e){}};
let user=null,client,wantPw=/[?&]set=password/.test(location.search);const subs=[];
const boot=()=>client??=load('supabase.js').then(()=>{const s=supabase.createClient(D.url,D.key,{auth:{flowType:'pkce',storageKey:AUTH}});s.auth.onAuthStateChange((e,x)=>{if(e==='PASSWORD_RECOVERY')wantPw=true;const was=user?.id;user=x?.user||null;if(e==='PASSWORD_RECOVERY'||was!==user?.id)setTimeout(()=>{show();const l=get(localStorage,BASE);if(user&&(l?.uid!==user.id||Date.now()-l.t>45e3))sync()})});return s});
const here=()=>location.origin+location.pathname,said=m=>/invalid login/i.test(m)?'That email and password do not match.':/already registered/i.test(m)?'This email already has an account. Sign in instead.':/not confirmed/i.test(m)?'Open the link in the email we sent you first.':/rate limit|too many/i.test(m)?'Too many tries. Please wait a few minutes.':m;
/* three-way merge: what changed here and what changed elsewhere are both kept, and something removed stays removed */
const SKIP=['theme','font','fs','lh','wd','lt','dk','quick'],isO=x=>!!x&&typeof x==='object'&&!Array.isArray(x);
const J=x=>x===undefined?'':JSON.stringify(x,(k,v)=>isO(v)?Object.fromEntries(Object.keys(v).sort().map(a=>[a,v[a]])):v);
const clash=(k,l,r)=>l===undefined?r:r===undefined?l:typeof l==='number'&&typeof r==='number'?Math.max(l,r):k==='cards'?(l.d>=r.d?l:r):k==='str'?l.map((x,i)=>Math.max(x,r[i]||0)):k==='notes'?((l.t||'').length>=(r.t||'').length?l:r):l;
const one=(k,b,l,r)=>J(l)===J(r)||J(r)===J(b)?l:J(l)===J(b)?r:clash(k,l,r);
const merge=(b,l,r)=>{const o={};for(const k of new Set([...Object.keys(l),...Object.keys(r)])){if(isO(l[k])||isO(r[k])){if(k==='last'){const v=one(k,b[k],l[k],r[k]);if(v)o[k]=v;continue}const B=b[k]||{},L=l[k]||{},R=r[k]||{};o[k]={};for(const i of new Set([...Object.keys(L),...Object.keys(R)])){const v=one(k,B[i],L[i],R[i]);if(v!==undefined)o[k][i]=v}}else{const v=one(k,b[k],l[k],r[k]);if(v!==undefined)o[k]=v}}return o};
const mine=()=>JSON.parse(JSON.stringify(Object.fromEntries(Object.entries(P).filter(([k])=>!SKIP.includes(k)))));
const FRESH=()=>({done:{},cards:{},notes:{},log:{},days:{},str:{},best:{},plan:{},can:{},last:null});
const apply=o=>{for(const k in P)if(!SKIP.includes(k))delete P[k];Object.assign(P,FRESH(),o);KIT.save(true);paint();const m=$('#mynotes'),l=document.body.dataset.lesson;if(m&&l&&document.activeElement!==m)m.value=P.notes[l]?.t||''};
let busy=null,again=false,timer;
async function sync(){if(!user)return;if(busy){again=true;return busy}
  busy=(async()=>{try{const s=await boot(),{data,error}=await s.from('progress').select('data').eq('user_id',user.id).maybeSingle();if(error)throw error;
    const b=get(localStorage,BASE)||{},other=b.uid&&b.uid!==user.id,r=data?.data||{},before=J(mine()),m=merge(other?{}:b.data||{},other?FRESH():mine(),r);if(m.last===undefined)m.last=null;if(J(m)!==before)apply(m);
    if(J(m)!==J(r)){const{error:e}=await s.from('progress').upsert({user_id:user.id,data:m,updated_at:new Date().toISOString()});if(e)throw e}
    put(localStorage,BASE,{uid:user.id,data:m,t:Date.now()})}catch(e){console.warn('Progress is saved here and will be sent later.',e.message)}})();
  await busy;busy=null;if(again){again=false;return sync()}}
addEventListener('cse-save',()=>{if(user){clearTimeout(timer);timer=setTimeout(sync,4000)}});
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'&&user&&timer){clearTimeout(timer);timer=0;sync()}});
/* who is here */
const face=$('#acct'),first=()=>(user?.user_metadata?.full_name||user?.user_metadata?.name||user?.email||'?').trim();
const show=()=>{if(face){face.classList.toggle('in',!!user);face.innerHTML=user?`<b aria-hidden="true">${esc(first()[0].toUpperCase())}</b>`:'<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 4-7 8-7s7 2 8 7"/></svg><span>Sign in</span>';face.setAttribute('aria-label',user?'Your account, '+first():'Sign in')}subs.forEach(f=>f(user));page()};
const google=async()=>{put(sessionStorage,'cse-back',1);const s=await boot(),{error}=await s.auth.signInWithOAuth({provider:'google',options:{redirectTo:here(),queryParams:{prompt:'select_account'}}});if(error)throw error};
const call=async(f,b)=>{const s=await boot(),{data}=await s.auth.getSession(),t=data.session?.access_token;return fetch(D.url+'/functions/v1/'+f,{method:'POST',headers:{'Content-Type':'application/json',apikey:D.key,Authorization:'Bearer '+(t||'')},body:JSON.stringify(b)})};
const out=async wipe=>{await sync();const s=await boot();await s.auth.signOut({scope:'local'});if(wipe){apply({});put(localStorage,BASE,null)}put(sessionStorage,'cse-chat',null)};
let trouble='';
const ready=(async()=>{const q=new URLSearchParams(location.search),back=q.has('code')||q.has('error');if(q.get('error'))trouble=q.get('error_description')||'Sign in was cancelled.';if(!back&&!localStorage.getItem(AUTH)){show();return null}
  try{const s=await boot(),{data}=await s.auth.getSession();user=data.session?.user||null;if(back&&!user&&!trouble)trouble='Sign in did not finish. Please try again.'}catch(e){trouble='Accounts cannot be reached now. Lessons and practice still work.'}
  if(back)history.replaceState(null,'',here()+(wantPw?'?set=password':'')+location.hash);show();return user})();
/* the sign in form, used on the account page and in the chat */
function form(e,why=''){const mail=D.email==='1';e.innerHTML=`${why?`<p>${why}</p>`:''}<button type="button" class="btn fill wide" data-g>Continue with Google</button>${mail?`<p class="or">or with email</p><form><label>Email<input type="email" name="m" autocomplete="email" required></label><label>Password<input type="password" name="p" autocomplete="current-password" minlength="8" required></label><div class="row"><button class="btn" name="in">Sign in</button><button class="btn" name="up">Create account</button></div><button type="button" class="txt" data-f>I forgot my password</button></form>`:''}<p class="msg" role="status">${esc(trouble)}</p><p class="muted sm">By signing in you accept the <a href="${root}privacy.html">privacy notes and rules</a>.</p>`;trouble='';
  const m=$('.msg',e),say=t=>m.textContent=t,f=$('form',e);$('[data-g]',e).onclick=()=>{say('Opening Google');google().catch(x=>say(said(x.message)))};if(!f)return;
  f.onsubmit=async ev=>{ev.preventDefault();const up=ev.submitter?.name==='up',email=f.m.value.trim(),password=f.p.value;say('One moment');try{const s=await boot(),{data,error}=up?await s.auth.signUp({email,password,options:{emailRedirectTo:here()}}):await s.auth.signInWithPassword({email,password});if(error)throw error;if(up&&!data.session)say('Almost there. Open the link in the email we sent you.')}catch(x){say(said(x.message))}};
  $('[data-f]',e).onclick=async()=>{if(!f.m.reportValidity())return;const s=await boot(),{error}=await s.auth.resetPasswordForEmail(f.m.value.trim(),{redirectTo:root===''?new URL('account.html?set=password',location.href).href:new URL(root+'account.html?set=password',location.href).href});say(error?said(error.message):'If this email has an account, a link is on its way.')}}
/* account page */
async function page(){const e=$('#account');if(!e)return;const ld=$('.lead');if(ld)ld.hidden=!!user;
  if(!user){e.innerHTML='<div class="signin"></div>';form(e.firstChild);return}
  if(wantPw){e.innerHTML='<form class="signin"><label>New password<input type="password" name="p" autocomplete="new-password" minlength="8" required></label><button class="btn fill">Save password</button><p class="msg" role="status"></p></form>';const f=e.firstChild;f.onsubmit=async v=>{v.preventDefault();const s=await boot(),{error}=await s.auth.updateUser({password:f.p.value});if(error)$('.msg',f).textContent=said(error.message);else{wantPw=false;history.replaceState(null,'',here());page()}};return}
  const n=Object.keys(P.done).length,due=Object.values(P.cards).filter(c=>c.d<=today()).length;
  e.innerHTML=`<div class="who"><h2></h2><p class="muted"></p></div><dl class="facts"><div><dt>Lessons done</dt><dd>${n}</dd></div><div><dt>Questions due today</dt><dd>${due}</dd></div><div><dt>Notes</dt><dd>${Object.keys(P.notes).length}</dd></div></dl><p>Your progress, notes and revision plan now follow you to any device where you sign in.</p>
<h2 class="h4">Name</h2><form id="nm" class="row"><input name="n" maxlength="80" aria-label="Name" required><button class="btn">Save</button></form>
<h2 class="h4">Your data</h2><div class="row"><button type="button" class="btn" id="dl">Download my data</button><button type="button" class="btn" id="dc">Delete my chats</button></div>
<h2 class="h4">Leave</h2><p><label class="tick"><input type="checkbox" id="wipe"> Also remove my progress from this browser. Use this on a shared computer.</label></p><div class="row"><button type="button" class="btn" id="so">Sign out</button><button type="button" class="btn" id="da">Delete my account</button></div>
<form id="sure" hidden><p><label>This removes your account, progress and chats from our server for good. Type DELETE to confirm.<input name="d" autocomplete="off"></label></p><button class="btn">Delete for good</button></form><p class="msg" role="status"></p><p id="adm" hidden><a href="admin.html">Admin page</a></p>`;
  const say=t=>$('.msg',e).textContent=t;$('.who h2',e).textContent=first();$('.who p',e).textContent=user.email||'';const s=await boot(),uid=user.id;
  s.from('profiles').select('name,role').eq('id',uid).maybeSingle().then(({data})=>{if(!data)return;if(data.name)$('.who h2',e).textContent=data.name;$('#nm',e).n.value=data.name;$('#adm',e).hidden=data.role!=='admin'});
  $('#nm',e).onsubmit=async v=>{v.preventDefault();const name=v.target.n.value.trim(),{error}=await s.from('profiles').update({name}).eq('id',uid);if(!error)$('.who h2',e).textContent=name;say(error?'That could not be saved. Please try again.':'Saved.')};
  $('#dl',e).onclick=async()=>{const[a,b]=await Promise.all([s.from('profiles').select('*'),s.from('messages').select('role,body,created_at').order('id')]);const l=document.createElement('a');l.href=URL.createObjectURL(new Blob([JSON.stringify({profile:a.data?.[0],email:user.email,progress:mine(),chats:b.data},null,1)],{type:'application/json'}));l.download='cse-concepts-my-data.json';l.click();say('Downloaded.')};
  $('#dc',e).onclick=async()=>{const{error}=await s.from('chats').delete().eq('user_id',uid);put(sessionStorage,'cse-chat',null);say(error?'That did not work. Please try again.':'Your chats are deleted.')};
  $('#so',e).onclick=()=>out($('#wipe',e).checked);$('#da',e).onclick=()=>{$('#sure',e).hidden=false;$('#sure input',e).focus()};
  $('#sure',e).onsubmit=async v=>{v.preventDefault();if(v.target.d.value.trim()!=='DELETE')return say('Type DELETE in capital letters.');say('Deleting');const r=await call('admin',{do:'delete-me'}).catch(()=>null);if(!r?.ok)return say('That did not work. Please try again.');user=null;clearTimeout(timer);await s.auth.signOut({scope:'local'}).catch(()=>{});put(localStorage,BASE,null);show()}}
window.ACCT={url:D.url,key:D.key,boot,ready,form,call,sync,user:()=>user,name:()=>first().split(/[ @]/)[0],on:f=>subs.push(f)};
/* the assistant itself is fetched when somebody opens it */
const ab=document.createElement('button');ab.type='button';ab.id='ask';ab.setAttribute('aria-controls','chat');ab.innerHTML='<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H10l-5 4v-4H4z"/></svg>Ask';
const go=async x=>{if(!window.ASK){ab.disabled=true;try{await load('chat.js')}finally{ab.disabled=false}}ASK.open(x)};
if(!document.body.dataset.quiet){document.body.append(ab);ab.onclick=()=>go();const st=get(sessionStorage,'cse-chat');if(get(sessionStorage,'cse-back')){put(sessionStorage,'cse-back',null);if(st?.open)ready.then(()=>go())}else if(st?.open&&innerWidth>=1120)ready.then(u=>u&&go({quiet:true}));
/* mark some text in a lesson and ask about it */
const pr=$('.prose');if(document.body.dataset.lesson&&pr){const m=document.createElement('button');m.type='button';m.id='asksel';m.hidden=true;m.textContent='Ask about this';document.body.append(m);let t;m.onpointerdown=e=>e.preventDefault();m.onclick=()=>{const x=t;m.hidden=true;getSelection().removeAllRanges();go({quote:x})};
  document.addEventListener('selectionchange',()=>{clearTimeout(m.w);m.w=setTimeout(()=>{const s=getSelection(),x=String(s).replace(/\s+/g,' ').trim();if(x.length<3||x.length>600||!s.rangeCount||!pr.contains(s.anchorNode)||!pr.contains(s.focusNode)||s.anchorNode.parentElement?.closest('textarea,[contenteditable]')){m.hidden=true;return}t=x;const r=s.getRangeAt(0).getBoundingClientRect();m.hidden=false;m.style.top=scrollY+r.bottom+8+'px';m.style.left=Math.min(innerWidth-150,Math.max(8,r.left+r.width/2-65))+'px'},250)})}}
}
