/* Audit11: lightweight, CSP-compatible local text input before the rich editor downloads. */
(function(){
'use strict';
const r=document.documentElement;let l;
try{l=localStorage.getItem('ltx-language-v1')||localStorage.getItem('ltx-startup-language-v1')}catch{}
if(l!=='fa'&&l!=='en')l=/^fa(?:-|$)/i.test(navigator.language||'fa')?'fa':'en';
r.lang=l;r.dir=l==='fa'?'rtl':'ltr';r.dataset.startupLocale=l;
try{r.dataset.theme=matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'}catch{}
try{const c=navigator.connection;if(c&&(c.saveData||['slow-2g','2g','3g'].includes(c.effectiveType)||(typeof c.downlink==='number'&&c.downlink>0&&c.downlink<1)))r.dataset.uiFont='system';}catch{}
const $=id=>document.getElementById(id),faText=new WeakMap(),faAttrs=new WeakMap();
const tr=(fa,en)=>r.lang==='en'?en:fa;
const ticket=new URLSearchParams(location.search).get('ticket');
let key='ltx-startup-v1:'+(ticket||'bootstrap');
const recordKey=ticket?'ltx-current-'+ticket:null;
let field=null,base=null,pending=null,active=false,dirty=false,composing=false,finishWait=null,storageOK=true,reloadTimer=null;
function read(k){try{return k?JSON.parse(sessionStorage.getItem(k)):null}catch{return null}}
function plainDoc(doc){
 if(!doc||doc.type!=='doc'||!Array.isArray(doc.content))return null;
 const lines=[];
 for(const p of doc.content){
  if(p.type!=='paragraph')return null;let text='';
  for(const n of p.content||[]){
   if(n.type==='hardBreak')text+='\n';
   else if(n.type==='text'&&typeof n.text==='string'&&(!n.marks||!n.marks.length))text+=n.text;
   else return null;
  }lines.push(text);
 }
 return lines.join('\n');
}
function plainRecord(d){
 if(!d)return {at:null,text:''};
 if(d.v!==1||!Number.isFinite(d.at)||Date.now()-d.at>3600000||d.rawMode||d.edit||d.deliveryUncertain||d.raw||!Array.isArray(d.parts)||d.parts.some(p=>p.type!=='text'||p.style!=='plain'||p.url||typeof p.text!=='string'))return null;
 const text=d.docJSON?plainDoc(d.docJSON):d.parts.map((p,i)=>(p.new_line&&i?'\n':'')+p.text).join('');
 return text===null||text.length>65536?null:{at:d.at,text};
}
function pendingValid(d){return !!d&&d.v===1&&typeof d.value==='string'&&d.value.length<=65536&&typeof d.baseText==='string'&&(d.baseAt===null||Number.isFinite(d.baseAt));}
function plainJSON(value){return {type:'doc',content:value.split('\n').map(s=>({type:'paragraph',...(s?{content:[{type:'text',text:s}]}:{})}))};}
function persist(){
 if(!dirty||!field)return true;
 pending={v:1,value:field.value,baseText:base?.text??'',baseAt:base?.at??null,conflict:!!pending?.conflict,at:Date.now()};
 try{sessionStorage.setItem(key,JSON.stringify(pending));storageOK=true;}catch{storageOK=false;}
 $('startup-storage-warning').hidden=storageOK;return storageOK;
}
function clear(){
 try{sessionStorage.removeItem(key)}catch{return false}
 pending=null;dirty=false;return true;
}
function label(sel,en){const n=document.querySelector(sel);if(!n)return;faText.set(n,n.textContent);if(l==='en')n.textContent=en;}
function attr(id,en){const n=$(id);if(!n)return;faAttrs.set(n,[n.getAttribute('aria-label'),n.getAttribute('title')]);if(l==='en'){n.setAttribute('aria-label',en);if(n.hasAttribute('title'))n.title=en;}}
function syncPlaceholder(){const text=tr('پیامت را اینجا بنویس…','Write your message here…');const hint=$('message-placeholder');if(hint&&hint.textContent!==text)hint.textContent=text;const rich=document.querySelector('#parts .tiptap');if(rich)rich.setAttribute('aria-placeholder',text);}
const startupLabels=[['startup-continue','ادامه در ویرایشگر کامل','Continue in full editor'],['startup-reload','بارگذاری دوبارهٔ ویرایشگر','Reload editor'],['startup-storage-warning','ذخیرهٔ محلی ممکن نشد؛ قبل از بستن متن را کپی کن.','Local saving failed. Copy your text before closing.'],['startup-recovery-title','متن نوشته‌شده هنگام بارگذاری','Text typed during loading'],['startup-recovery-note','پیش‌نویس دیگری باز شده است یا ذخیرهٔ انتقال تأیید نشد. متن زیر جداگانه حفظ شده است؛ آن را کپی کن یا پس از بررسی کنار بگذار.','Another draft was opened, or saving could not be verified. Your text is preserved separately. Copy it or discard it after reviewing.'],['startup-copy','کپی متن','Copy text'],['startup-dismiss','کنار گذاشتن متن','Discard text']];
function initialLabels(){
 for(const [sel,en] of Object.entries({'#workspace header .heading p':'Text and formulas in one message','#editor h2':'Message','#options-label':'Tools & settings','#add-math':'More…','#preview':'Preview','#text-style option':'Plain'}))label(sel,en);
 for(const [id,fa,en] of startupLabels)label('#'+id,en);
 for(const [id,en] of Object.entries({'help-toggle':'Help','doc-undo':'Undo message change','doc-redo':'Redo message change','clear-message':'Clear message (undo available)','add-text':'New line','text-style':'Text formatting','preview':'Message preview','parts':'Message text and formulas','editor':'Message editor','startup-text':'Message text','startup-recovery-text':'Recovered text'}))attr(id,en);
 if(l==='en'){
  $('language-toggle').textContent='FA';$('language-toggle').setAttribute('aria-label','FA — فارسی');
  $('send').textContent='Choose chat & send ↗';
  for(const [id,en] of Object.entries({fraction:'Fraction',power:'Power',root:'Square root',expression:'Expression'}))document.querySelector('[data-quick='+id+'] .quick-tool-label').textContent=en;
  $('startup-text').placeholder='Write your message here…';
 }
}
function mark(){requestAnimationFrame(()=>requestAnimationFrame(()=>{if(active&&field?.isConnected&&!field.disabled&&field.getBoundingClientRect().width>0)try{performance.mark('ltx-native-text-editable')}catch{}}))}
function mount(){
 if(field||!$('startup-text')||!$('send')||!$('startup-storage-warning'))return false;
 field=$('startup-text');initialLabels();syncPlaceholder();
 const original=read(recordKey);base=plainRecord(original);const saved=read(key);
 if(pendingValid(saved)){
  pending=saved;dirty=true;
  const same=base&&base.at===saved.baseAt&&base.text===saved.baseText;
  if(!same||!ticket)pending.conflict=true;
  base={at:saved.baseAt,text:saved.baseText};field.value=saved.value;
 }else if(base){field.value=base.text;}else{return true;}
 // Existing non-plain drafts are not flattened. Recovered startup text is separate.
 if(!pending&&!base)return true;
 $('startup-box').hidden=false;r.dataset.startupActive='true';active=true;
 $('readiness').textContent=tr('می‌توانی متن را بنویسی؛ ابزارهای کامل در حال بارگذاری‌اند.','Start typing; the full editing tools are loading.');
 field.addEventListener('input',()=>{dirty=true;persist();try{window.Telegram?.WebApp?.enableClosingConfirmation?.()}catch{}});
 field.addEventListener('compositionstart',()=>{composing=true;});
 field.addEventListener('compositionend',()=>{composing=false;persist();if(finishWait&&document.activeElement!==field)finishWait();});
 field.addEventListener('blur',()=>{if(finishWait&&!composing)finishWait();});
 $('startup-continue').addEventListener('click',()=>{if(!composing)finishWait?.();});
 window.addEventListener('pagehide',persist);
 window.addEventListener('beforeunload',event=>{if(dirty&&!storageOK){event.preventDefault();event.returnValue='';}});
 $('startup-reload').onclick=()=>{if(dirty&&!persist()&&!confirm(tr('ذخیره ممکن نشد؛ متن را کپی کرده‌ای؟','Saving failed. Have you copied your text?')))return;location.reload();};
 reloadTimer=setTimeout(()=>{if(active&&!finishWait)$('startup-reload').hidden=false;},25000);
 mark();return true;
}
function prepare(){
 mount();if(!active)return Promise.resolve(null);clearTimeout(reloadTimer);$('startup-reload').hidden=true;
 return new Promise(resolve=>{
  function done(){
   if(composing)return;
   finishWait=null;$('startup-continue').hidden=true;field.readOnly=true;
   if(dirty)persist();
   resolve({dirty,value:field.value,baseText:base?.text??'',baseAt:base?.at??null,conflict:!!pending?.conflict,selection:[field.selectionStart,field.selectionEnd]});
  }
  if(composing||document.activeElement===field){
   finishWait=done;$('startup-continue').hidden=false;
   $('readiness').textContent=tr('ابزارهای کامل آماده‌اند. پس از نوشتن، ادامه بده.','The full editor is ready. Continue when you finish typing.');
  }else done();
 });
}
function hide(){clearTimeout(reloadTimer);active=false;delete r.dataset.startupActive;if($('startup-box'))$('startup-box').hidden=true;}
function recovery(value){
 hide();dirty=true;field.value=value;pending={...pending,conflict:true};persist();
 const box=$('startup-recovery'),input=$('startup-recovery-text');
 input.value=value;box.hidden=false;
 $('startup-copy').onclick=async()=>{try{await navigator.clipboard.writeText(input.value);$('startup-copy').textContent=tr('کپی شد','Copied');}catch{input.focus();input.select();}};
 $('startup-dismiss').onclick=()=>{if(!confirm(tr('این متن جداگانه کنار گذاشته شود؟','Discard this separately preserved text?')))return;if(clear()){box.hidden=true;input.value='';$('startup-storage-warning').hidden=true;}else $('startup-storage-warning').hidden=false;};
}
function mayAdopt(candidate,restored,seed,current){
 if(!candidate||!candidate.dirty||candidate.conflict)return false;
 return restored?current===candidate.baseText:!seed&&candidate.baseAt===null&&current==='';
}
function relabel(){
 syncPlaceholder();
 if(!$('startup-text'))return;
 for(const [id,fa,en] of startupLabels)$(id).textContent=tr(fa,en);
 $('startup-text').placeholder=tr('پیامت را اینجا بنویس…','Write your message here…');
 $('startup-text').setAttribute('aria-label',tr('متن پیام','Message text'));$('startup-recovery-text').setAttribute('aria-label',tr('متن بازیابی‌شده','Recovered text'));
 if(active)$('readiness').textContent=finishWait?tr('ابزارهای کامل آماده‌اند. پس از نوشتن، ادامه بده.','The full editor is ready. Continue when you finish typing.'):tr('می‌توانی متن را بنویسی؛ ابزارهای کامل در حال بارگذاری‌اند.','Start typing; the full editing tools are loading.');
}
function bindTicket(issued){
 if(ticket||!issued||key!=='ltx-startup-v1:bootstrap')return;
 const target='ltx-startup-v1:'+issued,oldKey=key;
 // A freshly issued ticket should not already have a pending record. Never
 // overwrite one even if the server unexpectedly reuses a ticket.
 if(read(target)){if(dirty){pending={...pending,conflict:true};persist();}return;}
 key=target;
 if(dirty){
  if(persist()){try{sessionStorage.removeItem(oldKey)}catch{}}
  else key=oldKey;
 }
}
function resume(){if(active&&field)field.readOnly=false;}
window.LTXStartup={mount,prepare,hide,resume,bindTicket,recovery,clear,plainDoc,plainJSON,plainRecord,mayAdopt,faText,faAttrs,relabel,get active(){return active;},get hasPending(){return dirty;}};
const watch=new MutationObserver(()=>{if(mount())watch.disconnect()});watch.observe(r,{childList:true,subtree:true});if(mount())watch.disconnect();

// The only initial network resources are the HTML, startup script and critical CSS
// (and optional UI fonts). The real text field is painted before the heavier assets
// begin downloading. Full CSS must be available before app.js executes.
let criticalFinished=false;
if(typeof document.addEventListener==='function'){
 const note=e=>{if(e.target?.id==='ltx-critical-style')criticalFinished=true;};
 document.addEventListener('load',note,true);document.addEventListener('error',note,true);
}
function waitForCritical(link){
 if(!link||link.sheet||criticalFinished)return Promise.resolve();
 return new Promise(resolve=>{
  let done=false;const finish=()=>{if(done)return;done=true;clearTimeout(timer);link.removeEventListener('load',finish);link.removeEventListener('error',finish);resolve();};
  const timer=setTimeout(finish,15000);link.addEventListener('load',finish,{once:true});link.addEventListener('error',finish,{once:true});if(link.sheet)finish();
 });
}
function yieldInitialPaint(){return new Promise(resolve=>{let done=false;const finish=()=>{if(done)return;done=true;clearTimeout(timer);resolve();};const timer=setTimeout(finish,200);requestAnimationFrame(()=>requestAnimationFrame(finish));});}
function asset(tag,props){return new Promise((resolve,reject)=>{const n=document.createElement(tag);Object.assign(n,props);n.onload=()=>resolve(n);n.onerror=()=>reject(new Error('Asset load failed: '+(props.src||props.href)));document.head.appendChild(n);});}
function loadScript(src){return asset('script',{src,async:false});}
let loadingFull=false;
async function loadFullEditor(){
 if(loadingFull)return;loadingFull=true;
 try{
  mount();const critical=$('ltx-critical-style');await waitForCritical(critical);
  if(active)await yieldInitialPaint();
  try{performance.mark('ltx-full-assets-start')}catch{}
  // Preload the app while its dependencies download. Execution is still ordered.
  const preload=document.createElement('link');preload.rel='preload';preload.as='script';preload.href='/app.js?v=24docfix1';document.head.appendChild(preload);
  const full=asset('link',{rel:'stylesheet',href:'/style.css?v=24audit12'});
  const bridge=loadScript('https://telegram.org/js/telegram-web-app.js').then(()=>{
   if(active)try{const tg=window.Telegram?.WebApp;tg?.ready?.();tg?.expand?.();if(dirty)tg?.enableClosingConfirmation?.();}catch{}
  }).catch(()=>{}); // Existing ticket flow remains usable if the optional bridge fails.
  const structure=loadScript('/structure.js'),palette=loadScript('/palette.js'),core=loadScript('/vendor/ltx-libraries-ee4a257430bf1abf48f6/editor-core-7f3eb1ca3463c941.js');
  await Promise.all([full,bridge,structure,palette,core]);
  await loadScript('/app.js?v=24docfix1');preload.remove();
  $('options').inert=false;try{performance.mark('ltx-full-assets-ready')}catch{}
 }catch{
  // Do not re-execute partly initialized scripts. Retain the native draft and
  // use the existing explicit reload action, which persists any early input.
  $('readiness').textContent=tr('بارگذاری ابزارهای کامل ناموفق بود. متن خود را حفظ کن و دوباره تلاش کن.','Full editing tools could not load. Keep your text and retry.');
  if(active){clearTimeout(reloadTimer);$('startup-reload').hidden=false;}
  else{const retry=$('retry-open');retry.hidden=false;retry.textContent=tr('بارگذاری دوباره','Reload editor');retry.onclick=()=>location.reload();}
 }
}
// DOMContentLoaded is safe here: the startup script is parser-executed in head.
if(typeof document.addEventListener==='function'){
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',loadFullEditor,{once:true});else loadFullEditor();
}
})();
