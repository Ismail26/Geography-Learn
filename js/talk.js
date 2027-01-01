/* The suggestion box and the support button at the end of every page. */
(()=>{
/* Address of the tip page, for example 'https://buymeacoffee.com/yourname'. While this is empty the button stays hidden. */
const SUPPORT='';
/* Where FormSubmit delivers the messages. Kept encoded so that address collectors don't pick it up; a FormSubmit alias can go here instead. */
const TO=atob('aXNtYWlsb2xhamlkZTE5OTJAZ21haWwuY29t');
const $=i=>document.getElementById(i),f=$('tk');
if(SUPPORT){$('cof').hidden=false;$('cofA').href=SUPPORT}
if(!f)return;
const say=(t,bad)=>{$('tkS').textContent=t;$('tkS').classList.toggle('bad',!!bad)},K='geo-note';
try{$('tkM').value=sessionStorage.getItem(K)||''}catch{}
$('tkM').oninput=()=>{$('tkM').removeAttribute('aria-invalid');try{sessionStorage.setItem(K,$('tkM').value)}catch{}};
f.onsubmit=async e=>{e.preventDefault();const m=$('tkM').value.trim(),r=$('tkR').value.trim(),b=$('tkB');
  if(m.length<5){$('tkM').setAttribute('aria-invalid','true');$('tkM').focus();return say('Write a few words first.',1)}
  if(r&&!/^\S+@\S+\.\S+$/.test(r)){$('tkR').focus();return say('That email address looks incomplete. Fix it, or leave it empty.',1)}
  if($('tkH').value)return say('Thank you. Your message is on its way.');
  if(!navigator.onLine)return say('You’re offline. Your words are still here, so press Send again when you’re connected.',1);
  b.disabled=true;say('Sending.');
  try{const q=await fetch('https://formsubmit.co/ajax/'+TO,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({_subject:'Geography made visible: '+$('tkK').value,_template:'table',kind:$('tkK').value,message:m,page:location.href,...(r?{email:r}:{})})}),j=await q.json().catch(()=>({}));
    if(!q.ok||String(j.success)!=='true')throw Error(j.message||q.status);
    f.reset();try{sessionStorage.removeItem(K)}catch{}say('Thank you. Your message is on its way to Ismail.')}
  catch(x){console.warn('Message not sent:',x.message);say('That didn’t go through. Your words are still here. Please try again in a few minutes.',1)}
  b.disabled=false};
})();
