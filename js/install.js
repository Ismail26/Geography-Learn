/* Install on a phone, and save topics for use without internet. */
(()=>{const ok='serviceWorker'in navigator&&'caches'in window&&/(^|\.)github\.io$|^localhost$|^127\.0\.0\.1$/.test(location.hostname);
if(!ok||window!==top)return;
const C='geography-made-visible',$=i=>document.getElementById(i),sec=$('inst');
const app=matchMedia('(display-mode: standalone)').matches||navigator.standalone===true,ua=navigator.userAgent;
const ios=/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1),andr=/Android/.test(ua),inside=/Instagram|FBAN|FBAV|TikTok|musical_ly|BytedanceWebview/i.test(ua);
const ready=navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(()=>navigator.serviceWorker.ready);ready.catch(()=>{});
/* A small notice whenever the connection drops, on every page. */
const off=document.createElement('p');off.className='offl';off.setAttribute('role','status');off.hidden=true;document.body.append(off);
const net=()=>{off.hidden=navigator.onLine;off.textContent=navigator.onLine?'':'You’re offline. Saved topics still work. The live map needs internet.'};addEventListener('online',net);addEventListener('offline',net);net();
if(!sec)return;sec.hidden=false;
const I='<li><b>iPhone or iPad:</b> open this page in Safari, tap Share, then <b>Add to Home Screen</b>. If you don’t see Share, tap the ••• button first. Then open it from your home screen to save topics for offline.</li>',A='<li><b>Android:</b> open this page in Chrome, tap the ⋮ menu, then <b>Add to Home screen</b> or <b>Install app</b>.</li>';
$('instT').textContent=app?'Use it without internet':'Put it on your phone';
$('instP').textContent=app?'Topics you open are saved on this device. To have all of them ready for a class or a field trip, save everything now.':'Add it to your home screen and it opens full screen, like an app. There is no app store and nothing to pay. Topics you have opened keep working without internet.';
$('instH').innerHTML=app?'':(inside?'<li>You’re inside another app’s browser. Open its menu and choose to open this page in your normal browser first.</li>':'')+(ios?I:andr?A:I+A);
let ev=null;addEventListener('beforeinstallprompt',e=>{e.preventDefault();ev=e;$('instB').hidden=false});
$('instB').onclick=async()=>{if(!ev)return;const e=ev;ev=null;$('instB').hidden=true;e.prompt();const r=await e.userChoice;if(r.outcome!=='accepted')say('You can still install it from the browser menu.')};
addEventListener('appinstalled',()=>{$('instB').hidden=true;$('instH').innerHTML='';say('Installed. Look for the globe on your home screen.')});
const say=t=>{$('instS').textContent=t},mb=n=>Math.max(1,Math.round(n/1048576))+' MB',S=$('instA'),bar=$('instM');
let list=null,stop=false,busy=false;
const missing=async()=>{const c=await caches.open(C),have=new Set((await c.keys()).map(r=>r.url));return[...list.start,...list.rest].filter(([f])=>!have.has(new URL(f,document.baseURI).href))};
/* On an iPhone the home screen app keeps its own storage, so saving is offered there and not in Safari. */
const look=async()=>{const m=await missing(),n=m.reduce((a,x)=>a+x[1],0);S.hidden=!m.length||(ios&&!app);S.textContent=`Save everything for offline (${mb(n)})`;if(!m.length&&!(ios&&!app))say('Everything is saved on this device. Only the live map needs internet.');return m};
ready.then(async()=>{list=await(await fetch('offline.json',{cache:'no-cache'})).json();await look()}).catch(()=>{S.hidden=true});
/* A new version has taken over: count again what is missing. */
navigator.serviceWorker.addEventListener('controllerchange',()=>{if(list&&!busy)fetch('offline.json',{cache:'no-cache'}).then(r=>r.json()).then(l=>{list=l;return look()}).catch(()=>{})});
S.onclick=async()=>{if(busy){stop=true;return}busy=true;stop=false;let bad=0,why='';
  try{const m=await missing(),all=m.reduce((a,x)=>a+x[1],0),c=await caches.open(C);let got=0,i=0;
    if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
    bar.hidden=false;bar.max=all;bar.value=0;S.textContent='Stop';say('Saving. Keep this page open.');
    const one=async()=>{while(i<m.length&&!stop){const[f,n]=m[i++];try{const u=new URL(f,document.baseURI).href,r=await fetch(u);if(!r.ok)throw Error(r.status);
        /* the worker may already have stored it; storing twice is harmless */
        await c.put(u,r)}catch(e){bad++;why=e.name;if(why==='QuotaExceededError'||bad>6)stop=true}
      got+=n;bar.value=got}};
    await Promise.all([one(),one(),one(),one()])}catch(e){bad++;why=e.name}
  busy=false;bar.hidden=true;const left=await look();
  if(left.length)say(why==='QuotaExceededError'?'This device is out of space. What was saved so far still works.':bad?'Some files didn’t arrive. Check your connection and press again to get the rest.':'Stopped. Press again to carry on from here.')};
})();
