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
const cr=/CriOS/.test(ua),other=/FxiOS|EdgiOS|OPiOS|OPT\//.test(ua),sh='<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-3px" aria-hidden="true"><path d="M12 15V3M8 6.5 12 3l4 3.5M7 10H5v11h14V10h-2"/></svg>';
/* On an iPhone no website can show its own install button: Apple only allows it from the Share menu. Chrome has had that since version 115 on iOS 16.4. */
const IC='<li><b>iPhone or iPad, in Chrome:</b> tap Share '+sh+' at the right of the address bar, scroll down, then tap <b>Add to Home Screen</b> and <b>Add</b>.</li>',IS='<li><b>iPhone or iPad, in Safari:</b> tap Share '+sh+', then <b>Add to Home Screen</b> and <b>Add</b>. If you don’t see Share, tap the ••• button first.</li>',IH='<li>If “Add to Home Screen” isn’t in the list, scroll to the end and tap <b>Edit Actions</b>, or update to iOS 16.4 or later. Afterwards, open the app from your home screen to save topics for offline.</li>',I=(cr||other?(cr?IC:IC.replace('in Chrome','in this browser').replace('at the right of the address bar','in the address bar or the menu'))+IS:IS+IC)+IH,A='<li><b>Android, in Chrome:</b> tap the ⋮ menu, then <b>Add to Home screen</b> or <b>Install app</b>. Edge and Samsung Internet have the same choice in their menus.</li>';
$('instT').textContent=app?'Use it without internet':'Put it on your phone';
$('instP').textContent=app?'Topics you open are saved on this device. To have all of them ready for a class or a field trip, save everything now.':'Add it to your home screen and it opens full screen, like an app. There is no app store and nothing to pay. Topics you have opened keep working without internet.';
$('instH').innerHTML=app?'':(inside?'<li>You’re inside another app’s browser. Open its menu and choose to open this page in your normal browser first.</li>':'')+(ios?I:andr?A:I+A);
let ev=null;addEventListener('beforeinstallprompt',e=>{e.preventDefault();ev=e;$('instB').hidden=false;$('instQ').hidden=false});
$('instB').onclick=async()=>{if(!ev)return;const e=ev;ev=null;$('instB').hidden=true;e.prompt();const r=await e.userChoice;if(r.outcome!=='accepted')say('You can still install it from the browser menu.')};
if((ios||andr)&&!app){const q=$('instQ');q.hidden=false;q.onclick=()=>{if(ev)$('instB').click();sec.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}}else $('instQ').onclick=()=>$('instB').click();
addEventListener('appinstalled',()=>{$('instQ').hidden=true;$('instB').hidden=true;$('instH').innerHTML='';say('Installed. Look for the globe on your home screen.')});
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
