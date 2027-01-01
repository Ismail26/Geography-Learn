/* Keeps the site working without internet. tools/publish.py fills in the version on each publish. */
const V='__VERSION__',C='geography-made-visible',ROOT=new URL('./',self.location).href;
const page=u=>ROOT+(u.pathname.endsWith('/lab.html')?'lab.html':'index.html');
const put=async(req,res)=>{const c=await caches.open(C),u=new URL(req.url||req);
  for(const k of await c.keys(u.origin+u.pathname,{ignoreSearch:true}))if(u.origin===self.location.origin&&k.url!==u.href)await c.delete(k);
  await c.put(req,res)};
self.addEventListener('install',e=>{self.skipWaiting();
  e.waitUntil((async()=>{const l=await(await fetch('offline.json?v='+V,{cache:'no-cache'})).json(),c=await caches.open(C);
    for(const[f]of l.start){const u=ROOT+f;if(f.endsWith('.html')||!await c.match(u)){const r=await fetch(u,f.endsWith('.html')?{cache:'no-cache'}:{});if(!r.ok)throw Error(f);await put(u,r)}}})())});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
const soon=(p,ms)=>new Promise((ok,no)=>{const t=setTimeout(()=>no(Error('slow')),ms);p.then(r=>{clearTimeout(t);ok(r)},no)});
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;
  if(/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)){
    e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(q.url);if(h)return h;const r=await fetch(q.url,{mode:'cors',credentials:'omit'});if(r.ok)e.waitUntil(c.put(q.url,r.clone()));return r})());return}
  if(!q.url.startsWith(ROOT))return; /* live map pictures always come from the internet */
  if(/\/(sw\.js|offline\.json)$/.test(u.pathname))return;
  if(q.mode==='navigate'){if(!/(\/|\/index\.html|\/lab\.html)$/.test(u.pathname))return;const k=page(u);
    e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(k),n=fetch(q);
      try{const r=await(h?soon(n,5000):n);if(r.ok)e.waitUntil(c.put(k,r.clone()));return r}catch(x){if(h)return h;throw x}})());return}
  e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(q.url);if(h)return h;
    try{const r=await fetch(q);if(r.status===200)e.waitUntil(put(q.url,r.clone()).catch(()=>{}));return r}
    catch(x){const o=await c.match(q.url,{ignoreSearch:true});if(o)return o;throw x}})())});
