// node src/checksims.js : parses every simulation, runs defaults, every option and random inputs, prints last notes
const fs=require('fs'),path=require('path');const D=path.join(__dirname,'static');
global.matchMedia=()=>({matches:false});global.addEventListener=()=>{};global.window={};
let ok=true;const files=fs.readdirSync(D+'/sims').sort();
let src=fs.readFileSync(D+'/sim.js','utf8');
for(const f of files){const t=fs.readFileSync(D+'/sims/'+f,'utf8');try{new Function(src+t)}catch(e){ok=false;const{execSync}=require('child_process');fs.writeFileSync('/tmp/'+f,src+t);try{execSync('node --check /tmp/'+f,{stdio:'pipe'})}catch(x){console.log(f,String(x.stderr).split('\n').slice(0,3).map(l=>l.slice(0,160)).join('\n'),String(x.stderr).match(/SyntaxError.*/)?.[0])}}}
if(!ok)process.exit(1);
(0,eval)(src+files.map(f=>fs.readFileSync(D+'/sims/'+f,'utf8')).join('\n')+';global.SIM=SIM;global.ints=ints');
const R=(a,b)=>a+Math.floor(Math.random()*(b-a+1));
const def=S=>Object.fromEntries((S.i||[]).map(([k,,d,t])=>[k,t==='l'?ints(d):d]));
const rnd=S=>Object.fromEntries((S.i||[]).map(([k,,d,t,...r])=>[k,t==='l'?Array.from({length:R(1,r[0]||12)},()=>R(-5,40)):t==='n'?R(0,Math.floor((r[1]-r[0])/(r[2]||1)))*(r[2]||1)+r[0]:t==='o'?r[R(0,r.length-1)][0]:Math.random()<.4?d:Array.from({length:R(1,Math.min(r[0]||40,14))},()=>'abc AB 12,.-<'[R(0,12)]).join('').trim()||'a']));
const run=(id,S,v)=>{let F;if(S.L)F=[[S.L(v),S.n?S.n(v):'']];else if(S.f)F=S.f(v);else{const g=S.G.s(v);F=[[S.G.h(g),S.G.n(g)]];for(let q=0;q<40;q++){const b=S.G.b(g).filter(x=>!x[2]);if(!b.length)break;S.G.a(g,b[R(0,b.length-1)][0]);F.push([S.G.h(g),S.G.n(g)])}}
 if(!F.length)throw Error('no steps');for(const[h,n]of F){if(/undefined|NaN|\[object|null/.test(h.replace(/>null</g,'><'))||/undefined|NaN|\[object|Infinity/.test(n))throw Error('bad text: '+n+' :: '+(h.match(/.{40}(undefined|NaN|\[object|null).{20}/)||[''])[0])}return F};
let bad=0;const only=process.argv[2];
for(const id in SIM){if(only&&only!==id)continue;const S=SIM[id];try{const F=run(id,S,def(S));if(!process.env.Q)console.log(id.padEnd(12),String(F.length).padStart(4),'|',F[F.length-1][1].slice(0,150));
 for(const[k,,,t,...r]of S.i||[])if(t==='o')for(const[o]of r){const G=run(id,S,{...def(S),[k]:o});if(only)console.log('  ',o,G.length,G[G.length-1][1])}}catch(e){bad++;console.log(id,'FAILED default',e.message.slice(0,300))}
 const errs=new Set();let mx=0;for(let q=0;q<300;q++){const v=rnd(S);try{mx=Math.max(mx,run(id,S,v).length)}catch(e){if(!errs.size)console.log(id,'random fail',JSON.stringify(v),e.message.slice(0,200));errs.add(e.message)}}if(errs.size)bad++;if(mx>400)console.log(id,'long',mx)}
console.log(Object.keys(SIM).length,'simulations,',bad,'with problems');
