/* Network first, so updates always win. Falls back to pages already opened when there is no connection. */
const C='bfcs-@@V@@';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['index.html','practice.html','courses.html','assets/practice.js','assets/questions.js','assets/logo.svg','assets/site.css','assets/app.js','assets/sim.js','assets/cards.js','assets/index.js','assets/fonts/literata.woff2','assets/fonts/sans.woff2'])))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('bfcs-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
  e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=r.clone();caches.open(C).then(c=>c.put(e.request,k))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('index.html'))))});
