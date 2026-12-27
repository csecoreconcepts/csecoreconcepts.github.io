/* Messages to the person who runs the site. They go to the database, and only an admin can read them. */
{
const f=document.querySelector('#fb'),D=f.dataset,m=f.querySelector('.msg'),q=new URLSearchParams(location.search),t0=Date.now(),say=t=>m.textContent=t;
const at=q.get('page')||'';if(/^[\w\-/.]{1,120}$/.test(at))f.page.value=at;if(['mistake','idea','other'].includes(q.get('kind')))f.kind.value=q.get('kind');
f.onsubmit=async e=>{e.preventDefault();const b=f.querySelector('button');if(f.site2.value||Date.now()-t0<2500)return say('Thank you. We have your message.');b.disabled=true;say('Sending');
  try{const r=await fetch(D.url+'/rest/v1/rpc/send_feedback',{method:'POST',headers:{'Content-Type':'application/json',apikey:D.key},body:JSON.stringify({p_kind:f.kind.value,p_page:f.page.value,p_body:f.body.value}),signal:AbortSignal.timeout(20000)}),s=r.ok?await r.json():'';
    if(s==='ok'){f.body.value='';say('Thank you. We have your message.')}else say(s==='limit'?'You have sent five messages today. Please come back tomorrow.':s==='full'?'The box is full for today. Please try again tomorrow.':s==='invalid'?'Please write between 5 and 2,000 characters.':'That did not work. Please try again.')
  }catch(x){say('It could not be sent. Check your connection. If your message has code or a file path in it, describe that part in words.')}b.disabled=false};
}
