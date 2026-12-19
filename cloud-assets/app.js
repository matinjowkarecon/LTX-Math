'use strict';
/* Audit11: static deferred controls, inserted before any full-editor code runs. */
(function(){
 const fragments={"help":"<section id=\"help\" hidden><h2>ریاضی‌نویسی ساده</h2><p>متن را بنویس؛ «درج فرمول» را بزن. خانه‌های فرمول را پر کن و برای ساخت فرمول‌های پیچیده، ابزار دیگری داخل همان خانه انتخاب کن. برای تغییر فرمول، روی آن بزن.</p><p>فرمول کوتاه را می‌توانی با @نام‌بات و =x^2 در تلگرام هم بنویسی.</p><div class=\"guide-steps\"><p id=\"guide-step\">۱. درج فرمول ← کسر ← صورت و مخرج ← ادامهٔ نوشتن</p><button id=\"try-example\" type=\"button\">تمرین کسر</button></div><button id=\"close-help\" type=\"button\">بستن راهنما</button></section>","quick-panel":"<section id=\"quick-panel\" hidden aria-labelledby=\"quick-title\">\n <div class=\"quick-head\"><button id=\"quick-cancel\" type=\"button\" class=\"quiet\">لغو</button><h1 id=\"quick-title\">درج فرمول</h1><span class=\"quick-spacer\" aria-hidden=\"true\"></span></div>\n <div id=\"quick-fields\" dir=\"ltr\">\n  <div class=\"quick-field\"><label id=\"quick-label-a\" for=\"quick-a\">صورت</label><input id=\"quick-a\" dir=\"ltr\" type=\"text\" maxlength=\"160\" autocomplete=\"off\" autocorrect=\"off\" autocapitalize=\"off\" spellcheck=\"false\" enterkeyhint=\"next\" placeholder=\"3\"></div>\n  <div class=\"quick-field\" id=\"quick-second\"><label id=\"quick-label-b\" for=\"quick-b\">مخرج</label><input id=\"quick-b\" dir=\"ltr\" type=\"text\" maxlength=\"160\" autocomplete=\"off\" autocorrect=\"off\" autocapitalize=\"off\" spellcheck=\"false\" enterkeyhint=\"done\" placeholder=\"5\"></div>\n </div>\n <div id=\"quick-result\" dir=\"ltr\" aria-live=\"off\"></div>\n <p id=\"quick-error\" role=\"status\" aria-live=\"polite\"></p><button id=\"math-retry\" type=\"button\" class=\"quiet\" hidden>تلاش دوباره برای بارگذاری ریاضی</button>\n <label class=\"check\"><input id=\"quick-display\" type=\"checkbox\"><span id=\"quick-display-label\">در خط جداگانه</span></label>\n <div class=\"quick-actions\"><button id=\"quick-commit\" class=\"primary\" type=\"button\">درج در پیام</button><button id=\"quick-delete\" type=\"button\" class=\"quiet\" hidden>حذف فرمول</button><button id=\"quick-advanced\" type=\"button\" class=\"quiet\">ویرایش پیشرفته</button></div>\n</section>","struct-panel":"<section id=\"struct-panel\" hidden aria-label=\"ویرایش فرمول\">\n  <div class=\"section-title\"><h2>فرمول</h2><div class=\"row\"><button id=\"struct-latex\" type=\"button\" class=\"quiet\">LaTeX</button><button id=\"struct-delete-formula\" type=\"button\" class=\"quiet\" hidden>حذف فرمول</button><button id=\"struct-cancel\" type=\"button\" class=\"icon\" aria-label=\"لغو ویرایش فرمول\" title=\"لغو ویرایش فرمول\">×</button></div></div>\n  <div id=\"struct-tree\" role=\"group\" dir=\"ltr\" aria-label=\"ساختار قابل ویرایش فرمول\"></div>\n  <div id=\"math-navigation\" role=\"group\" class=\"math-navigation\" dir=\"ltr\" aria-label=\"حرکت در فرمول\"><button id=\"math-up\" type=\"button\" aria-label=\"بالا\">↑</button><button id=\"math-down\" type=\"button\" aria-label=\"پایین\">↓</button><button id=\"struct-prev\" type=\"button\" aria-label=\"خانهٔ قبلی\">←</button><button id=\"struct-next\" type=\"button\" aria-label=\"خانهٔ بعدی\">→</button><button id=\"math-exit\" type=\"button\" aria-label=\"خروج از ساختار\" title=\"خروج از ساختار\">↵</button></div>\n  <div id=\"formula-raw-panel\" hidden><textarea id=\"formula-raw\" dir=\"ltr\" rows=\"3\" aria-label=\"سورس LaTeX فرمول\" placeholder=\"\\frac{x}{y}\"></textarea><button id=\"visual-mode\" type=\"button\">ویرایش تصویری</button><div id=\"formula-live-preview\" dir=\"ltr\" aria-live=\"off\"></div><button id=\"source-diagnostic\" class=\"source-diagnostic\" type=\"button\" hidden></button><p id=\"raw-note\" class=\"hint\">سورس بدون تبدیل ناخواسته حفظ می‌شود.</p></div>\n  <div id=\"struct-controls\">\n    <div id=\"struct-fixed\" role=\"group\" class=\"tiles fixed-tiles\" aria-label=\"ابزارهای اصلی\"></div>\n    <div class=\"math-key-pages\" id=\"math-key-pages\" dir=\"ltr\" aria-label=\"نوع صفحه کلید\"></div><div class=\"math-key-extra\" id=\"math-key-extra\" dir=\"ltr\"><button id=\"math-shift\" type=\"button\" aria-label=\"حروف بزرگ و کوچک\" hidden>⇧</button><button id=\"math-search-done\" type=\"button\" hidden>بازگشت به فرمول</button></div>\n    <div id=\"math-keypad\" class=\"math-keypad\" dir=\"ltr\" aria-label=\"صفحه کلید ریاضی\"></div>\n    \n    <div id=\"struct-context\" role=\"group\" class=\"symbols context-tools\" aria-label=\"پیشنهادهای ریاضی\"></div>\n    <div id=\"selection-tools\" class=\"row\" hidden><button id=\"struct-unwrap\" type=\"button\" hidden>بازکردن ساختار</button><button id=\"struct-remove\" type=\"button\">حذف جزء</button><div id=\"structure-changes\" class=\"row wrap\"></div></div>\n    <div class=\"row search-row\"><input id=\"struct-search\" placeholder=\"جست‌وجو: کسر، alpha، انتگرال…\" aria-label=\"جست‌وجوی ابزارها\"><button id=\"palette-toggle\" type=\"button\" aria-expanded=\"false\">بیشتر</button></div>\n    <div id=\"palette-panel\" hidden><select id=\"struct-categories\" class=\"library-category\" aria-label=\"گروه ابزارهای ریاضی\"></select><div id=\"struct-tools\" role=\"group\" class=\"tiles\" aria-label=\"ابزارهای بیشتر\"></div><details id=\"grid-builder\"><summary id=\"grid-title\">ماتریس یا دستگاه با اندازهٔ دلخواه</summary><div class=\"grid-options\"><label id=\"grid-kind-label\" for=\"grid-kind\">نوع</label><select id=\"grid-kind\"><option value=\"pmatrix\">( )</option><option value=\"bmatrix\">[ ]</option><option value=\"cases\">چندضابطه‌ای</option><option value=\"aligned\">هم‌تراز</option></select><label id=\"grid-rows-label\" for=\"grid-rows\">سطر</label><select id=\"grid-rows\"></select><label id=\"grid-cols-label\" for=\"grid-cols\">ستون</label><select id=\"grid-cols\"></select><button id=\"grid-insert\" type=\"button\">درج</button></div></details></div>\n    <div class=\"row navigation\"><button id=\"math-native-keyboard\" type=\"button\" aria-pressed=\"false\" aria-label=\"صفحه کلید دستگاه\">ABC</button><button id=\"struct-undo\" type=\"button\" aria-label=\"لغو تغییر فرمول\">↶</button><button id=\"struct-redo\" type=\"button\" aria-label=\"بازانجام تغییر فرمول\">↷</button><button id=\"struct-select\" type=\"button\">انتخاب جزء</button></div>\n  </div>\n  <div id=\"ml-keyboard-host\" role=\"group\" dir=\"ltr\" hidden aria-label=\"صفحه کلید ریاضی MathLive\"></div>\n  <label class=\"check\"><input id=\"struct-display\" type=\"checkbox\"> در خط جداگانه</label>\n  <p id=\"struct-status\" role=\"status\" class=\"hint\"></p>\n</section>","raw-panel":"<section id=\"raw-panel\" hidden><div class=\"section-title\"><h2>متن و LaTeX</h2><button id=\"simple-mode\" type=\"button\">بازگشت به ادیتور</button></div><div class=\"row wrap source-transfer\"><button id=\"export-visual\" type=\"button\">انتقال متن تصویری به سورس</button><button id=\"import-source\" type=\"button\">انتقال سورس به متن تصویری</button></div><textarea id=\"raw\" dir=\"auto\" rows=\"7\" placeholder=\"متن و $x^2$\" aria-label=\"سورس پیام\"></textarea><p class=\"hint\">برای متن و فرمول: ⁦$x^2$⁩ و برای فرمول مستقل: ⁦$$x^2$$⁩</p><button id=\"rich-example\" type=\"button\">درج نمونهٔ سند علمی</button><p id=\"rich-hint\">در حالت سند علمی ⁦!ltxdoc⁩ می‌توان عنوان، جدول، فهرست، نقل‌قول و اثبات بازشونده نوشت.</p></section>","preview-card":"<section id=\"preview-card\" class=\"preview-card\" hidden><div class=\"section-title\"><h2>پیش‌نمایش پیام</h2><button id=\"close-preview\" type=\"button\">بستن</button></div><div id=\"output\" dir=\"auto\" aria-live=\"polite\">اینجا پیام را می‌بینی.</div><p id=\"preview-note\" class=\"hint\"></p></section>","fallback":"<div id=\"fallback\" hidden><p>اگر انتخاب چت باز نشد، فرمان را در چت دلخواه وارد کن و نتیجهٔ بات را بزن.</p><input id=\"command\" readonly dir=\"ltr\" aria-label=\"فرمان ارسال\"><button id=\"copy\" type=\"button\">کپی فرمان</button><button id=\"open-inline\" class=\"primary\" type=\"button\">بازکردن انتخاب چت</button></div>","option-tools":"<div class=\"telegram-tools\"><button id=\"native-share\" type=\"button\" hidden>اشتراک بومی تلگرام</button><button id=\"inline-share\" disabled type=\"button\">ارسال از طریق Inline</button><button id=\"telegram-fullscreen\" type=\"button\" hidden>تمام‌صفحه</button> <button id=\"telegram-home\" type=\"button\" hidden>میانبر صفحهٔ اصلی</button></div><details id=\"advanced\"><summary>LaTeX (اختیاری)</summary><p>برای نوشتن کل پیام با LaTeX.</p><button id=\"raw-mode\" disabled type=\"button\">ویرایش سورس پیام</button></details>\n<details id=\"preferences\"><summary id=\"pref-title\">تنظیمات نمایش</summary><div class=\"preferences-grid\"><label id=\"size-label\" for=\"math-size\">اندازهٔ ریاضی</label><select id=\"math-size\"><option value=\"normal\">100%</option><option value=\"large\">120%</option><option value=\"small\">85%</option></select><label id=\"density-label\" for=\"key-density\">اندازهٔ کلیدها</label><select id=\"key-density\"><option value=\"normal\">Normal / معمولی</option><option value=\"compact\">Compact / فشرده</option></select><label id=\"haptic-label\" for=\"haptic\">بازخورد لمسی</label><input id=\"haptic\" type=\"checkbox\"><label id=\"zoom-label\" for=\"preview-size\">بزرگ‌نمایی پیش‌نمایش</label><select id=\"preview-size\"><option value=\"normal\">100%</option><option value=\"large\">125%</option><option value=\"xlarge\">150%</option></select><label id=\"native-main-label\" for=\"native-main\">دکمهٔ ارسال بومی تلگرام (اختیاری)</label><input type=\"checkbox\" id=\"native-main\"></div></details>"};
 for(const [id,markup] of Object.entries(fragments)){const anchor=document.getElementById('deferred-'+id);if(!anchor)throw Error('Missing deferred panel '+id);const t=document.createElement('template');t.innerHTML=markup;anchor.replaceWith(t.content);}
})();

const $=id=>document.getElementById(id),tg=window.Telegram?.WebApp,S=window.LTXStructure,P=window.LTXPalette;
window.LTXStartup?.mount();
$('text-style').replaceChildren();
$('help-toggle').disabled=false;$('language-toggle').disabled=false;$('inline-share').disabled=false;
let ticket=new URLSearchParams(location.search).get('ticket');
const el=(tag,txt,cls)=>{const e=document.createElement(tag);if(txt!=null)e.textContent=txt;if(cls)e.className=cls;return e},btn=(txt,fn,cls)=>{const b=el('button',txt,cls);b.type='button';b.onclick=fn;return b};
const styles=[['plain','معمولی'],['b','پررنگ'],['i','مورب'],['u','زیرخط'],['s','خط‌خورده'],['mark','هایلایت'],['spoiler','پوشیده'],['code','کد'],['sub','پایین‌نویس'],['sup','بالانویس'],['url','لینک']];
const parts=[],cardMath=new WeakMap(),runs=new Map(),textPart=(text='',style='plain',url='',new_line=false)=>({type:'text',text,style,url,new_line});
const mobileMath=/^(ios|android|android_x)$/i.test(tg?.platform||'')||/Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent)||(navigator.maxTouchPoints>0&&matchMedia('(pointer:coarse)').matches);
let nativeMathKeyboard=false,keyboardPage='numeric',searchTyping=false,upperCase=false;
function dismissSystemKeyboard(){if(!mobileMath)return;const a=document.activeElement;if(a?.matches('input:not([readonly]),textarea,[contenteditable=true],[contenteditable=plaintext-only]')){a.blur();try{navigator.virtualKeyboard?.hide()}catch{}}}
function visualMobile(){return mobileMath&&!!edit&&!rawFormula}
function syncVisualViewport(){document.documentElement.classList.toggle('visual-math-open',visualMobile());document.documentElement.classList.toggle('desktop-math-open',!mobileMath&&!!edit&&!rawFormula);viewport()}
function revealFormulaOnce(){if(visualMobile())return;if(!mobileMath){$('struct-panel').scrollIntoView({block:'nearest'});return}requestAnimationFrame(()=>{if(edit&&rawFormula)$('struct-panel').scrollIntoView({block:'nearest',behavior:'instant'})})}

function leaveSearch(){if(!searchTyping)return;searchTyping=false;keyboardPage='numeric';renderKeys()}

let spec=null,rawMode=false,busy=false,seq=0,timer,lastText=null,lastRange=[0,0],selectedFormula=null,edit=null,active=[0],selectedNode=null,undo=[],redo=[],docPast=[],docFuture=[],group='عمومی',rawFormula=false,rawBackup='',restoring=false;
const fixed=['fraction','power','root','subscript','paren','integral','limit','sum','derivative','nthroot'];
function status(s){$('status').textContent=s}
function structStatus(s,error=false){$('struct-status').textContent=s;$('struct-status').classList.toggle('error',error)}
// Network responses are untrusted until their route-specific contract is checked.
function responseIssue(path,d){
 if(!d||typeof d!=='object'||Array.isArray(d))return 'RESPONSE_INVALID';
 if(path==='/api/bootstrap'&&(typeof d.ticket!=='string'||!d.ticket.trim()))return 'BOOTSTRAP_INVALID';
 if(path==='/api/open'&&(typeof d.username!=='string'||!/^\w{5,32}$/.test(d.username)||(d.seed!=null&&typeof d.seed!=='string')))return 'OPEN_INVALID';
 if(path==='/api/draft'&&!validQuery(d.query))return 'QUERY_INVALID';
 if(path==='/api/prepared'&&(typeof d.id!=='string'||!d.id||!Number.isFinite(d.expiration_date)||d.expiration_date*1000<=Date.now()))return 'PREPARED_INVALID';
 if(path==='/api/preview'){
  if(!Array.isArray(d.payload?.blocks)||!Array.isArray(d.local_preview))return 'PREVIEW_INVALID';
  const stack=[[d.payload.blocks,0],[d.local_preview,0]];let count=0;
  while(stack.length){const [x,depth]=stack.pop();if(++count>50000||depth>64)return 'PREVIEW_COMPLEX';
   if(x===null||typeof x!=='object')continue;
   for(const v of Object.values(x))if(v!==null&&typeof v==='object')stack.push([v,depth+1]);
  }
 }
 return null;
}
async function req(path,extra={},externalSignal=null){
 const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),15000),abort=()=>controller.abort();
 if(externalSignal?.aborted)abort();else externalSignal?.addEventListener('abort',abort,{once:true});
 try{
  const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},cache:'no-store',referrerPolicy:'no-referrer',body:JSON.stringify(path==='/api/bootstrap'?extra:{ticket,...extra}),signal:controller.signal});
  let d;try{d=await r.json()}catch{const e=Error(tr('پاسخ سرویس قابل خواندن نیست. نوشته حفظ شد.','The service response could not be read. Draft kept.'));e.code='RESPONSE_'+r.status;throw e;}
  if(!r.ok){const e=Error(typeof d?.error==='string'?d.error.slice(0,240):tr('درخواست پذیرفته نشد.','Request rejected.'));e.code='HTTP_'+r.status;throw e;}
  const issue=responseIssue(path,d);if(issue){const e=Error(tr('پاسخ سرویس نامعتبر است؛ نوشته محفوظ است.','Invalid service response; draft kept.'));e.code=issue;throw e;}
  return d;
 }catch(e){if(e.name==='AbortError'||e instanceof TypeError){const x=Error(tr('ارتباط برقرار نشد؛ نوشته محفوظ است.','Connection unavailable; draft kept.'));x.code=e.name==='AbortError'?'TIMEOUT':'NETWORK';throw x;}throw e;}finally{clearTimeout(timeout);externalSignal?.removeEventListener('abort',abort)}
}
function snapshot(){return rawMode?{source:window.LTXCode.field('raw').value}:{parts:parts.filter(p=>p.type==='math'||p.text.length).map(({visual,...p})=>p)}}
function mathTree(n){const names=['math','mrow','mi','mn','mo','mtext','mfrac','msqrt','mroot','msup','msub','msubsup','munder','mover','munderover','mtable','mtr','mtd','mspace','mstyle','menclose','mphantom','mpadded','mfenced'];if(!n||!names.includes(n.tag))return el('span','…');const a=document.createElementNS('http://www.w3.org/1998/Math/MathML',n.tag);if(n.text!=null)a.textContent=n.text;for(const [k,v] of Object.entries(n.attrs||{}))if(['stretchy','mathvariant','width','height','depth','displaystyle','scriptlevel','accent','accentunder','notation','rowspacing','columnspacing','fence','separator','largeop','movablelimits','form','lspace','rspace'].includes(k))a.setAttribute(k,v);for(const c of n.children||[])a.append(mathTree(c));return a}
function mathNode(item,expr){if(item?.kind==='mathml'){const m=mathTree(item.tree);m.setAttribute('dir','ltr');return m}const a=el('span',item?.source||expr||'','source-fallback');a.dir='ltr';a.title='سورس؛ پیش‌نمایش تصویری محلی موجود نیست';return a}
function renderPreview(data){const out=$('output'),fragment=document.createDocumentFragment();let n=0;function atom(x){if(typeof x==='string')return document.createTextNode(x);if(Array.isArray(x)){const f=document.createDocumentFragment();x.forEach(y=>f.append(atom(y)));return f}if(!x||typeof x!=='object')throw Error('Invalid preview content');if(x.type==='mathematical_expression')return mathNode(data.local_preview[n++],x.expression);const tags={bold:'b',italic:'i',underline:'u',strikethrough:'s',marked:'mark',spoiler:'span',code:'code',subscript:'sub',superscript:'sup',url:'a'};const a=el(tags[x.type]||'span');if(x.type==='spoiler'){a.className='spoiler';a.tabIndex=0}if(x.type==='url')a.title=x.url;a.append(atom(x.text||''));return a}function block(b){let d;if(b.type==='paragraph'){d=el('p');d.append(atom(b.text));}else if(b.type==='mathematical_expression'){d=el('div',null,'display');d.append(atom(b));}else if(b.type==='heading'){d=el('h'+Math.min(6,Math.max(1,Number(b.size)||2)));d.append(atom(b.text));}else if(b.type==='divider'){d=el('hr');}else if(b.type==='details'){d=el('details');const summary=el('summary');summary.append(atom(b.summary));d.append(summary);for(const child of b.blocks)d.append(block(child));}else if(b.type==='blockquote'){d=el('blockquote');for(const child of b.blocks)d.append(block(child));}else if(b.type==='list'){const ordered=b.items.every(x=>x.type==='1');d=el(ordered?'ol':'ul');for(const item of b.items){const li=el('li');if(ordered&&Number.isInteger(item.value))li.value=item.value;for(const child of item.blocks)li.append(block(child));d.append(li);}}else if(b.type==='table'){d=el('div',null,'rich-table-scroll');const table=el('table');for(const row of b.cells){const tr=el('tr');for(const c of row){const cell=el(c.is_header?'th':'td');cell.append(atom(c.text));tr.append(cell);}table.append(tr);}d.append(table);}else{throw Error('Unsupported preview block: '+b.type);}return d;}for(const b of data.payload.blocks)fragment.append(block(b));out.dir=data.payload.is_rtl?'rtl':'ltr';out.replaceChildren(fragment);$('preview-note').textContent=!!out.querySelector('.source-fallback')?tr('بعضی فرمول‌ها به صورت سورس نمایش داده شده‌اند؛ ظاهر نهایی تلگرام در این پیش‌نمایش احراز نشده است.','Some formulas are shown as source; the final Telegram appearance is not verified.'):''}
function saveSession(){
 if(restoring||!ticket||!spec)return;
 try{
  const record={v:1,at:Date.now(),parts,rawMode,raw:window.LTXCode.field('raw').value,edit:edit?{target:parts.indexOf(edit.target),anchor:parts.indexOf(edit.anchor),offset:edit.offset,tree:edit.tree,rawFormula,source:edit.quick?'':window.LTXCode.field('formula-raw').value,backup:rawBackup,display:$('struct-display').checked,docRange:docEditRange,docTargetPos,...(edit.quick?{quick:edit.quick}:{})}:null,deliveryUncertain};
  if(docEditor){record.docJSON=docEditor.editor.getJSON();record.docSelection=docEditor.selection;}
  sessionStorage.setItem('ltx-current-'+ticket,JSON.stringify(record));$('local-save-warning').hidden=true;
 }catch{$('local-save-warning').hidden=false;}
}
function changed(){seq++;clearTimeout(timer);$('fallback').hidden=true;saveSession();if(!busy&&!$('preview-card').hidden)timer=setTimeout(()=>preview(false),250)}
let previewGeneration=0,previewAbort=null;
function cancelPreview(){previewGeneration++;previewAbort?.abort();previewAbort=null;}
function renderLocalDraft(m){
 const out=$('output');out.dir='auto';out.replaceChildren();
 if(typeof m.source==='string'){const source=el('pre',m.source);source.className='local-source';out.append(source);return;}
 let line=el('p');out.append(line);
 for(const p of m.parts||[]){
  if(p.type==='math'){const n=mathNode(null,p.fields?.expr||Object.values(p.fields||{}).join(' '));if(p.display){const block=el('div',null,'display');block.append(n);out.append(block);line=el('p');out.append(line);}else line.append(n);}
  else if(p.type==='text'){if(p.new_line){line=el('p');out.append(line);}const tags={b:'b',i:'i',u:'u',s:'s',mark:'mark',code:'code',sub:'sub',sup:'sup'};const span=el(tags[p.style]||'span',p.text);if(p.style==='spoiler')span.className='spoiler';line.append(span);}
 }
}
async function preview(report=true){
 if(!spec||edit||busy)return;
 cancelPreview();const v=previewGeneration,m=snapshot();
 if(R.draftReadiness(m)!=='unverified'){$('output').textContent=tr('ابتدا پیام را کامل کن.','Complete the message first.');$('preview-note').textContent='';return;}
 renderLocalDraft(m);$('preview-note').textContent=tr('نمایش محلی؛ در حال بررسی نسخهٔ قابل ارسال…','Local view; validating the sendable version…');
 if(report)status(tr('در حال بررسی پیش‌نمایش…','Checking preview…'));
 const current=()=>v===previewGeneration&&R.sameDraft(m,snapshot())&&!$('preview-card').hidden;
 const controller=new AbortController();previewAbort=controller;
 try{const d=await req('/api/preview',{message:m},controller.signal);if(!current())return;renderPreview(d);if(!mlReady&&$('output').querySelector('.source-fallback'))loadMathEngine().then(()=>{if(current())renderPreview(d);}).catch(()=>{});lastValidated=JSON.stringify(m);if(report&&!deliveryUncertain){clearDiagnostic();status('');}}
 catch(e){if(current()){renderLocalDraft(m);$('preview-note').textContent=tr('نمایش محلی حفظ شد؛ تأیید سرور انجام نشد.','Local view retained; server validation failed.');if(report)deliveryError('PREVIEW',e);}}finally{if(previewAbort===controller)previewAbort=null;}
}
function capture(){return S.clone(parts)}
function checkpointDoc(){docPast.push(capture());if(docPast.length>60)docPast.shift();docFuture=[];syncDocUndo()}
function syncDocUndo(){$('doc-undo').disabled=!docPast.length||!!edit||busy;$('doc-redo').disabled=!docFuture.length||!!edit||busy}
function restoreDoc(state){parts.splice(0,parts.length,...state);lastText=null;selectedFormula=null;redraw();changed();refreshFormulaPreviews()}
function textOffset(node){try{const s=window.getSelection();if(!s.rangeCount||!node.contains(s.anchorNode)||!node.contains(s.focusNode))return null;const r=s.getRangeAt(0),a=document.createRange(),b=document.createRange();a.selectNodeContents(node);a.setEnd(r.startContainer,r.startOffset);b.selectNodeContents(node);b.setEnd(r.endContainer,r.endOffset);return [a.toString().length,b.toString().length]}catch{return null}}
function remember(p,node){lastText=p;selectedFormula=null;lastRange=textOffset(node)||[p.text.length,p.text.length];$('text-style').value=p.style;$('toggle-display').hidden=true;$('delete-formula').hidden=true;for(const c of $('parts').querySelectorAll('.selected'))c.classList.remove('selected')}
function focusText(p,offset=p?.text.length??0){if(!p||!runs.has(p))return;const n=runs.get(p);n.focus();const r=document.createRange();const t=n.firstChild;if(t?.nodeType===3)r.setStart(t,Math.min(offset,t.length));else r.setStart(n,0);r.collapse(true);const sel=window.getSelection();sel.removeAllRanges();sel.addRange(r);remember(p,n)}
function replaceText(p,n,text){const r=textOffset(n)||[p.text.length,p.text.length];checkpointDoc();p.text=p.text.slice(0,r[0])+text+p.text.slice(r[1]);n.textContent=p.text;focusText(p,r[0]+text.length);changed()}
function redraw(focus=null,offset=null){const root=$('parts');root.replaceChildren();runs.clear();if(!parts.length)parts.push(textPart());const empty=parts.length===1&&parts[0].type==='text'&&!parts[0].text;for(const p of parts){if(p.type==='text'){const a=el('span',p.text,'text-run');a.setAttribute('role','textbox');a.setAttribute('aria-label','متن پیام');a.setAttribute('aria-multiline','true');a.contentEditable=edit?'false':'plaintext-only';if(a.contentEditable!=='plaintext-only'&&!edit)a.contentEditable='true';a.dir='auto';a.dataset.style=p.style;a.dataset.placeholder=empty?'پیامت را اینجا بنویس…':'';if(p.new_line)root.append(document.createTextNode('\n'));a.onfocus=()=>{if(!edit)remember(p,a)};a.onpointerup=a.onkeyup=()=>{if(!edit)remember(p,a)};a.oninput=()=>{if(edit)return;checkpointDoc();p.text=a.childElementCount?a.innerText:a.textContent;remember(p,a);changed()};a.onbeforeinput=e=>{if(edit)return;if(!e.isComposing&&['insertParagraph','insertLineBreak'].includes(e.inputType)){e.preventDefault();replaceText(p,a,'\n')}};a.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();replaceText(p,a,'\n')}};a.onpaste=e=>{e.preventDefault();replaceText(p,a,e.clipboardData.getData('text/plain'))};a.ondrop=e=>e.preventDefault();a.onclick=()=>{if(edit&&!busy)saveFormula(p)};root.append(a);runs.set(p,a)}else{const chip=el(p.display?'div':'span',null,'formula-chip'+(p.display?' display':'')+(p===selectedFormula?' selected':''));chip.tabIndex=0;chip.setAttribute('role','button');chip.setAttribute('aria-label','ویرایش فرمول');chip.append(mathNode(cardMath.get(p),p.fields.expr||Object.values(p.fields).join(' ')));chip.onclick=()=>{if(!edit&&!busy)openStructured(p)};chip.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();chip.click()}};root.append(chip);runs.set(p,chip)}}if(focus&&!edit)focusText(focus,offset??focus.text.length);syncDocUndo()}
async function refreshFormulaPreviews(){const rev=++seq,ps=parts.filter(p=>p.type==='math');if(!ps.length)return;try{const d=await req('/api/preview',{message:{parts:ps.map(({visual,...p})=>p)}});if(rev!==seq)return;ps.forEach((p,i)=>{cardMath.set(p,d.local_preview[i]);runs.get(p)?.replaceChildren(mathNode(d.local_preview[i],p.fields.expr))})}catch{}}
function anchor(){if(lastText&&parts.includes(lastText))return {anchor:lastText,offset:Math.min(lastText.text.length,lastRange[1])};const p=parts.at(-1);if(p?.type==='text')return {anchor:p,offset:p.text.length};return {anchor:null,offset:0}}
function addText(){if(edit||busy)return;checkpointDoc();const p=textPart(),a=anchor();if(a.anchor){const i=parts.indexOf(a.anchor);const before=a.anchor.text.slice(0,a.offset),after=a.anchor.text.slice(a.offset);a.anchor.text=before;parts.splice(i+1,0,p,...(after?[textPart(after,a.anchor.style,a.anchor.url)]:[]))}else parts.push(p);redraw(p,0);changed()}
function applyStyle(style,url=''){if(edit||busy)return;const p=lastText;if(!p||!parts.includes(p)){status('ابتدا متن را انتخاب کن.');return}checkpointDoc();const [a,b]=lastRange;if(b>a){const i=parts.indexOf(p),selected=textPart(p.text.slice(a,b),style,url,p.new_line&&!a);parts.splice(i,1,...(a?[textPart(p.text.slice(0,a),p.style,p.url,p.new_line)]:[]),selected,...(b<p.text.length?[textPart(p.text.slice(b),p.style,p.url)]:[]));redraw(selected,selected.text.length)}else{p.style=style;p.url=url;redraw(p,lastRange[1])}changed()}
function editState(on){$('struct-panel').hidden=!on;$('editor').classList.toggle('editing',on);$('add-math').disabled=on;$('add-text').disabled=on;$('text-style').disabled=on;$('clear-message').disabled=on;$('send').disabled=busy;$('send').textContent=on?'✓ ادامهٔ نوشتن':'انتخاب چت و ارسال ↗';$('preview').hidden=on;$('preview').disabled=busy;$('raw-mode').disabled=on;syncDocUndo()}
function openStructured(target=null,restored=null){if(!spec||edit||rawMode||busy)return;selectedFormula=target;edit={target,...anchor(),tree:target?.visual?S.clone(target.visual):S.seq()};if(restored)Object.assign(edit,restored);active=[0];selectedNode=null;undo=[];redo=[];rawFormula=!!target&&!target.visual;rawBackup='';window.LTXCode.field('formula-raw').value=target?.fields?.expr||'';if(restored){rawFormula=restored.rawFormula;rawBackup=restored.backup;window.LTXCode.field('formula-raw').value=restored.source}$('struct-display').checked=restored?restored.display:!!target?.display;$('struct-delete-formula').hidden=!target;$('onboarding').hidden=true;$('struct-search').value='';group='عمومی';$('palette-panel').hidden=true;$('palette-toggle').setAttribute('aria-expanded','false');dismissSystemKeyboard();$('link-panel').hidden=true;searchTyping=false;keyboardPage='numeric';upperCase=false;renderKeys();editState(true);redraw();renderMode();$('struct-controls').scrollTop=0;structStatus('');if(!rawFormula)focusSlot(active);else window.LTXCode.field('formula-raw').focus();revealFormulaOnce();saveSession()}
function closeEdit(){dismissSystemKeyboard();searchTyping=false;edit=null;syncVisualViewport();selectedNode=null;selectedFormula=null;editState(false);redraw();saveSession()}
function checkpoint(){undo.push({tree:S.clone(edit.tree),active:[...active],selected:selectedNode?[...selectedNode]:null,range:activeInput()?[activeInput().selectionStart,activeInput().selectionEnd]:null});if(undo.length>80)undo.shift();redo=[];syncUndo()}
function syncUndo(){$('struct-undo').disabled=!undo.length||busy;$('struct-redo').disabled=!redo.length||busy}
function afterEdit(path=active){active=path;selectedNode=null;structStatus('');renderStruct();focusSlot(active,path.offset);saveSession()}
function action(fn){const previous=S.clone(edit.tree),p=[...active],sel=selectedNode,oldUndo=undo.slice(),oldRedo=redo.slice();try{checkpoint();const next=fn();afterEdit(next||active)}catch(e){edit.tree=previous;undo=oldUndo;redo=oldRedo;afterEdit(p);selectedNode=sel;highlightSelection();structStatus(e.message,true)}}
const sign=(x,cls='math-sign')=>el('span',x,cls),cell=(...xs)=>{const a=el('span',null,'struct-cell');a.append(...xs);return a},wrap=(cls,...xs)=>{const a=el('span',null,cls);a.append(...xs);return a};
function renderStruct(){if(!edit)return;const root=$('struct-tree');root.replaceChildren();function draw(n,path,parent){if(n.type==='text'){const a=el('input');a.className='math-slot'+(parent?.children.length>1&&!n.value?' gap-slot':'');a.value=n.value;a.placeholder=parent?.children.length>1?'':'□';a.inputMode=!mobileMath&&nativeMathKeyboard?'text':'none';a.readOnly=mobileMath;if(mobileMath)a.tabIndex=-1;a.setAttribute('autocapitalize','off');a.dataset.path=JSON.stringify(path);a.dataset.gap=parent?.children.length>1?'yes':'no';a.setAttribute('aria-label',(()=>{for(let i=path.length-2;i>=0;i--){const parent=S.at(edit.tree,path.slice(0,i));if(parent.type!=='seq'&&parent.type!=='text')return S.defs[parent.type][path[i]]||'خانهٔ جدول'}return 'عبارت ریاضی'})());a.autocomplete='off';a.spellcheck=false;sizeSlot(a);a.onfocus=()=>{leaveSearch();active=path;selectedNode=null;highlightSelection();renderContext()};a.oninput=()=>{checkpoint();n.value=a.value;active=path;selectedNode=null;sizeSlot(a);syncUndo();renderContext();structStatus('');saveSession()};a.onkeyup=()=>{active=path;renderContext()};a.onpointerup=e=>{if(mobileMath){if(e.pointerType==='touch'&&a._tapStart&&Math.hypot(e.clientX-a._tapStart[0],e.clientY-a._tapStart[1])>12)return;focusSlot(path,offsetAt(a,e.clientX));return}leaveSearch();active=path;selectedNode=null;highlightSelection();renderContext()};if(mobileMath){a.onpointerdown=e=>{a._tapStart=[e.clientX,e.clientY];e.preventDefault()};a.onclick=e=>e.preventDefault();a.onfocus=()=>{a.blur();focusSlot(path,a.selectionStart??a.value.length)}}a.onkeydown=e=>{if(e.isComposing)return;if(mobileMath&&e.key.length===1&&!e.ctrlKey&&!e.metaKey&&!e.altKey){e.preventDefault();if(!smartKey(e.key,a))typeMath(e.key);return}if(mobileMath&&e.key==='Backspace'){e.preventDefault();eraseMath();return}if(['^','_','/'].includes(e.key)&&smartKey(e.key,a)){e.preventDefault();return}if(e.key==='Enter'||e.key==='Tab'){e.preventDefault();moveSlot(e.shiftKey?-1:1)}else if(e.key==='ArrowRight'&&a.selectionStart===a.value.length&&a.selectionEnd===a.value.length){e.preventDefault();moveSlot(1)}else if(e.key==='ArrowLeft'&&a.selectionStart===0&&a.selectionEnd===0){e.preventDefault();moveSlot(-1)}else if(['ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();moveVertical(e.key==='ArrowUp'?-1:1)}else if(e.key==='Backspace'&&a.selectionStart===0&&a.selectionEnd===0){e.preventDefault();eraseMath()}};a.onbeforeinput=e=>{if(!e.isComposing&&e.inputType==='insertText'&&['^','_','/'].includes(e.data)&&smartKey(e.data,a))e.preventDefault()};a.onpaste=e=>{e.preventDefault();pasteMath(a,e.clipboardData.getData('text/plain'))};return a}
 const a=el('span',null,'struct-node '+n.type);a.dataset.node=JSON.stringify(path);if(n.type==='seq'){n.children.forEach((c,i)=>a.append(draw(c,[...path,i],n)));return a}const slots=n.children.map((c,i)=>{const x=cell(draw(c,[...path,i],n));x.title=S.defs[n.type][i]||'خانهٔ جدول';return x});const op=x=>sign(x,'big-op');const bounds=(up,low)=>wrap('bounds',up,low);const del=x=>sign(x,'delimiter');
 if(n.type==='fraction'||n.type==='power'||n.type==='subscript')a.append(...slots);
 else if(['root','nthroot'].includes(n.type)){if(n.type==='nthroot'){slots[0].classList.add('root-index');a.append(slots[0])}slots.at(-1).classList.add('radicand');a.append(sign('√','radical'),slots.at(-1))}
 else if(n.type==='integral')a.append(sign('∫','integral-sign'),bounds(slots[1],slots[0]),slots[2],sign('d'),slots[3]);
 else if(n.type==='indefinite')a.append(sign('∫','integral-sign'),slots[0],sign('d'),slots[1]);
 else if(['sum','product'].includes(n.type))a.append(wrap('operator-stack',slots[1],op(n.type==='sum'?'∑':'∏'),slots[0]),slots[2]);
 else if(n.type==='limit')a.append(wrap('operator-stack',sign('lim'),wrap('struct-node',slots[0],sign('→'),slots[1])),slots[2]);
 else if(['derivative','partial','secondDerivative','secondPartial'].includes(n.type)){const d=n.type.toLowerCase().includes('partial')?'∂':'d',order=n.type.startsWith('second')?'²':'';a.append(wrap('fraction-stack',cell(sign(d+order)),cell(sign(d),slots[1],sign(order))),slots[0])}
 else if(n.type==='log'){slots[0].classList.add('log-base');a.append(sign('log'),slots[0],del('('),slots[1],del(')'))}
 else if(['sin','cos','tan','ln','exp'].includes(n.type))a.append(sign(n.type),del('('),slots[0],del(')'));
 else if(['max','min','argmax','argmin'].includes(n.type))a.append(wrap('operator-stack',sign(n.type.startsWith('arg')?'arg '+n.type.slice(3):n.type),slots[0]),slots[1]);
 else if(['paren','absolute','bracket','set','norm'].includes(n.type)){const pair={paren:['(',')'],absolute:['|','|'],bracket:['[',']'],set:['{','}'],norm:['‖','‖']}[n.type];a.append(del(pair[0]),slots[0],del(pair[1]))}
 else if(['matrix','cases'].includes(n.type)){const grid=wrap('grid-math',...slots);grid.style.gridTemplateColumns=`repeat(${n.cols||2},auto)`;if(n.type==='cases')a.append(sign('{','brace-delimiter'),grid);else a.append(el('span',null,'matrix-delimiter'),grid,el('span',null,'matrix-delimiter end'))}
 else if(n.type==='binomial')a.append(del('('),wrap('binomial-stack',...slots),del(')'));
 else if(['vector','hat','bar'].includes(n.type)){const w=wrap('marked-expr'+(n.type==='bar'?' overline':''));if(n.type!=='bar')w.append(sign(n.type==='vector'?'→':'ˆ','math-mark'));w.append(slots[0]);a.append(w)}
 else {slots[0].classList.add('math-'+n.type);a.append(slots[0])}return a}
 root.append(draw(edit.tree,[],null));fitSlots();root.onclick=e=>{if(e.target.closest('input'))return;const x=e.target.closest('[data-node]:not(.seq)');if(x){selectedNode=JSON.parse(x.dataset.node);highlightSelection()}};highlightSelection();syncUndo();renderContext()}
const measureCanvas=document.createElement('canvas');
function sizeSlot(a){const empty=!a.value;a.classList.toggle('empty-slot',empty);a.classList.toggle('gap-slot',empty&&a.dataset.gap==='yes');const ctx=measureCanvas.getContext('2d'),css=getComputedStyle(a);if(ctx){ctx.font=`${css.fontStyle} ${css.fontWeight} ${css.fontSize} ${css.fontFamily}`;}const width=ctx?ctx.measureText(a.value).width:[...a.value].length*10;a.style.width=empty?(a.classList.contains('gap-slot')?'.40em':'.92em'):Math.max(5,Math.ceil(width)+3)+'px';}
function fitSlots(){allSlots().forEach(sizeSlot)}
function allSlots(){return [...$('struct-tree').querySelectorAll('input.math-slot')]}
function activeInput(){return allSlots().find(x=>x.dataset.path===JSON.stringify(active))}
function widthOf(a,text){const ctx=measureCanvas.getContext('2d'),css=getComputedStyle(a);if(!ctx)return text.length*10;ctx.font=`${css.fontStyle} ${css.fontWeight} ${css.fontSize} ${css.fontFamily}`;return ctx.measureText(text).width}
function offsetAt(a,x){if(!a.value)return 0;const local=x-a.getBoundingClientRect().left;let best=0,distance=Infinity;for(let i=0;i<=a.value.length;i++){const d=Math.abs(local-widthOf(a,a.value.slice(0,i)));if(d<distance){distance=d;best=i}}return best}
function paintCaret(a){if(!mobileMath)return;for(const x of allSlots())x.classList.toggle('virtual-active',x===a);if(!a)return;const css=getComputedStyle(a),w=a.value?widthOf(a,a.value.slice(0,a.selectionStart??0)):a.clientWidth/2;a.style.setProperty('--caret-x',Math.max(0,Math.min(a.clientWidth-1,w))+'px')}
function focusSlot(path,offset){const a=allSlots().find(x=>x.dataset.path===JSON.stringify(path))||allSlots().find(x=>x.dataset.path.startsWith(JSON.stringify(path).slice(0,-1)+','))||allSlots()[0];if(!a)return;const pos=Math.max(0,Math.min(a.value.length,offset??a.value.length));if(mobileMath){leaveSearch();active=JSON.parse(a.dataset.path);selectedNode=null;a.setSelectionRange(pos,pos);paintCaret(a);highlightSelection();renderContext();return}a.focus({preventScroll:true});a.setSelectionRange(pos,pos);active=JSON.parse(a.dataset.path);a.scrollIntoView({block:'nearest',inline:'nearest'})}
function moveSlot(delta){const xs=allSlots(),i=xs.indexOf(activeInput()),next=xs[i+delta];if(next)focusSlot(JSON.parse(next.dataset.path),delta>0?0:next.value.length)}
function moveCaret(delta){const a=activeInput();if(!a)return;const from=a.selectionStart??0,to=a.selectionEnd??from;if(from!==to){focusSlot(active,delta<0?from:to);return}const next=from+delta;if(next>=0&&next<=a.value.length)focusSlot(active,next);else moveSlot(delta)}
function moveVertical(delta){const a=activeInput();if(!a)return;const r=a.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;let candidates=allSlots(),restricted=false;for(const p of ancestors(active)){const n=S.at(edit.tree,p),i=active[p.length];let target=null;if(n.type==='fraction'&&((delta>0&&i===0)||(delta<0&&i===1)))target=1-i;else if(n.type==='power'&&((delta<0&&i===0)||(delta>0&&i===1)))target=1-i;else if(n.type==='subscript'&&((delta>0&&i===0)||(delta<0&&i===1)))target=1-i;else if(n.type==='binomial'&&((delta>0&&i===0)||(delta<0&&i===1)))target=1-i;else if(['matrix','cases'].includes(n.type)){const j=i+delta*(n.cols||2);if(j>=0&&j<n.children.length)target=j}if(target!==null){const prefix=JSON.stringify([...p,target]).slice(0,-1)+',';candidates=candidates.filter(b=>b.dataset.path.startsWith(prefix));restricted=true;break}}let best=null,score=Infinity;for(const b of candidates){if(b===a)continue;const q=b.getBoundingClientRect(),dy=q.top+q.height/2-y;if(!restricted&&dy*delta<5)continue;const dx=q.left+q.width/2-x,sc=Math.abs(dy)+Math.abs(dx)*1.7+(b.classList.contains('gap-slot')?4:0);if(sc<score){score=sc;best=b}}if(best)focusSlot(JSON.parse(best.dataset.path),Math.min(a.selectionStart??0,best.value.length))}
function updateMobileText(a,from,to,text){checkpoint();const n=S.at(edit.tree,active);n.value=n.value.slice(0,from)+text+n.value.slice(to);a.value=n.value;sizeSlot(a);a.setSelectionRange(from+text.length,from+text.length);selectedNode=null;highlightSelection();paintCaret(a);structStatus('');renderContext();saveSession()}
function typeMath(text,replacePrefix=false){const a=activeInput();if(!a||busy)return;let from=a.selectionStart??a.value.length,to=a.selectionEnd??from;if(replacePrefix&&from===to){const m=a.value.slice(0,from).match(/[A-Za-z]+$/);if(m)from-=m[0].length}if(mobileMath){updateMobileText(a,from,to,text);return}action(()=>{const n=S.at(edit.tree,active);n.value=n.value.slice(0,from)+text+n.value.slice(to);return Object.assign([...active],{offset:from+text.length})})}
function eraseMath(){const a=activeInput();if(!a||busy)return;const from=a.selectionStart??0,to=a.selectionEnd??from;if(from===0&&to===0){if(selectedNode){const p=[...selectedNode];action(()=>S.removeNode(edit.tree,p));return}moveSlot(-1);return}if(mobileMath){updateMobileText(a,from===to?from-1:from,to,'');return}action(()=>{const n=S.at(edit.tree,active),start=from===to?from-1:from;n.value=n.value.slice(0,start)+n.value.slice(to);return Object.assign([...active],{offset:start})})}
function leaveStructure(){const path=ancestors(active)[0];if(!path)return;const parent=S.at(edit.tree,path.slice(0,-1)),i=path.at(-1);if(parent.children[i+1]?.type==='text')focusSlot([...path.slice(0,-1),i+1],0);else action(()=>{parent.children.splice(i+1,0,S.leaf());return Object.assign([...path.slice(0,-1),i+1],{offset:0})})}
function toggleNativeMath(){if(mobileMath)return;nativeMathKeyboard=!nativeMathKeyboard;for(const a of allSlots())a.inputMode=nativeMathKeyboard?'text':'none';$('math-native-keyboard').setAttribute('aria-pressed',String(nativeMathKeyboard));const a=activeInput();if(a){const from=a.selectionStart??0,to=a.selectionEnd??from;a.blur();a.focus();a.setSelectionRange(from,to)}}
function ancestors(path){const out=[];for(let i=path.length;i>0;i--){const p=path.slice(0,i);try{const n=S.at(edit.tree,p);if(n.type!=='seq'&&n.type!=='text')out.push(p)}catch{}}return out}
function highlightSelection(){for(const a of $('struct-tree').querySelectorAll('.selected-structure'))a.classList.remove('selected-structure');$('selection-tools').hidden=!selectedNode;if(!selectedNode)return;const n=S.at(edit.tree,selectedNode);[...$('struct-tree').querySelectorAll('[data-node]')].find(a=>a.dataset.node===JSON.stringify(selectedNode))?.classList.add('selected-structure');$('struct-unwrap').hidden=n.children.length!==1;const list=$('structure-changes');list.replaceChildren();const families=[['root','nthroot'],['integral','indefinite'],['derivative','partial','secondDerivative','secondPartial'],['paren','absolute','bracket','set','norm']];for(const k of families.find(g=>g.includes(n.type))||[]){if(k!==n.type){const tool=P.tools.find(t=>t.id===k);list.append(btn(tool.name,()=>{const path=[...selectedNode];action(()=>S.changeNode(edit.tree,path,k))}))}}}
function smartKey(key,a){if(!edit||rawFormula||busy||!a)return false;const from=a.selectionStart??a.value.length,to=a.selectionEnd??from;const k={'^':'power','_':'subscript','/':'fraction'}[key];if(!k)return false;action(()=>S.insert(edit.tree,active,k,from,to));return true}
function pasteMath(a,source){if(!edit||rawFormula||busy)return;if(source.length>4096){structStatus('فرمول چسبانده‌شده بیش از حد طولانی است.',true);return}const from=a.selectionStart??a.value.length,to=a.selectionEnd??from;let parsed=null;try{parsed=S.parseStructured(source)}catch{}if(!parsed||!parsed.children.some(n=>n.type!=='text')){try{const linear=S.parseLinear(source);if(linear){S.latex(linear);parsed=linear}}catch{parsed=null}}if(parsed&&parsed.children.some(n=>n.type!=='text')){action(()=>{const n=S.at(edit.tree,active),parent=S.at(edit.tree,active.slice(0,-1)),i=active.at(-1);parent.children.splice(i,1,S.leaf(n.value.slice(0,from)),...parsed.children,S.leaf(n.value.slice(to)));return [...active.slice(0,-1),i+parsed.children.length+1]});return}if(/[\\{}$&]/.test(source)){const empty=edit.tree.children.length===1&&edit.tree.children[0].type==='text'&&!edit.tree.children[0].value;if(empty){rawFormula=true;rawBackup='';window.LTXCode.field('formula-raw').value=source;renderMode();window.LTXCode.field('formula-raw').focus();structStatus('سورس در حالت اختیاری LaTeX حفظ شد.');saveSession()}else structStatus('این سورس در خانهٔ تصویری قابل‌درج نیست؛ از LaTeX اختیاری استفاده کن.',true);return}checkpoint();const n=S.at(edit.tree,active);n.value=n.value.slice(0,from)+source+n.value.slice(to);a.value=n.value;a.setSelectionRange(from+source.length,from+source.length);sizeSlot(a);saveSession();renderContext();if(source.includes('/'))structStatus('عبارت تقسیم به همان شکل حفظ شد. در صورت نیاز، کسر را خودت انتخاب کن.');else structStatus('')}
function insertTool(t,replacePrefix=false){if(!edit||rawFormula||busy)return;leaveSearch();const a=activeInput();if(!a)return;let from=a.selectionStart??a.value.length,to=a.selectionEnd??from;if(replacePrefix&&from===to){const m=a.value.slice(0,from).match(/[A-Za-z]+$/);if(m)from-=m[0].length}if(t.kind==='symbol'){typeMath(t.glyph,replacePrefix);return}action(()=>selectedNode?S.wrapNode(edit.tree,selectedNode,t.id):(replacePrefix?(()=>{const n=S.at(edit.tree,active);n.value=n.value.slice(0,from)+n.value.slice(to);return S.insert(edit.tree,active,t.id,from,from,{implicit:false})})():S.insert(edit.tree,active,t.id,from,to)));}
function toolButton(t,compact=false,replacePrefix=false){const b=btn('',()=>insertTool(t,replacePrefix),compact?'symbol-button':'tile');b.dataset.kind=t.id;b.title=t.name;b.setAttribute('aria-label',t.name);b.onpointerdown=e=>e.preventDefault();const glyph=el('span',t.glyph,'glyph');if(t.id==='fraction'){glyph.classList.add('key-fraction');glyph.replaceChildren(el('span','□'),el('span','□'))}b.append(glyph);if(!compact)b.append(el('span',t.name,'tile-label'));return b}
function renderPalette(){const target=$('struct-tools');target.replaceChildren();const q=$('struct-search').value;for(const t of P.search(q,group)){if(!q.trim()&&fixed.includes(t.id))continue;target.append(toolButton(t))}if(!target.children.length)target.append(el('p','نتیجه‌ای پیدا نشد.'));$('struct-categories').value=group}
function renderContext(){if(!edit||rawFormula)return;const out=$('struct-context');out.replaceChildren();const a=activeInput(),prefix=a?.value.slice(0,a.selectionStart??a.value.length).match(/[A-Za-z]+$/)?.[0];if(prefix?.length>=2){const suggestions=P.suggest(prefix);for(const t of suggestions)out.append(toolButton(t,true,true));if(suggestions.length)return}
 const path=ancestors(active)[0];const n=path?S.at(edit.tree,path):null;let chars=['∞','α','θ','≤','≥','≠'];if(n?.type==='power')chars=['n','∞','α'];if(n?.type==='limit'||n?.type==='integral')chars=['∞','α','θ'];if(n?.type==='matrix'||n?.type==='cases'){chars=['∞'];for(const axis of n.type==='cases'?['rows']:['rows','cols'])for(const delta of [1,-1]){const b=btn((delta===1?'+':'−')+(axis==='rows'?' سطر':' ستون'),()=>action(()=>{S.resizeGrid(n,axis,delta);return path}), 'context-label');b.onpointerdown=e=>e.preventDefault();out.append(b)}}for(const c of chars)out.append(toolButton({id:c,glyph:c,name:c,kind:'symbol'},true))}
function renderMode(){syncVisualViewport();$('struct-tree').hidden=rawFormula;$('struct-controls').hidden=rawFormula;$('math-navigation').hidden=rawFormula;$('formula-raw-panel').hidden=!rawFormula;$('struct-latex').hidden=rawFormula;if(!rawFormula)renderStruct()}
function switchToRaw(){try{rawBackup=S.latex(edit.tree,false);window.LTXCode.field('formula-raw').value=rawBackup;rawFormula=true;renderMode();window.LTXCode.field('formula-raw').focus();saveSession()}catch(e){structStatus(e.message,true)}}
function switchToVisual(){const src=window.LTXCode.field('formula-raw').value;if(src===rawBackup&&edit.tree&&!(edit.target&&!edit.target.visual&&!rawBackup)){dismissSystemKeyboard();rawFormula=false;renderMode();focusSlot(active);saveSession();return}try{edit.tree=S.parseStructured(src);dismissSystemKeyboard();rawFormula=false;active=[0];renderMode();focusSlot(active);saveSession();return}catch{}structStatus('این سورس را نمی‌توان بدون تغییر به حالت تصویری تبدیل کرد. سورس محفوظ است.',true)}
// Formula insertion is defined once in the unified document controller below.
function setRawMode(on){if(edit||busy)return;rawMode=on;$('raw-panel').hidden=!on;$('editor').hidden=on;$('advanced').hidden=on;changed();if(on)window.LTXCode.field('raw').focus()}
function validStoredPart(p){return !!p&&typeof p==='object'&&(p.type==='text'?typeof p.text==='string'&&styles.some(([id])=>id===p.style):p.type==='math'&&typeof p.kind==='string'&&p.fields&&typeof p.fields==='object'&&!Array.isArray(p.fields)&&Object.values(p.fields).every(v=>typeof v==='string'));}
function restore(){if(!ticket)return false;try{const d=JSON.parse(sessionStorage.getItem('ltx-current-'+ticket));if(!d||d.v!==1||Date.now()-d.at>3600000||!Array.isArray(d.parts)||d.parts.length>10000||!d.parts.every(validStoredPart))return false;restoring=true;parts.splice(0,parts.length,...d.parts);window.LTXCode.field('raw').value=d.raw||'';rawMode=!!d.rawMode;$('raw-panel').hidden=!rawMode;$('editor').hidden=rawMode;$('advanced').hidden=rawMode;redraw();if(d.edit&&!rawMode){const e=d.edit;openStructured(parts[e.target]||null,{...e,target:parts[e.target]||null,anchor:parts[e.anchor]||null})}return true}catch{return false}finally{restoring=false}}
for(const [k,v] of styles){const o=el('option',v);o.value=k;$('text-style').append(o)}
$('text-style').onpointerdown=()=>{if(lastText&&runs.has(lastText))lastRange=textOffset(runs.get(lastText))||lastRange};$('text-style').onchange=()=>{const v=$('text-style').value;if(v==='url'){$('link-panel').hidden=false;$('link-url').value=lastText?.url||'';$('link-url').focus()}else{$('link-panel').hidden=true;applyStyle(v)}};
$('apply-link').onclick=()=>{const u=$('link-url').value.trim();try{const x=new URL(u);if(!['http:','https:'].includes(x.protocol)||!x.hostname||x.username||x.password)throw Error();applyStyle('url',u);$('link-panel').hidden=true}catch{status('آدرس کامل لینک را با https:// یا http:// وارد کن.')}};
$('parts').onpointerdown=e=>{if(e.target===$('parts')&&!edit){const p=parts.filter(p=>p.type==='text').at(-1);if(p){e.preventDefault();focusText(p)}}};
$('add-math').onpointerdown=e=>e.preventDefault();$('add-math').onclick=()=>openStructured();$('add-text').onclick=addText;$('help-toggle').onclick=()=>{$('help').hidden=!$('help').hidden};$('close-help').onclick=()=>{$('help').hidden=true};
$('doc-undo').onclick=()=>{if(!docPast.length||edit||busy)return;docFuture.push(capture());restoreDoc(docPast.pop());syncDocUndo()};$('doc-redo').onclick=()=>{if(!docFuture.length||edit||busy)return;docPast.push(capture());restoreDoc(docFuture.pop());syncDocUndo()};$('clear-message').onclick=()=>{if(edit||busy)return;if(parts.some(p=>p.type==='math'||p.text.trim())&&!confirm('پیام فعلی پاک شود؟'))return;checkpointDoc();parts.splice(0,parts.length,textPart());lastText=null;redraw(parts[0],0);changed()};
$('toggle-display').onclick=()=>{if(selectedFormula){checkpointDoc();selectedFormula.display=!selectedFormula.display;redraw();changed()}};$('delete-formula').onclick=()=>{if(selectedFormula){checkpointDoc();parts.splice(parts.indexOf(selectedFormula),1);selectedFormula=null;redraw();changed()}};
for(const k of fixed){const t=P.tools.find(t=>t.id===k);$('struct-fixed').append(toolButton(t))}
const keyPages={numeric:['7','8','9','÷','4','5','6','×','1','2','3','−','0','.','=','+','x','y','π','⌫'],latin:[...'qwertyuiopasdfghjklzxcvbnm','⌫'],greek:[...'αβγδεζηθικλμνξοπρστυφχψω','⌫'],persian:[...'ضصثقفغعهخحجچشسیبلاتنمکگظطزرذدپوژآ',' ','⌫']};
const upperGreek='ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ';
function keyAction(c){if(searchTyping){const a=$('struct-search');const from=a.selectionStart??a.value.length,to=a.selectionEnd??from,start=c==='⌫'&&from===to?Math.max(0,from-1):from;const t=c==='⌫'?'':c;a.value=a.value.slice(0,start)+t+a.value.slice(to);a.setSelectionRange(start+t.length,start+t.length);a.dispatchEvent(new Event('input'));return}if(c==='⌫')eraseMath();else if(c==='÷')smartKey('/',activeInput());else typeMath(c)}
function renderKeys(){const pad=$('math-keypad');pad.replaceChildren();pad.dataset.page=keyboardPage;let keys=keyPages[keyboardPage];if(upperCase&&(keyboardPage==='latin'||keyboardPage==='greek'))keys=keys.map(c=>c==='⌫'?c:c.toUpperCase());if(searchTyping&&keyboardPage==='latin')keys=[...keys.slice(0,-1),' ','⌫'];for(const c of keys){const b=btn(c===' '?'␣':c,()=>keyAction(c),'math-key');b.dataset.key=c;b.setAttribute('aria-label',c==='⌫'?'حذف':c==='÷'?'تقسیم':c===' '?'فاصله':c);b.onpointerdown=e=>e.preventDefault();pad.append(b)}for(const b of $('math-key-pages').querySelectorAll('[data-page]')){b.hidden=b.dataset.page==='persian'&&!searchTyping;b.setAttribute('aria-pressed',String(b.dataset.page===keyboardPage))}$('math-shift').hidden=!['latin','greek'].includes(keyboardPage);$('math-shift').setAttribute('aria-pressed',String(upperCase));$('math-search-done').hidden=!searchTyping}
for(const [page,label] of [['numeric','123'],['latin','ABC'],['greek','αβγ'],['persian','فارسی']]){const b=btn(label,()=>{keyboardPage=page;upperCase=false;renderKeys()});b.dataset.page=page;b.onpointerdown=e=>e.preventDefault();$('math-key-pages').append(b)}
$('math-shift').onclick=()=>{upperCase=!upperCase;renderKeys()};$('math-shift').onpointerdown=e=>e.preventDefault();$('math-search-done').onclick=()=>{leaveSearch();focusSlot(active)};$('math-search-done').onpointerdown=e=>e.preventDefault();$('math-native-keyboard').hidden=mobileMath;
if(mobileMath){const a=$('struct-search');a.readOnly=true;a.inputMode='none';a.tabIndex=-1;a.onpointerdown=e=>e.preventDefault();a.onfocus=()=>a.blur();a.onclick=e=>{e.preventDefault();if(!searchTyping){searchTyping=true;keyboardPage='persian';a.setSelectionRange(a.value.length,a.value.length);paintCaret(null);renderKeys()}};document.documentElement.classList.add('mobile-math');$('struct-panel').addEventListener('pointerdown',e=>{if(visualMobile()&&e.target.closest('button')&&!e.target.closest('#ml-keyboard-host'))e.preventDefault()},true);$('add-math').addEventListener('pointerdown',e=>e.preventDefault());$('visual-mode').addEventListener('pointerdown',e=>e.preventDefault())}
renderKeys();
for(const [id,fn] of [['math-up',()=>moveVertical(-1)],['math-down',()=>moveVertical(1)],['math-exit',leaveStructure],['math-native-keyboard',toggleNativeMath]]){const b=$(id);b.onclick=fn;b.onpointerdown=e=>e.preventDefault()}
for(const id of ['struct-prev','struct-next','struct-select','struct-undo','struct-redo'])$(id).onpointerdown=e=>e.preventDefault();for(const g of P.groups){const o=el('option',g);o.value=g;$('struct-categories').append(o)}$('struct-categories').onchange=()=>{group=$('struct-categories').value;$('struct-search').value='';renderPalette()};
$('palette-toggle').onclick=()=>{$('palette-panel').hidden=!$('palette-panel').hidden;$('palette-toggle').setAttribute('aria-expanded',String(!$('palette-panel').hidden));renderPalette()};$('struct-search').oninput=()=>{$('palette-panel').hidden=false;$('palette-toggle').setAttribute('aria-expanded','true');renderPalette()};
$('struct-prev').onclick=()=>moveCaret(-1);$('struct-next').onclick=()=>moveCaret(1);$('struct-select').onclick=()=>{const xs=ancestors(active);if(!xs.length)return;const i=xs.findIndex(x=>JSON.stringify(x)===JSON.stringify(selectedNode));selectedNode=xs[(i+1)%xs.length];highlightSelection()};
$('struct-unwrap').onclick=()=>{if(selectedNode){const p=[...selectedNode];action(()=>S.unwrapNode(edit.tree,p))}};$('struct-remove').onclick=()=>{if(selectedNode){const p=[...selectedNode];action(()=>S.removeNode(edit.tree,p))}};
$('struct-undo').onclick=()=>{if(!undo.length||busy)return;redo.push({tree:S.clone(edit.tree),active:[...active],selected:selectedNode,range:activeInput()?[activeInput().selectionStart,activeInput().selectionEnd]:null});const s=undo.pop();edit.tree=s.tree;afterEdit(Object.assign(s.active,{offset:s.range?.[0]}));if(s.range)activeInput()?.setSelectionRange(...s.range)};$('struct-redo').onclick=()=>{if(!redo.length||busy)return;undo.push({tree:S.clone(edit.tree),active:[...active],selected:selectedNode,range:activeInput()?[activeInput().selectionStart,activeInput().selectionEnd]:null});const s=redo.pop();edit.tree=s.tree;afterEdit(Object.assign(s.active,{offset:s.range?.[0]}));if(s.range)activeInput()?.setSelectionRange(...s.range)};
$('struct-cancel').onclick=()=>{if(!busy)closeEdit()};$('struct-delete-formula').onclick=()=>{if(busy||!edit?.target)return;const i=parts.indexOf(edit.target);if(i<0)return;checkpointDoc();parts.splice(i,1);closeEdit();changed()};$('struct-latex').onclick=switchToRaw;$('visual-mode').onclick=switchToVisual;$('formula-raw').oninput=()=>saveSession();$('struct-display').onchange=()=>saveSession();
$('raw-mode').onclick=()=>{if(parts.some(p=>p.type==='math'||p.text.trim())&&!confirm(tr('سورس کل پیام پیش‌نویس جداگانه دارد. نوشتهٔ تصویری حفظ می‌شود. ادامه؟','The source editor uses a separate draft. Your visual draft is preserved. Continue?')))return;setRawMode(true)};$('simple-mode').onclick=()=>setRawMode(false);$('raw').oninput=()=>changed();
$('close-preview').onclick=()=>{cancelPreview();$('preview-card').hidden=true;};
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('command').value);status('فرمان کپی شد.')}catch{$('command').select();status('فرمان را کپی کن.')}};
function viewport(){const v=window.visualViewport;if(v)document.documentElement.style.setProperty('--keyboard-offset',(visualMobile()||Math.abs(v.scale-1)>.05?0:Math.max(0,innerHeight-v.height-v.offsetTop))+'px')}
function theme(){document.documentElement.dataset.theme=tg?.colorScheme==='dark'||(!tg?.colorScheme&&matchMedia('(prefers-color-scheme:dark)').matches)?'dark':'light'}
async function init(){theme();viewport();window.visualViewport?.addEventListener('resize',viewport);window.visualViewport?.addEventListener('scroll',viewport);try{tg?.onEvent?.('themeChanged',theme);matchMedia('(prefers-color-scheme:dark)').addEventListener?.('change',theme);tg?.ready();tg?.expand();if(!ticket&&tg?.initData){const boot=await req('/api/bootstrap',{initData:tg.initData});ticket=boot.ticket;window.LTXStartup?.bindTicket(ticket);const here=new URL(location.href);here.searchParams.set('ticket',ticket);history.replaceState(null,'',here);}spec=await req('/api/open');resolveInitialLocale();const startupDraft=await window.LTXStartup?.prepare();if(storedMathNeedsEngine())await loadMathEngine().catch(()=>{});const restored=restore();if(!restored){parts.push(textPart());if(spec.seed){if(/\$|\\\(|\\\[|^!rich|^!ltxdoc|^=/.test(spec.seed)){window.LTXCode.field('raw').value=spec.seed==='='?'':spec.seed.startsWith('=')?'$'+spec.seed.slice(1).trim()+'$':spec.seed;setRawMode(true)}else parts[0].text=spec.seed}redraw();lastText=parts[0];lastRange=[parts[0].text.length,parts[0].text.length];changed()}adoptStartupDraft(startupDraft,restored);renderPalette()}catch(e){window.LTXStartup?.resume();spec=null;status(e.message||'صفحه را دوباره باز کن.');$('send').disabled=true;$('retry-open').hidden=false;}}
/* LTX MathLive integration. One persistent MathfieldElement per editing session. */
let ML=window.MathLive;
let mlReady=!!ML&&!!customElements.get('math-field');
const embeddedMath=window.self!==window.top;
const mathVKPolicy=embeddedMath?'sandboxed':'manual';
let mf=null,mlOriginal='',mlCanonical='',mlDirty=false;
const safeML=s=>typeof s==='string'&&s.length<=16000&&!/\\(?:href|url|html\w*|includegraphics|class|style|cssId|require|def|gdef|edef|newcommand|renewcommand|input|write|openout|special)\b/i.test(s);
const validML=s=>{try{return safeML(s)&&(!s.trim()||(!ML.validateLatex||!ML.validateLatex(s).length))}catch{return false}};
if(mlReady){
 MathfieldElement.fontsDirectory='/vendor/mathlive-262ef9aec0d3555764ba/fonts';MathfieldElement.soundsDirectory=null;
 MathfieldElement.keypressVibration=false;
}
const oldNode=mathNode;
mathNode=function(item,expr){
 const src=expr||item?.source||'';
 if(!mlReady||!src||!validML(src))return oldNode(item,expr);
 try{
  const span=el('span',null,'ml-preview');span.dir='ltr';
  const markup=ML.convertLatexToMarkup(src,{defaultMode:'inline-math'});
  // Keep only inert mathematical markup; scripts and external URLs are not needed.
  const template=document.createElement('template');template.innerHTML=window.LTXDocument.sanitizeMath(markup);
  for(const n of template.content.querySelectorAll('script,iframe,object,embed,link,style,form,input,button,textarea,foreignObject,img,audio,video'))n.remove();
  for(const n of template.content.querySelectorAll('*'))for(const a of [...n.attributes])if(/^on/i.test(a.name)||/^(src|srcdoc|href|xlink:href|action|formaction)$/i.test(a.name)||(/^(style|fill|stroke)$/i.test(a.name)&&/url\s*\(/i.test(a.value)))n.removeAttribute(a.name);
  span.append(template.content);return span;
 }catch{return oldNode(item,expr)}
};
const mlTemplates={fraction:'\\frac{#@}{#?}',root:'\\sqrt{#0}',nthroot:'\\sqrt[#?]{#0}',paren:'\\left(#0\\right)',absolute:'\\left|#0\\right|',bracket:'\\left[#0\\right]',set:'\\left\\{#0\\right\\}',norm:'\\left\\lVert #0\\right\\rVert',binomial:'\\binom{#0}{#?}',integral:'\\int_{#?}^{#?} #0\\,d#?',indefinite:'\\int #0\\,d#?',sum:'\\sum_{#?}^{#?} #0',product:'\\prod_{#?}^{#?} #0',limit:'\\lim_{#?\\to #?} #0',derivative:'\\frac{d}{d#?}#0',partial:'\\frac{\\partial}{\\partial #?}#0',secondDerivative:'\\frac{d^2}{d#?^2}#0',secondPartial:'\\frac{\\partial^2}{\\partial #?^2}#0',log:'\\log_{#?}\\left(#0\\right)',matrix:'\\begin{pmatrix}#?&#?\\\\#?&#?\\end{pmatrix}',cases:'\\begin{cases}#?&#?\\\\#?&#?\\end{cases}'};
for(const id of ['sin','cos','tan','ln','exp'])mlTemplates[id]='\\'+id+'\\left(#0\\right)';
for(const id of ['max','min','argmax','argmin'])mlTemplates[id]=(id.startsWith('arg')?'\\operatorname{arg '+id.slice(3)+'}':'\\'+id)+'_{#?} #0';
for(const [id,cmd] of Object.entries({vector:'vec',hat:'hat',bar:'bar',bold:'mathbf',blackboard:'mathbb',calligraphic:'mathcal'}))mlTemplates[id]='\\'+cmd+'{#@}';
function mlSource(){return mf?(mlDirty?mf.value:mlOriginal):window.LTXCode.field('formula-raw').value}
function mlSync(){if(!mf||!edit||rawFormula)return;mlDirty=mf.value!==mlCanonical;window.LTXCode.field('formula-raw').value=mlSource();structStatus('');saveSession()}
function mlCommand(c){if(!mf||busy||rawFormula)return;mf.executeCommand(c);mlSync()}
function mlInsert(s,mode='auto'){if(!mf||busy||rawFormula)return;mf.insert(s,{format:'latex',mode,selectionMode:'placeholder',focus:false,scrollIntoView:false});mlSync()}
function mlOpen(src){
 if(!mlReady||!validML(src))return false;
 if(mf){mf.remove();mf=null}
 // Mount the real keyboard locally before creating any field in an iframe.
 // Older pinned MathLive builds mount it when the sandboxed field connects.
 if(embeddedMath&&typeof ML.initVirtualKeyboardInCurrentBrowsingContext==='function'&&!vkConfigured)ML.initVirtualKeyboardInCurrentBrowsingContext();
 mf=document.createElement('math-field');mf.id='ltx-mathfield';mf.setAttribute('aria-label',document.documentElement.lang==='en'?'Math editor':'ویرایش ریاضی');mf.setAttribute('dir','ltr');mf.setAttribute('inputmode','none');
 mf.mathVirtualKeyboardPolicy=mathVKPolicy;mf.smartMode=false;mf.smartFence=true;mf.smartSuperscript=false;
 $('struct-tree').replaceChildren(mf);mf.menuItems=[];mf.defaultMode='math';
 mf.value=src;mlOriginal=src;mlCanonical=mf.value;mlDirty=false;
 mf.addEventListener('input',mlSync);
 mf.addEventListener('focusin',e=>{const field=e.currentTarget;rememberVKFocus(field);if(mobileMath){const sink=field.shadowRoot?.activeElement;if(sink?.matches('input,textarea,[contenteditable]'))sink.setAttribute('inputmode','none')}});
 if(mobileMath){for(const sink of mf.shadowRoot?.querySelectorAll('input,textarea,[contenteditable]')||[])sink.setAttribute('inputmode','none')}
 window.LTXCode.field('formula-raw').value=src;return true;
}
const oldOpen=openStructured,oldClose=closeEdit;
openStructured=function(target=null,restored=null){
 if(!spec||edit||rawMode||busy)return;
 let src=target?.fields?.expr||'';
 if(restored){src=restored.source||'';if(!restored.rawFormula&&!src&&restored.tree)try{src=S.latex(restored.tree,false)}catch{}}
 selectedFormula=target;edit={target,...anchor(),tree:S.seq()};if(restored)Object.assign(edit,restored);
 active=[0];selectedNode=null;undo=[];redo=[];rawFormula=!!restored?.rawFormula||!mlReady||!validML(src);rawBackup=src;
 window.LTXCode.field('formula-raw').value=src;$('struct-display').checked=restored?restored.display:!!target?.display;$('struct-delete-formula').hidden=!target;
 $('onboarding').hidden=true;$('struct-search').value='';group='عمومی';$('palette-panel').hidden=true;$('palette-toggle').setAttribute('aria-expanded','false');dismissSystemKeyboard();$('link-panel').hidden=true;searchTyping=false;keyboardPage='numeric';upperCase=false;renderKeys();editState(true);redraw();
 if(!rawFormula&&!mlOpen(src))rawFormula=true;renderMode();$('struct-controls').scrollTop=0;structStatus(rawFormula&&!restored?.rawFormula?'این سورس در حالت LaTeX حفظ شده است.':'');
 if(rawFormula)window.LTXCode.field('formula-raw').focus();saveSession();
};
closeEdit=function(){if(mf){const closing=mf;mf=null;closing.blur();closing.remove()}oldClose()};
renderMode=function(){syncVisualViewport();$('struct-tree').hidden=rawFormula;$('struct-controls').hidden=rawFormula;$('math-navigation').hidden=rawFormula;$('formula-raw-panel').hidden=!rawFormula;$('struct-latex').hidden=rawFormula;$('selection-tools').hidden=true;$('struct-context').hidden=true;};
switchToRaw=function(){if(!mf)return;rawBackup=mlSource();window.LTXCode.field('formula-raw').value=rawBackup;rememberVKFocus(mf);mf.blur();rawFormula=true;renderMode();window.LTXCode.field('formula-raw').focus();saveSession()};
switchToVisual=function(){const src=window.LTXCode.field('formula-raw').value;if(!mlReady||!validML(src)){structStatus('سورس در حالت LaTeX حفظ شد؛ تبدیل تصویری معتبر نیست.',true);return}dismissSystemKeyboard();rawFormula=false;if(!mlOpen(src)){rawFormula=true;renderMode();return}renderMode();saveSession()};
insertTool=function(t){if(!edit||rawFormula||busy)return;leaveSearch();if(t.kind==='symbol'){mlInsert(S.unicode[t.glyph]||t.glyph,'math');return}if(t.id==='power'){mlCommand('moveToSuperscript');return}if(t.id==='subscript'){mlCommand('moveToSubscript');return}const s=mlTemplates[t.id]||t.template;if(s)mlInsert(s,'math');else structStatus('این ابزار در حالت تصویری در دسترس نیست.',true)};
focusSlot=function(){};
moveCaret=d=>mlCommand(d<0?'moveToPreviousChar':'moveToNextChar');moveVertical=d=>mlCommand(d<0?'moveUp':'moveDown');
leaveStructure=()=>mlCommand('moveAfterParent');eraseMath=()=>mlCommand('deleteBackward');
smartKey=(c)=>{if(c==='/'){mlInsert(mlTemplates.fraction,'math');return true}if(c==='^'||c==='_'){mlCommand(c==='^'?'moveToSuperscript':'moveToSubscript');return true}return false};
typeMath=(s)=>{if(smartKey(s))return;mlInsert(S.unicode[s]||({'−':'-','÷':'\\div ','×':'\\times '}[s])||s)};
syncUndo=function(){$('struct-undo').disabled=busy||!mf;$('struct-redo').disabled=busy||!mf};
$('struct-undo').onclick=()=>mlCommand('undo');$('struct-redo').onclick=()=>mlCommand('redo');$('struct-select').onclick=()=>mlCommand('selectGroup');$('math-exit').onclick=leaveStructure;$('struct-latex').onclick=switchToRaw;$('visual-mode').onclick=switchToVisual;$('math-native-keyboard').hidden=true;
$('math-native-keyboard').style.display='none';
$('struct-tree').classList.add('mathlive-tree');

/* UX13: MathLive's native virtual keyboard, attached to a stable dock. */
// Read the keyboard only after sandboxed initialization, never retain the iframe proxy.
let vk=null;const vkHost=$('ml-keyboard-host');
const faKey=c=>({label:c,insert:'\\text{'+c+'}'});
const faLayout={label:'فارسی',tooltip:'حروف فارسی در فرمول',rows:[
 [...'ضصثقفغعهخح'].map(faKey), [...'جچشسیبلاتن'].map(faKey),
 [...'مکگظطزرذدپ'].map(faKey),[...['و','ژ','آ','ء','ٔ','ی',' '].map(faKey),{label:'⌫',class:'action',command:'deleteBackward'}]
]};
let vkConfigured=false;
function setupVK(){
 if(vkConfigured)return true;
 const candidate=window.mathVirtualKeyboard;
 // A local keyboard exposes a readable container; the iframe proxy does not.
 if(!candidate||typeof candidate.container==='undefined'){
  structStatus(tr('صفحه‌کلید ریاضی در این محیط آماده نیست؛ از ابزارها یا LaTeX استفاده کن.','Math keyboard is unavailable here; use the tools or LaTeX.'),true);return false;
 }
 candidate.container=vkHost;
 candidate.alphabeticLayout='qwerty';candidate.layouts=['numeric','symbols','alphabetic','greek',faLayout];
 candidate.addEventListener('geometrychange',()=>{if(!vkHost.hidden){const h=candidate.boundingRect.height;if(h>0)vkHost.style.height=Math.ceil(h)+'px'}});
 vk=candidate;vkConfigured=true;return true;
}
// UX16 focus readiness: never expose keys before a live field can receive them.
// MathLive may finish mounting/focusing on a later animation frame.
let vkEpoch=0,vkFrame=0,vkPending=null;
function activeVKField(){return mf&&mf.isConnected&&edit&&!rawFormula&&!searchTyping&&!busy?mf:null;}
function cancelVKWait(){++vkEpoch;if(vkFrame)cancelAnimationFrame(vkFrame);vkFrame=0;vkPending=null;}
// Preserve the actual focus target inside this specific MathLive instance.
// A mobile field can remain mounted but its public focus() can fail after blur.
// Use only the previously focused, still-connected element of that field's own
// shadow root. Do not replace the field, synthesize focus events or insert text.
const vkFocusTargets=new WeakMap();
function rememberVKFocus(field){
 if(!field||document.activeElement!==field)return;
 const sink=field.shadowRoot?.activeElement;
 if(sink instanceof HTMLElement&&sink.isConnected&&sink.getRootNode()===field.shadowRoot)vkFocusTargets.set(field,sink);
}
function focusVKField(field){
 if(activeVKField()!==field)return false;
 if(document.activeElement!==field){
  field.focus({preventScroll:true});
  if(document.activeElement!==field){
   const sink=vkFocusTargets.get(field);
   if(sink?.isConnected&&sink.getRootNode()===field.shadowRoot){
    // Native DOM focus bypasses a stale MathLive focus guard, but never bypasses
    // the browser's actual focus checks or MathLive's normal focus event path.
    if(mobileMath&&sink.matches('input,textarea,[contenteditable]'))sink.setAttribute('inputmode','none');
    HTMLElement.prototype.focus.call(sink,{preventScroll:true});
   }
  }
 }
 if(document.activeElement!==field)return false;
 rememberVKFocus(field);return true;
}
function connectVK(field){if(!vk||!focusVKField(field))return false;
 vk.connect?.();return true;
}
function hideVK(){cancelVKWait();vkHost.hidden=true;vkHost.inert=true;if(vk)vk.hide({animate:false});}
function showVK(){const field=activeVKField();if(!field||!setupVK())return;cancelVKWait();const epoch=vkEpoch;
 vkHost.hidden=true;vkHost.inert=true;vkPending=field;
 for(const sink of field.shadowRoot?.querySelectorAll('input,textarea,[contenteditable]')||[])sink.setAttribute('inputmode','none');
 let stable=0,attempts=0,started=performance.now();
 const current=()=>epoch===vkEpoch&&activeVKField()===field;
 const tick=()=>{vkFrame=0;if(!current()){if(epoch===vkEpoch)vkPending=null;return;}
  if(document.activeElement===field){
   if(++stable>=2){
    if(!connectVK(field)){stable=0;vkFrame=requestAnimationFrame(tick);return;}
    vkHost.hidden=false;vk.show({animate:false});
    const h=vk.boundingRect.height;if(h>0)vkHost.style.height=Math.ceil(h)+'px';
    if(document.activeElement===field){vkHost.inert=false;vkPending=null;return;}
    vkHost.hidden=true;stable=0;
   }
  }else{stable=0;if(attempts%4===0)focusVKField(field);}
  attempts++;
  if(performance.now()-started>=1500||attempts>=90){vkPending=null;structStatus(document.documentElement.lang==='en'?'Tap the formula to activate the keyboard.':'برای فعال‌کردن صفحه‌کلید، روی فرمول بزن.',true);return;}
  vkFrame=requestAnimationFrame(tick);
 };
 // Request focus in the originating gesture, then wait for real readiness.
 focusVKField(field);vkFrame=requestAnimationFrame(tick);
}
// Recovery when the user explicitly focuses a field after readiness timed out.
$('struct-tree').addEventListener('focusin',()=>{const field=activeVKField();if(field&&vkHost.hidden&&!vkPending)showVK();});
// Search/tools can intentionally move focus. Rebind on a genuine pointer press
// for every pointer type. Never allow a key to target a not-yet-focused field.
let blockedVKPointer=false;
vkHost.addEventListener('pointerdown',e=>{blockedVKPointer=false;if(e.button!==0)return;const field=activeVKField();if(!field||vkHost.hidden||vkHost.inert||!connectVK(field)){blockedVKPointer=true;e.preventDefault();e.stopImmediatePropagation();if(field)showVK();}},true);
for(const type of ['pointerup','click'])vkHost.addEventListener(type,e=>{if(blockedVKPointer){e.preventDefault();e.stopImmediatePropagation();if(type==='click')blockedVKPointer=false;}},true);
const renderSearchKeys=renderKeys;
renderKeys=function(){renderSearchKeys();for(const id of ['math-keypad','math-key-pages','math-key-extra'])$(id).classList.toggle('search-keyboard-only',!searchTyping);if(searchTyping)hideVK();};
const leaveSearchBase=leaveSearch;
leaveSearch=function(){const was=searchTyping;leaveSearchBase();if(was)showVK()};
const openModeBase=renderMode;
renderMode=function(){openModeBase();if(rawFormula)hideVK();else if(mf){renderKeys();showVK()}};
const closeBase=closeEdit;
closeEdit=function(){hideVK();closeBase()};
// Allow library keyboard to manage its own events (not the legacy button focus handler).
// Its container is outside the scrollable tool palette.
$('math-search-done').onclick=()=>leaveSearch();
if(mobileMath){const search=$('struct-search');search.onclick=e=>{e.preventDefault();if(!searchTyping){searchTyping=true;keyboardPage='persian';search.setSelectionRange(search.value.length,search.value.length);rememberVKFocus(mf);mf?.blur();renderKeys()}};}
for(const id of ['math-keypad','math-key-pages','math-key-extra'])$(id).classList.add('search-keyboard-only');
/* UX14 — unified Tiptap document, retaining the established Telegram transport. */
let docEditor=null,docEditRange=null,docTargetPos=null;
function syncParts(){if(!docEditor)return;parts.splice(0,parts.length,...docEditor.parts);lastText=null;selectedFormula=null;syncDocUndo()}
function docSelection(){if(!docEditor)return;const value=docEditor.style.style||'plain';$('text-style').value=styles.some(([id])=>id===value)?value:'plain'}
function updateDocument(){syncParts();changed();docSelection();labelFormulaChips();}
function makeDocument(){if(docEditor)return;docEditor=window.LTXDocument.mount($('parts'),{parts,renderMath:expr=>mathNode(null,expr),onUpdate:updateDocument,onSelect:docSelection,onMath:pos=>{if(edit||busy)return;const i=docEditor.mathPositions().indexOf(pos),p=parts.filter(p=>p.type==='math')[i];if(p)openFormulaForEditing(p)}});docEditor.editor.view.dom.setAttribute('aria-placeholder',tr('پیامت را اینجا بنویس…','Write your message here…'))}
function labelFormulaChips(){for(const chip of $('parts').querySelectorAll('.formula-chip')){const action=tr('ویرایش فرمول','Edit formula');const visible=(chip.textContent||'').replace(/[\u200b\u200c\u200d\ufeff]/g,'').trim();if(visible)chip.removeAttribute('aria-label');else chip.setAttribute('aria-label',action);chip.setAttribute('title',action);chip.setAttribute('aria-description',action);}}
redraw=function(){makeDocument();docEditor.replace(parts);docEditor.editable(!edit&&!busy);syncDocUndo();labelFormulaChips();};
syncDocUndo=function(){$('doc-undo').disabled=!spec||!docEditor||!docEditor.undoDepth||!!edit||busy;$('doc-redo').disabled=!spec||!docEditor||!docEditor.redoDepth||!!edit||busy};
anchor=function(){return {anchor:null,offset:0}};
$('parts').onpointerdown=null;
$('text-style').onpointerdown=null;
applyStyle=function(style,url=''){if(edit||busy||!docEditor)return;docEditor.setStyle(style,url);if(!mobileMath)docEditor.focus();docSelection()};
$('add-text').onclick=()=>{if(!edit&&!busy&&spec&&docEditor){docEditor.insertBreak();docEditor.focus()}};
$('doc-undo').onclick=()=>{if(!edit&&!busy&&spec&&docEditor){docEditor.undo();syncDocUndo()}};
$('doc-redo').onclick=()=>{if(!edit&&!busy&&spec&&docEditor){docEditor.redo();syncDocUndo()}};
$('clear-message').onclick=()=>{if(edit||busy||!spec||!docEditor)return;docEditor.clear();docEditor.focus();syncDocUndo()};
$('toggle-display').hidden=true;$('delete-formula').hidden=true;
const docOldOpen=openStructured;
openStructured=function(target=null,restored=null){if(restored?.quick){openQuick(restored.quick.kind,restored,target);return;}if(!spec||edit||rawMode||busy)return;cancelPreview();$('preview-card').hidden=true;makeDocument();const i=target?parts.filter(p=>p.type==='math').indexOf(target):-1;docTargetPos=i>=0?docEditor.mathPositions()[i]:null;const s=docEditor.selection;docEditRange=restored?.docRange||{from:s.to,to:s.to};docEditor.blur();docOldOpen(target,restored)};

const legacyRestore=restore;
restore=function(){const ok=legacyRestore();if(!ok||!docEditor||!ticket)return ok;try{const s=JSON.parse(sessionStorage.getItem('ltx-current-'+ticket));deliveryUncertain=s?.deliveryUncertain===true;if(s?.docJSON&&docEditor.restoreJSON(s.docJSON)){if(edit&&s.edit){docTargetPos=s.edit.docTargetPos??docTargetPos;docEditRange=s.edit.docRange??docEditRange}else if(s.docSelection)docEditor.editor.commands.setTextSelection(s.docSelection);syncParts()}}catch{}return ok};
function commitFormulaLocal(expr,display){
 if(!edit||busy||!docEditor)throw Error(tr('ویرایشگر آماده نیست.','Editor is not ready.'));
 if(typeof expr!=='string'||!expr.trim()||expr.length>4096||expr.includes('$')||!safeML(expr)||/\\(?:placeholder|prompt)\b/.test(expr)||R.sourceIssue(expr))throw Error(tr('فرمول ناقص یا نامعتبر است.','Formula is incomplete or invalid.'));
 const p={type:'math',kind:'raw',fields:{expr},display:!!display};
 let range=docEditRange;
 if(docTargetPos!==null){const n=docEditor.editor.state.doc.nodeAt(docTargetPos);if(!n||!['mathInline','mathBlock'].includes(n.type.name))throw Error(tr('فرمول قبلی پیدا نشد.','Original formula was not found.'));range={from:docTargetPos,to:docTargetPos+n.nodeSize};}
 const size=docEditor.editor.state.doc.content.size;
 if(!range||!Number.isInteger(range.from)||!Number.isInteger(range.to)||range.from<0||range.to<range.from||range.to>size)throw Error(tr('محل درج نامعتبر است.','Invalid insertion point.'));
 const mathCount=parts.filter(p=>p.type==='math').length;
 if(docTargetPos===null&&mathCount>=64)throw Error(tr('سقف تعداد فرمول‌ها پر شده است.','Formula limit reached.'));
 // ProseMirror remains the single document owner; one local insert/replace operation.
 // Server compiler is still mandatory for /api/preview, /api/draft and /api/prepared.
 if(!docEditor.insertMath(p,range))throw Error(tr('درج فرمول ممکن نشد.','Could not insert formula.'));
 syncParts();closeEdit();changed();status('');
 // Focus synchronously from the user's gesture; no forced keyboard after async network requests.
 // Direct DOM focus remains inside the original tap (iOS may reject deferred focus).
 try{docEditor.editor.view?.dom?.focus({preventScroll:true});}catch{}
 docEditor.focus();
}
function saveFormula(){
 if(!edit||busy)return;
 if(edit.quick){commitQuick();return;}
 try{const expr=(rawFormula?window.LTXCode.field('formula-raw').value:mlSource()).trim();commitFormulaLocal(expr,$('struct-display').checked);}
 catch(e){structStatus(e.message,true);}
}

$('struct-delete-formula').onclick=()=>{if(busy||!edit?.target||docTargetPos===null)return;if(docEditor.removeMath(docTargetPos)){syncParts();closeEdit();changed()}};
// Only a desktop link form needs floating placement; mobile uses normal document flow.
let stopLinkFloat=null;const linkPanel=$('link-panel');
new MutationObserver(()=>{stopLinkFloat?.();stopLinkFloat=null;if(!linkPanel.hidden&&!mobileMath){stopLinkFloat=window.LTXDocument.floating($('text-style'),linkPanel)}else{for(const k of ['position','left','top','zIndex'])linkPanel.style[k]=''}}).observe(linkPanel,{attributes:true,attributeFilter:['hidden']});
const oldViewport=viewport;
viewport=function(){oldViewport();const a=tg?.safeAreaInset,b=tg?.contentSafeAreaInset;for(const side of ['top','bottom','left','right']){const v=Math.max(0,Number(a?.[side])||0,Number(b?.[side])||0);document.documentElement.style.setProperty('--tg-safe-'+side,Math.min(v,200)+'px')}};
for(const event of ['viewportChanged','safeAreaChanged','contentSafeAreaChanged'])try{tg?.onEvent?.(event,viewport)}catch{}
window.LTXDocument.icons();

/* UX15 hooks */
const R=window.LTXRefine;
let locale=document.documentElement.dataset.startupLocale==='en'?'en':'fa',selectedCandidate='',recentTools=[],lastValidated='',renderCache=new Map(),saveTimer=null,rawPreviewTimer=null;
const tr=(fa,en)=>locale==='en'?en:fa;
const staticText={
 '#workspace header .heading p':'Text and formulas in one message','#help h2':'Write mathematics easily','#help p:nth-of-type(1)':'Write your text, then select Insert formula. Fill the slots and use tools to build nested expressions. Tap a formula to edit it.','#help p:nth-of-type(2)':'For short formulas you can also type @botname =x^2 directly in Telegram.','#guide-step':'1. Insert formula → Fraction → numerator and denominator → Continue writing','#try-example':'Try a fraction','#close-help':'Close guide','#editor h2':'Message','#add-math':'ƒ(x) Insert formula','#convert-selection':'Convert selection','#toggle-display':'Separate line','#delete-formula':'Remove formula','#apply-link':'Apply link','#onboarding':'Choose Insert formula to write fractions, powers and roots.','#struct-panel h2':'Formula','#struct-delete-formula':'Remove formula','#visual-mode':'Visual editing','#raw-note':'Source is preserved without silent conversion.','#math-search-done':'Back to formula','#struct-unwrap':'Unwrap','#struct-remove':'Remove element','#palette-toggle':'More tools','#struct-select':'Select group','#advanced summary':'LaTeX (optional)','#advanced p':'Write the whole message in LaTeX as a separate draft.','#raw-mode':'Edit source draft','#raw-panel h2':'Text and LaTeX','#simple-mode':'Back to visual draft','#raw-panel .hint':'Use $x^2$ inline or $$x^2$$ on a separate line.','#export-visual':'Copy visual draft to source','#import-source':'Apply source to visual draft','#preview-card h2':'Message preview','#close-preview':'Close','#preview':'Preview','#fallback p':'If the chat picker does not open, paste this command in the desired chat and choose the bot result.','#copy':'Copy command','#native-share':'Native Telegram share','#telegram-fullscreen':'Fullscreen','#telegram-home':'Home screen shortcut','#pref-title':'Display settings','#size-label':'Math size','#density-label':'Keyboard size','#haptic-label':'Haptic feedback','#zoom-label':'Preview zoom'};
const staticAttrs={'help-toggle':'Help','doc-undo':'Undo message change','doc-redo':'Redo message change','clear-message':'Clear message (undo available)','add-text':'New line','text-style':'Text formatting','link-url':'Link address','struct-cancel':'Cancel formula edit','struct-tree':'Editable formula','math-up':'Up','math-down':'Down','struct-prev':'Left','struct-next':'Right','math-exit':'Exit structure','formula-raw':'Formula LaTeX source','struct-search':'Search tools','struct-undo':'Undo formula change','struct-redo':'Redo formula change','raw':'Message source','command':'Send command','preview':'Message preview','ml-keyboard-host':'MathLive keyboard'};
const originals=new Map(),attrsOriginal=new Map();
for(const [sel,en] of Object.entries(staticText)){const n=document.querySelector(sel);if(n)originals.set(n,[window.LTXStartup?.faText.get(n)??n.textContent,en]);}
for(const [id,en] of Object.entries(staticAttrs)){const n=$(id);if(n)attrsOriginal.set(n,[...(window.LTXStartup?.faAttrs.get(n)??[n.getAttribute('aria-label'),n.getAttribute('title')]),en]);}
const styleEn=['Plain','Bold','Italic','Underline','Strikethrough','Highlight','Spoiler','Code','Subscript','Superscript','Link'];
const messages={
 'ابتدا فرمول را بنویس.':'Enter a formula first.','همهٔ خانه‌های فرمول را تکمیل کن.':'Complete every required formula slot.','ارتباط برقرار نشد. نوشته‌ات حفظ شده؛ دوباره امتحان کن.':'Connection failed. Your draft is preserved; try again.','دوباره تلاش کن.':'Try again.','صفحه را دوباره باز کن.':'Reopen the composer.','پیام آماده است. چت دلخواه و نتیجهٔ بات را انتخاب کن.':'Message ready. Choose a chat and the bot result.','فرمان را کپی کن و در چت دلخواه وارد کن.':'Copy the command and paste it into the desired chat.','فرمان کپی شد.':'Command copied.','فرمان را کپی کن.':'Copy the command.','پیام تغییر کرد. دوباره دکمهٔ ارسال را بزن.':'The message changed. Press Send again.','این سورس در حالت LaTeX حفظ شده است.':'This source is preserved in LaTeX mode.','سورس در حالت LaTeX حفظ شد؛ تبدیل تصویری معتبر نیست.':'Source preserved; visual conversion is not valid.','فرمول در حین بررسی تغییر کرد؛ دوباره ثبت کن.':'Formula changed during validation. Try saving again.','آدرس کامل لینک را با https:// یا http:// وارد کن.':'Enter a full http:// or https:// URL.','این ابزار در حالت تصویری در دسترس نیست.':'This tool is unavailable in visual editing.'};
Object.assign(messages,{'فرمول قبلی پیدا نشد.':'Original formula not found.','محل درج نامعتبر است.':'Invalid insertion location.','درج فرمول ممکن نشد.':'Formula insertion failed.','ابتدا متن را انتخاب کن.':'Select text first.'});
const baseStatus=status,baseStructStatus=structStatus;
status=s=>baseStatus(locale==='en'?(messages[s]||s):s);
structStatus=(s,error=false)=>baseStructStatus(locale==='en'?(messages[s]||s):s,error);
function applyLocale(){document.documentElement.lang=locale;document.documentElement.dir=locale==='en'?'ltr':'rtl';$('language-toggle').textContent=locale==='en'?'FA':'EN';$('language-toggle').setAttribute('aria-label',locale==='en'?'FA — فارسی':'EN — English');for(const [n,labels] of originals)n.textContent=labels[locale==='en'?1:0];for(const [n,[fa,title,en]] of attrsOriginal){if(fa||locale==='en')n.setAttribute('aria-label',locale==='en'?en:fa);if(title)n.title=locale==='en'?en:title;}
 $('struct-search').placeholder=tr('جست‌وجو: کسر، alpha، انتگرال…','Search: fraction, alpha, integral…');$('raw').placeholder=tr('متن و $x^2$','Text and $x^2$');
 for(const [i,o] of [...$('text-style').options].entries())o.textContent=locale==='en'?styleEn[i]:styles[i][1];
 const check=$('struct-display').parentElement;for(const n of check.childNodes)if(n.nodeType===3)n.textContent=tr(' در خط جداگانه',' On a separate line');
 for(const o of $('struct-categories').options)o.textContent=locale==='en'?(R.GROUP_EN[o.value]||o.value):o.value;$('struct-categories').setAttribute('aria-label',tr('گروه ابزارهای ریاضی','Math tool category'));
 for(const b of $('struct-fixed').children){const t=P.all.find(t=>t.id===b.dataset.kind);if(t){b.title=tr(t.name,t.en);const label=b.querySelector('.tile-label');if(label){label.textContent=b.title;b.removeAttribute('aria-label');b.querySelector('.glyph')?.setAttribute('aria-hidden','true');}else{const glyph=b.querySelector('.glyph')?.textContent||'';b.setAttribute('aria-label',glyph?glyph+' — '+b.title:b.title);}}}
 const doc=docEditor?.editor.view.dom;if(doc)doc.setAttribute('aria-label',tr('متن و فرمول پیام','Message text and formulas'));
 if(mf)mf.setAttribute('aria-label',tr('ویرایش ریاضی','Math editor'));renderPalette();updateReadiness();updateDeliveryLabel();}
function updateDeliveryLabel(){if(!busy)$('send').textContent=edit?tr('درج در پیام','Insert in message'):tr('انتخاب چت و ارسال ↗','Choose chat & send ↗')}
function applyPreferences(){document.documentElement.dataset.mathSize=$('math-size').value;document.documentElement.dataset.keyDensity=$('key-density').value;document.documentElement.dataset.previewSize=$('preview-size').value;if(mlReady) MathfieldElement.keypressVibration=$('haptic').checked;}
$('language-toggle').onclick=()=>{locale=locale==='fa'?'en':'fa';try{localStorage.setItem('ltx-language-v1',locale);}catch{}applyLocale()};
for(const id of ['math-size','key-density','preview-size','haptic'])$(id).addEventListener('change',applyPreferences);
const baseTool=toolButton;
toolButton=function(t,compact=false,replacePrefix=false){const b=baseTool(t,compact,replacePrefix);b.title=tr(t.name,t.en||t.glyph);const label=b.querySelector('.tile-label');if(label){label.textContent=b.title;b.removeAttribute('aria-label');b.querySelector('.glyph')?.setAttribute('aria-hidden','true');}else{const glyph=b.querySelector('.glyph')?.textContent||'';b.setAttribute('aria-label',glyph?glyph+' — '+b.title:b.title);}const example=t.example||(t.kind==='structure'?R.exampleSource(mlTemplates[t.id]||t.template||({power:'x^2',subscript:'x_1'}[t.id])):'');if(example&&!compact&&mlReady){const rendered=mathNode(null,example);if(!rendered.classList?.contains('source-fallback')){const sample=el('span',null,'tool-example');sample.append(rendered);sample.setAttribute('aria-hidden','true');b.append(sample);}}return b};
let paletteKey=null;
renderPalette=function(){
 const out=$('struct-tools'),q=$('struct-search').value; $('struct-categories').value=group;
 if($('palette-panel').hidden){paletteKey=null;return;}
 const key=JSON.stringify([locale,group,q]);if(key===paletteKey)return;paletteKey=key;out.replaceChildren();
 const items=P.search(q,group).filter(t=>q.trim()||!fixed.includes(t.id));let offset=0;
 if(!items.length){out.append(el('p',tr('نتیجه‌ای پیدا نشد.','No matching tools.')));return;}
 const more=btn('',()=>appendPage(true),'palette-more');
 function appendPage(focusNew=false){if(paletteKey!==key)return;more.remove();const f=document.createDocumentFragment();let first=null;for(const t of items.slice(offset,offset+36)){const b=toolButton(t);first??=b;f.append(b);}offset=Math.min(items.length,offset+36);out.append(f);if(offset<items.length){more.textContent=tr('نمایش بیشتر','Show more')+' ('+offset+'/'+items.length+')';out.append(more);}if(focusNew&&!mobileMath)first?.focus({preventScroll:true});}
 appendPage();
};
const baseInsert=insertTool;
insertTool=function(t,...args){if(!edit||rawFormula||busy)return;baseInsert(t,...args);recentTools=[t.id,...recentTools.filter(x=>x!==t.id)].slice(0,6);paintRecent()};
let contextKey='',contextFrame=0;
function hasMathSelection(){return !!mf?.selection?.ranges?.some(r=>r[0]!==r[1]);}
function paintRecent(){const out=$('struct-context');if(!edit||rawFormula){out.hidden=true;contextKey='';return;}const ids=R.contextTools(mf?.value,recentTools,hasMathSelection());const key=locale+'|'+ids.join(',');out.hidden=false;if(key===contextKey)return;contextKey=key;out.replaceChildren();for(const id of ids){const t=P.all.find(t=>t.id===id);if(t)out.append(toolButton(t,true));}}
function queueContext(){if(contextFrame)return;contextFrame=requestAnimationFrame(()=>{contextFrame=0;paintRecent()});}
const syncMathContext=mlSync;mlSync=function(){syncMathContext();queueContext();};
const openMathContext=mlOpen;mlOpen=function(src){const ok=openMathContext(src);if(ok)mf.addEventListener('selection-change',queueContext);return ok;};
const baseMode=renderMode;renderMode=function(){baseMode();paintRecent();if(rawFormula)queueRawPreview();};
// Do not use selected prose as an implicit formula; the explicit Convert action is reversible.
const baseDocSelection=docSelection;
docSelection=function(){baseDocSelection();selectedCandidate=docEditor?.selectedText()||'';if(spec&&!restoring)saveSession();$('convert-selection').hidden=!R.selectedSource(selectedCandidate)||!!edit||busy||rawMode;};
$('convert-selection').onpointerdown=e=>e.preventDefault();
$('convert-selection').onclick=()=>{if(!docEditor||busy||edit)return;const src=R.selectedSource(docEditor.selectedText());if(!src)return;const range=docEditor.selection;openStructured();if(!edit)return;docEditRange=range;if(mlReady&&validML(src)&&mlOpen(src)){rawFormula=false;renderMode();}else{rawFormula=true;window.LTXCode.field('formula-raw').value=src;renderMode();window.LTXCode.field('formula-raw').focus();}saveSession();};
$('try-example').onclick=()=>{if(!spec||edit||busy||rawMode)return;$('help').hidden=true;openStructured();if(edit&&!rawFormula){insertTool(P.all.find(t=>t.id==='fraction'));structStatus(tr('صورت و مخرج را پر کن، سپس ادامهٔ نوشتن را بزن.','Fill the numerator and denominator, then Continue writing.'));}};
const baseEditState=editState;editState=function(on){baseEditState(on);$('preferences').hidden=on;$('convert-selection').hidden=on||!R.selectedSource(selectedCandidate);updateDeliveryLabel();updateReadiness();};
// Memory-only bounded rendering cache. Return independent nodes, not shared DOM.
const baseMathNode=mathNode;
mathNode=function(item,expr){if(item?.kind==='mathml')return oldNode(item,expr);const key=expr||item?.source;if(!key||!mlReady||key.length>4096)return baseMathNode(item,expr);if(renderCache.has(key)){const n=renderCache.get(key);renderCache.delete(key);renderCache.set(key,n);return n.cloneNode(true);}const n=baseMathNode(item,expr);if(n.classList?.contains('ml-preview')){renderCache.set(key,n.cloneNode(true));if(renderCache.size>96)renderCache.delete(renderCache.keys().next().value);}return n;};
function queueRawPreview(){clearTimeout(rawPreviewTimer);rawPreviewTimer=setTimeout(()=>{const target=$('formula-live-preview'),diag=$('source-diagnostic');target.replaceChildren();diag.hidden=true;if(!edit||!rawFormula)return;const original=window.LTXCode.field('formula-raw').value,source=original.trim();if(!source)return;const issue=R.sourceIssue(original);if(issue){const desc={ 'brace-open':['آکولاد باز بدون جفت','Unclosed group'], 'brace-close':['آکولاد بسته بدون جفت','Unmatched closing brace'], 'environment-open':['محیط بسته نشده','Unclosed environment'], 'environment-close':['پایان محیط نامتناسب','Mismatched environment end']}[issue.code];diag.textContent=tr(desc[0]+'؛ خط '+issue.line+'، ستون '+issue.column+' (برو به محل)',desc[1]+'; line '+issue.line+', column '+issue.column+' (go to location)');diag.hidden=false;diag.onclick=()=>window.LTXCode.field('formula-raw').goTo(issue.index);}if(validML(source)){target.append(mathNode(null,source));}else{target.textContent=tr('پیش‌نمایش معتبر نیست؛ دستور یا پرانتز را بررسی کن.','Preview unavailable; check the command or delimiters.');}},180);}
$('formula-raw').addEventListener('input',queueRawPreview);
function updateReadiness(){const node=$('readiness');if(!spec){node.textContent=$('retry-open').hidden?tr('در حال اتصال…','Connecting…'):tr('اتصال به سرویس برقرار نشد.','Could not connect to the service.');return;}if(edit){node.textContent='';return;}const state=R.draftReadiness(snapshot());node.textContent=state==='empty'?tr('ابتدا پیام یا فرمولی بنویس.','Start with a message or formula.'):state==='limit'?tr('پیام از سقف بخش‌ها یا فرمول‌ها عبور کرده است.','Message exceeds the parts or formulas limit.'):state==='incomplete'?tr('فرمول ناقص است.','A formula is incomplete.'):lastValidated===JSON.stringify(snapshot())?tr('پیام در سرور بررسی شده است.','Message validated by server.'):tr('آمادهٔ بررسی پیش از ارسال','Ready for validation before sending');if(!busy)$('send').disabled=state==='empty'||state==='limit'||state==='incomplete';}
const basePreview=preview;preview=async function(report=true){await basePreview(report);updateReadiness();};
const baseReq=req;req=async function(path,extra={},externalSignal=null){const result=await baseReq(path,extra,externalSignal);if(!edit&&path==='/api/draft'&&extra.message&&R.sameDraft(extra.message,snapshot())){lastValidated=JSON.stringify(extra.message);updateReadiness();}return result;};
const baseChanged=changed;changed=function(){baseChanged();updateReadiness();};
const immediateSave=saveSession;saveSession=function(){if(restoring||!ticket||!spec)return;clearTimeout(saveTimer);saveTimer=setTimeout(immediateSave,150);};
function flushDraft(){clearTimeout(saveTimer);immediateSave();}
window.addEventListener('pagehide',flushDraft);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden')flushDraft()});
const baseCloseEdit=closeEdit;closeEdit=function(){baseCloseEdit();$('formula-live-preview').replaceChildren();clearTimeout(rawPreviewTimer);flushDraft();updateReadiness()};


// Explicit lossless-transfer gate: server compares both payloads; a rejected
// conversion leaves BOTH drafts unchanged. Import is a document undo step.
async function transferDraft(direction){if(!spec||edit||busy||!rawMode)return;const raw=window.LTXCode.field('raw'),oldRaw=raw.value,oldParts=S.clone(parts);let source=oldRaw;busy=true;const buttons=['export-visual','import-source','send','simple-mode','preview'].map($);for(const b of buttons)b.disabled=true;$('raw').disabled=true;try{
 if(direction==='export'){source=R.visualToSource(oldParts);if(source===null)throw Error(tr('این نوشته بدون تغییر به سورس قابل انتقال نیست.','This draft cannot be transferred to source without changes.'));}
 const a=await req('/api/preview',{message:{source}});let candidate=oldParts;if(direction==='import'){candidate=R.payloadToVisual(a.payload);if(candidate)candidate=window.LTXDocument.fromDocument(window.LTXDocument.toDocument(candidate));if(!candidate)throw Error(tr('این ساختار در ویرایشگر تصویری پشتیبانی نمی‌شود.','This structure is not supported by the visual editor.'));}
 const b=await req('/api/preview',{message:{parts:candidate}});if(!R.samePayload(a.payload,b.payload))throw Error(tr('خروجی دو حالت یکسان نیست؛ هر دو پیش‌نویس حفظ شدند.','Payloads differ; both drafts were preserved.'));
 if(raw.value!==oldRaw||!R.sameDraft(parts,oldParts))throw Error(tr('پیش‌نویس تغییر کرد؛ دوباره امتحان کن.','The draft changed; try again.'));
 if(direction==='export'){if(oldRaw.trim()&&oldRaw!==source&&!confirm(tr('سورس فعلی با نسخهٔ تصویری جایگزین شود؟','Replace the existing source draft with the visual draft?')))return;raw.replaceUndoable(source);changed();}else{if(R.draftReadiness({parts:oldParts})!=='empty'&&!R.sameDraft(oldParts,candidate)&&!confirm(tr('پیش‌نویس تصویری با سورس جایگزین شود؟','Replace the existing visual draft with the source?')))return;makeDocument();if(!docEditor.replaceDraft(candidate))throw Error(tr('انتقال ممکن نشد.','Transfer failed.'));syncParts();busy=false;setRawMode(false);}
 status(tr('انتقال با تطابق دقیق خروجی انجام شد.','Transfer completed with exact payload equivalence.'));
 }catch(e){status(e.message);}finally{busy=false;for(const b of buttons)b.disabled=false;$('raw').disabled=false;flushDraft();updateReadiness();}}
$('export-visual').onclick=()=>transferDraft('export');$('import-source').onclick=()=>transferDraft('import');

// Preserve MathLive's own history and caret on unchanged source round trips.
let visualScroll=0;
const toRawBefore=switchToRaw,toVisualBefore=switchToVisual;
switchToRaw=function(){if(!edit||busy||rawFormula)return;visualScroll=$('struct-controls').scrollTop;toRawBefore();};
switchToVisual=function(){if(!edit||busy||!rawFormula)return;const src=window.LTXCode.field('formula-raw').value;if(mf&&src===mlSource()){dismissSystemKeyboard();rawFormula=false;renderMode();$('struct-controls').scrollTop=visualScroll;saveSession();return;}toVisualBefore();if(!rawFormula)$('struct-controls').scrollTop=visualScroll;};
$('struct-latex').onclick=switchToRaw;$('visual-mode').onclick=switchToVisual;
for(const id of ['grid-rows','grid-cols']){for(let n=1;n<=6;n++){const o=el('option',String(n));o.value=String(n);$(id).append(o);}$(id).value='2';}
function gridColumns(){const fixedColumns=['cases','aligned'].includes($('grid-kind').value);$('grid-cols').disabled=fixedColumns;if(fixedColumns)$('grid-cols').value='2';}
$('grid-kind').onchange=gridColumns;
$('grid-insert').onpointerdown=e=>e.preventDefault();
$('grid-insert').onclick=()=>{if(!edit||rawFormula||busy||!mf)return;if(hasMathSelection()){structStatus(tr('ابتدا انتخاب فرمول را بردار تا محتوای آن حذف نشود.','Clear the formula selection first to preserve its content.'),true);return;}leaveSearch();mlInsert(R.gridSource($('grid-kind').value,Number($('grid-rows').value),Number($('grid-cols').value)),'math');$('grid-builder').open=false;structStatus(tr('خانه‌ها را کامل کن و با کلیدهای جهت‌دار جابه‌جا شو.','Complete the cells and navigate using the arrow keys.'));};
const localeBefore=applyLocale;
applyLocale=function(){localeBefore();for(const [id,fa,en] of [['grid-title','ماتریس یا دستگاه با اندازهٔ دلخواه','Custom matrix or system'],['grid-kind-label','نوع','Type'],['grid-rows-label','سطر','Rows'],['grid-cols-label','ستون','Columns'],['grid-insert','درج','Insert']])$(id).textContent=tr(fa,en);$('grid-kind').options[2].textContent=tr('چندضابطه‌ای','Piecewise');$('grid-kind').options[3].textContent=tr('هم‌تراز','Aligned');$('key-density').options[0].textContent=tr('معمولی','Normal');$('key-density').options[1].textContent=tr('فشرده','Compact');for(const [id,fa,en] of [['editor','نوشتن پیام','Message editor'],['parts','متن و فرمول پیام','Message text and formulas'],['struct-panel','ویرایش فرمول','Formula editing'],['math-navigation','حرکت در فرمول','Formula navigation'],['struct-fixed','ابزارهای اصلی','Main tools'],['math-key-pages','نوع صفحه کلید','Keyboard layout'],['math-keypad','صفحه کلید ریاضی','Math keyboard'],['struct-context','پیشنهادهای ریاضی','Suggested tools'],['struct-tools','ابزارهای بیشتر','More tools'],['math-shift','حروف بزرگ و کوچک','Change case'],['math-native-keyboard','صفحه کلید دستگاه','Device keyboard'],['math-search-done','بازگشت به فرمول','Back to formula'],['math-size','اندازهٔ ریاضی','Math size'],['key-density','اندازهٔ کلیدها','Keyboard density'],['preview-size','بزرگ‌نمایی پیش‌نمایش','Preview zoom']])$(id).setAttribute('aria-label',tr(fa,en));labelFormulaChips();paintRecent();if(rawFormula)queueRawPreview();};
const oldInit=init;init=async function(){await oldInit();loadDisplayPreferences();if(spec?.language==='en'||spec?.language==='fa')locale=spec.language;try{const saved=localStorage.getItem('ltx-language-v1');if(saved==='en'||saved==='fa')locale=saved;}catch{}applyPreferences();applyLocale();updateReadiness();};

// Telegram native sharing is an explicit alternate route, not automatic delivery.
const nativeShare=$('native-share');
function supportsTelegram(method,version){return typeof tg?.[method]==='function'&&(!tg.isVersionAtLeast||tg.isVersionAtLeast(version));}
function refreshTelegramControls(){nativeShare.hidden=!(tg?.initData&&supportsTelegram('shareMessage','8.0'));$('telegram-fullscreen').hidden=!supportsTelegram('requestFullscreen','8.0');$('telegram-home').hidden=!supportsTelegram('addToHomeScreen','8.0');}
let stopShareWait=null;
function nativeShareResult(id){return new Promise(resolve=>{let done=false;const finish=v=>{if(done)return;done=true;clearTimeout(timer);stopShareWait=null;$('stop-share-wait').hidden=true;resolve(v);};const timer=setTimeout(()=>finish(null),120000);stopShareWait=()=>finish(null);$('stop-share-wait').hidden=false;try{tg.shareMessage(id,v=>finish(typeof v==='boolean'?v:null));}catch{finish(null);}});}
$('stop-share-wait').onclick=()=>stopShareWait?.();
$('telegram-fullscreen').onclick=()=>{try{tg.requestFullscreen();}catch{status(tr('تمام‌صفحه در دسترس نیست.','Fullscreen unavailable.'));}};
$('telegram-home').onclick=()=>{try{tg.addToHomeScreen();}catch{status(tr('میانبر در دسترس نیست.','Shortcut unavailable.'));}};
let closeProtected=null,closePromptPending=false;
function hasProtectedDraft(){return !!window.LTXStartup?.hasPending||!!spec&&(!!edit||R.draftReadiness({parts})!=='empty'||!!window.LTXCode.field('raw').value.trim());}
function syncCloseProtection(force=false){const active=hasProtectedDraft(),reported=tg?.isClosingConfirmationEnabled;if(!force&&active===closeProtected&&(typeof reported!=='boolean'||reported===active))return;try{const method=active?'enableClosingConfirmation':'disableClosingConfirmation';if(supportsTelegram(method,'6.2')){tg[method]();closeProtected=active;}}catch{closeProtected=null;}}
function guardedClose(){if(busy||closePromptPending)return;flushDraft();if(!hasProtectedDraft()){tg?.close?.();return;}const message=tr('پیش‌نویس ارسال نشده است. ویرایشگر را ببندم؟','Your draft has not been sent. Close the composer?');let settled=false;closePromptPending=true;const finish=ok=>{if(settled)return;settled=true;closePromptPending=false;if(ok===true){flushDraft();tg?.close?.();}else syncCloseProtection(true);};try{if(supportsTelegram('showConfirm','6.2')){tg.showConfirm(message,finish);return;}finish(window.confirm(message));}catch{finish(false);}}
const readinessBeforeTelegram=updateReadiness;updateReadiness=function(){readinessBeforeTelegram();nativeShare.disabled=busy||!spec||$('send').disabled;syncCloseProtection();};
window.addEventListener('focus',()=>syncCloseProtection(true));document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')syncCloseProtection(true);});

const initBeforeTelegram=init;init=async function(){refreshTelegramControls();await initBeforeTelegram();try{tg?.BackButton?.onClick?.(()=>{if(busy)return;if(edit){cancelActiveFormula();}else if(!$('preview-card').hidden)$('close-preview').click();else if(rawMode)$('simple-mode').click();else guardedClose();});tg?.BackButton?.show?.();tg?.onEvent?.('activated',()=>syncCloseProtection(true));}catch{}syncCloseProtection(true); };

// Rich document samples use the same explicit source syntax and compiler as delivery.
const richSampleFA=String.raw`!ltxdoc
::heading 2 تابع درجهٔ دوم
تابع $f(x)=x^2$ را در نظر بگیر.
$$f'(x)=2x$$
$$\int_0^1 x^2\,dx=\frac{1}{3}$$
::table
مقدار $x$ | مقدار $f(x)$
0 | 0
1 | 1
2 | 4
::end
::list ordered
تابع را مشخص کن.
مشتق را محاسبه کن.
::end
::quote
شیب نمودار در $x=1$ برابر ۲ است.
::end
::proof محاسبهٔ مشتق
$$\frac{d}{dx}x^2=2x$$
::end`;
const richSampleEN=String.raw`!ltxdoc
::heading 2 Quadratic function
Consider the function $f(x)=x^2$.
$$f'(x)=2x$$
$$\int_0^1 x^2\,dx=\frac{1}{3}$$
::table
Value of $x$ | Value of $f(x)$
0 | 0
1 | 1
2 | 4
::end
::list ordered
Identify the function.
Calculate its derivative.
::end
::quote
The slope at $x=1$ is 2.
::end
::proof Derivative calculation
$$\frac{d}{dx}x^2=2x$$
::end`;
$('rich-example').onclick=()=>{if(!spec||busy||edit||!rawMode)return;const field=window.LTXCode.field('raw');if(field.value.trim()){status(tr('برای حفظ سورس، نمونه فقط در پیش‌نویس خالی درج می‌شود.','The example can only be inserted into an empty source draft.'));return;}field.replaceUndoable(tr(richSampleFA,richSampleEN));changed();};
const PREF_KEY='ltx-display-v1';
function loadDisplayPreferences(){try{const p=JSON.parse(localStorage.getItem(PREF_KEY)||'{}');for(const id of ['math-size','key-density','preview-size'])if([...$(id).options].some(o=>o.value===p[id]))$(id).value=p[id];$('haptic').checked=p.haptic===true;$('native-main').checked=p.nativeMain===true;}catch{}}
function persistDisplayPreferences(){try{localStorage.setItem(PREF_KEY,JSON.stringify({'math-size':$('math-size').value,'key-density':$('key-density').value,'preview-size':$('preview-size').value,haptic:$('haptic').checked,nativeMain:$('native-main').checked}));}catch{}}
for(const id of ['math-size','key-density','preview-size','haptic','native-main'])$(id).addEventListener('change',persistDisplayPreferences);
const applyLocaleIntegrated=applyLocale;applyLocale=function(){applyLocaleIntegrated();$('rich-example').textContent=tr('درج نمونهٔ سند علمی','Insert scientific document example');$('rich-hint').textContent=tr('در حالت سند علمی ⁦!ltxdoc⁩ می‌توان عنوان، جدول، فهرست، نقل‌قول و اثبات بازشونده نوشت.','The !ltxdoc format supports headings, tables, lists, quotes and collapsible proofs.');$('native-main-label').textContent=tr('دکمهٔ ارسال بومی تلگرام (اختیاری)','Native Telegram send button (optional)');};
// Native chrome follows our existing palette, with guarded fallbacks for old clients.
const themeIntegrated=theme;theme=function(){themeIntegrated();const style=getComputedStyle(document.documentElement);const bg=style.getPropertyValue('--bg').trim(),bar=style.getPropertyValue('--card').trim();for(const [name,color,version] of [['setHeaderColor',bg,'6.1'],['setBackgroundColor',bg,'6.1'],['setBottomBarColor',bar,'7.10']]){try{if(supportsTelegram(name,version)&&/^#[a-f0-9]{6}$/i.test(color))tg[name](color);}catch{}}};
function refreshNativeMain(){const m=tg?.MainButton;if(!m||typeof m.show!=='function'||typeof m.hide!=='function'||typeof m.setText!=='function')return;try{const visible=$('native-main').checked&&!!spec&&!edit&&!$('send').disabled&&!busy&&$('preview-card').hidden;if(visible){m.setText(tr('انتخاب چت و ارسال','Choose chat & send'));m.show();}else m.hide();}catch{}}
const readinessIntegrated=updateReadiness;updateReadiness=function(){readinessIntegrated();refreshNativeMain();};
$('native-main').addEventListener('change',refreshNativeMain);
const nativeReadinessObserver=new MutationObserver(refreshNativeMain);nativeReadinessObserver.observe($('send'),{attributes:true,attributeFilter:['disabled']});nativeReadinessObserver.observe($('preview-card'),{attributes:true,attributeFilter:['hidden']});
const initIntegrated=init;init=async function(){await initIntegrated();try{tg?.MainButton?.onClick?.(()=>{if($('native-main').checked&&!busy&&spec&&!edit&&!$('send').disabled&&$('preview-card').hidden)$('send').click();});}catch{}refreshNativeMain();};
/* LTX simple composer — one local document transaction, no network on insertion. */
const QUICK_MODES={
 fraction:{title:['کسر','Fraction'],labels:[['صورت','Numerator'],['مخرج','Denominator']],examples:['3','5']},
 power:{title:['توان','Power'],labels:[['پایه','Base'],['توان','Exponent']],examples:['x','2']},
 root:{title:['ریشه','Square root'],labels:[['عبارت زیر رادیکال','Radicand']],examples:['x+1']},
 expression:{title:['عبارت ریاضی','Expression'],labels:[['عبارت','Expression']],examples:['2x+3=7']}
};
const QUICK_SYMBOLS={
 '−':'-','×':'\\times ','*':'\\cdot ','÷':'\\div ','≤':'\\le ','≥':'\\ge ','≠':'\\ne ','≈':'\\approx ','≡':'\\equiv ','±':'\\pm ','∓':'\\mp ','∞':'\\infty ',
 'α':'\\alpha ','β':'\\beta ','γ':'\\gamma ','δ':'\\delta ','ε':'\\epsilon ','ϵ':'\\varepsilon ','ζ':'\\zeta ','η':'\\eta ','θ':'\\theta ','ϑ':'\\vartheta ','ι':'\\iota ','κ':'\\kappa ','λ':'\\lambda ','μ':'\\mu ','ν':'\\nu ','ξ':'\\xi ','π':'\\pi ','ϖ':'\\varpi ','ρ':'\\rho ','ϱ':'\\varrho ','σ':'\\sigma ','ς':'\\varsigma ','τ':'\\tau ','υ':'\\upsilon ','φ':'\\phi ','ϕ':'\\varphi ','χ':'\\chi ','ψ':'\\psi ','ω':'\\omega ',
 'Γ':'\\Gamma ','Δ':'\\Delta ','Θ':'\\Theta ','Λ':'\\Lambda ','Ξ':'\\Xi ','Π':'\\Pi ','Σ':'\\Sigma ','Υ':'\\Upsilon ','Φ':'\\Phi ','Ψ':'\\Psi ','Ω':'\\Omega ',
 '∂':'\\partial ','∇':'\\nabla ','∈':'\\in ','∉':'\\notin ','∪':'\\cup ','∩':'\\cap ','→':'\\to ','⇒':'\\Rightarrow ','·':'\\cdot '
};
function quickValue(value){
 const raw=String(value??'').replace(/[۰-۹]/g,c=>String(c.charCodeAt(0)-1776)).replace(/[٠-٩]/g,c=>String(c.charCodeAt(0)-1632)).replace(/٫/g,'.').replace(/،/g,',').replace(/[\u00a0\u202f]/g,' ').trim();
 if(!raw||raw.length>160)return null;
 const chars=[...raw];
 if(!chars.some(c=>/[A-Za-z0-9]/.test(c)||Object.hasOwn(QUICK_SYMBOLS,c)&&/[\p{L}∞∂∇]/u.test(c)))return null;
 if(!chars.every(c=>/^[A-Za-z0-9 .,+\-/()\[\]=<>!:|]$/.test(c)||Object.hasOwn(QUICK_SYMBOLS,c)))return null;
 // A quick field is an expression, not a TeX interpreter. Complex notation remains explicit.
 if(/[+\-−×*÷/=<>≤≥≠≈≡±∓,.:∈∉∪∩→⇒·]$/.test(raw))return null;
 let depth=0;for(const c of chars){if(c==='('||c==='[')depth++;else if(c===')'||c===']'){if(--depth<0)return null;}}if(depth!==0)return null;
 return chars.map(c=>QUICK_SYMBOLS[c]??c).join('');
}
function quickExpression(kind,a,b){
 if(!Object.hasOwn(QUICK_MODES,kind))return null;
 const x=quickValue(a),y=QUICK_MODES[kind].labels.length===2?quickValue(b):null;
 if(!x||(QUICK_MODES[kind].labels.length===2&&!y))return null;
 if(kind==='fraction')return `\\frac{${x}}{${y}}`;
 if(kind==='power')return `{${x}}^{${y}}`;
 if(kind==='root')return `\\sqrt{${x}}`;
 return x;
}
function quickExisting(expr){
 if(typeof expr!=='string')return null;
 const candidates=[['fraction',/^\\frac\{([^{}]+)\}\{([^{}]+)\}$/],['power',/^\{([^{}]+)\}\^\{([^{}]+)\}$/],['root',/^\\sqrt\{([^{}]+)\}$/],['expression',/^([^{}]+)$/]];
 function decode(s){let v=s||'';for(const [k,t] of Object.entries(QUICK_SYMBOLS))v=v.split(t).join(k);return v;}
 for(const [kind,re] of candidates){const m=expr.match(re);if(!m)continue;const a=decode(m[1]),b=decode(m[2]);if(quickExpression(kind,a,b)===expr)return {kind,a,b};}
 return null;
}
function openFormulaForEditing(p){const q=p.kind==='raw'?quickExisting(p.fields?.expr):null;if(q)openQuick(q.kind,{quick:{...q,display:!!p.display}},p);else openStructured(p);}
function quickMode(){return edit?.quick||null;}
function quickTitle(kind){const labels=QUICK_MODES[kind]?.title||QUICK_MODES.expression.title;return tr(...labels)}
function quickRead(){const q=quickMode();if(!q)return null;q.a=$('quick-a').value;q.b=$('quick-b').value;q.display=$('quick-display').checked;return q;}
function quickPaint(){const q=quickRead();if(!q)return;const candidate=quickExpression(q.kind,q.a,q.b);const expr=candidate&&(!mlReady||validML(candidate))?candidate:null;const target=$('quick-result');target.replaceChildren();if(expr)target.append(mathNode(null,expr));else target.textContent=tr('پیش‌نمایش فرمول','Formula preview');$('quick-commit').disabled=!mlReady||!expr||busy; $('quick-a').setAttribute('aria-invalid',String(!!q.a.trim()&&!quickValue(q.a)));$('quick-b').setAttribute('aria-invalid',String(!$('quick-second').hidden&&!!q.b.trim()&&!quickValue(q.b)));$('quick-error').textContent=(!expr&&(!!candidate||(q.a.trim()&&!quickValue(q.a))||(!$('quick-second').hidden&&q.b.trim()&&!quickValue(q.b))))?tr('برای ساختار پیچیده از ویرایشگر پیشرفته استفاده کن.','Use the advanced editor for more complex notation.'):'';$('struct-display').checked=q.display;const retry=$('math-retry');retry.hidden=!mathLoadError||mlReady;retry.textContent=tr('تلاش دوباره برای بارگذاری ریاضی','Retry math engine');if(!mlReady)$('quick-error').textContent=mathLoadError?tr('موتور ریاضی بارگذاری نشد؛ نوشته محفوظ است. دوباره تلاش کن.','Math engine failed to load; draft kept. Retry.'):tr('در حال بارگذاری موتور ریاضی…','Loading math engine…');saveSession();}
function quickLabels(){const q=quickMode();if(!q)return;const m=QUICK_MODES[q.kind];$('quick-title').textContent=quickTitle(q.kind);$('quick-label-a').textContent=tr(...m.labels[0]);$('quick-second').hidden=m.labels.length!==2;$('quick-label-b').textContent=m.labels[1]?tr(...m.labels[1]):'';$('quick-a').placeholder=m.examples[0];$('quick-b').placeholder=m.examples[1]||'';$('quick-a').enterKeyHint=m.labels.length===2?'next':'done';$('quick-cancel').textContent=tr('لغو','Cancel');$('quick-delete').hidden=!edit.target;$('quick-delete').textContent=tr('حذف فرمول','Delete formula');$('quick-display-label').textContent=tr('در خط جداگانه','On a separate line');$('quick-commit').textContent=edit.target?tr('انجام شد','Done'):tr('درج','Insert');$('quick-advanced').textContent=tr('ویرایش پیشرفته','Advanced editor');}
function openQuick(kind,restored=null,target=null){
 if(!spec||edit||busy||rawMode||!Object.hasOwn(QUICK_MODES,kind))return;
 cancelPreview();$('preview-card').hidden=true;makeDocument();const s=docEditor.selection;const i=target?parts.filter(p=>p.type==='math').indexOf(target):-1;docTargetPos=i>=0?docEditor.mathPositions()[i]:null;if(target&&docTargetPos===null)return;docEditRange=restored?.docRange||{from:s.to,to:s.to};
 edit={target,...anchor(),tree:S.seq(),quick:{kind,a:String(restored?.quick?.a||'').slice(0,160),b:String(restored?.quick?.b||'').slice(0,160),display:!!restored?.quick?.display}};
 rawFormula=true;rawBackup='';docEditor.blur();hideVK();syncVisualViewport();editState(true);docEditor.editable(false);
 document.documentElement.classList.add('quick-open');$('struct-panel').hidden=true;$('quick-panel').hidden=false;$('quick-a').value=edit.quick.a;$('quick-b').value=edit.quick.b;$('quick-display').checked=edit.quick.display;quickLabels();quickPaint();
 $('quick-a').focus();
}
function hideQuick(){document.documentElement.classList.remove('quick-open');$('quick-panel').hidden=true;}
function cancelQuick(){if(!quickMode()||busy)return;const q=quickRead();const dirty=edit.target?quickExpression(q.kind,q.a,q.b)!==edit.target.fields.expr||q.display!==!!edit.target.display:!!(q.a.trim()||q.b.trim());if(dirty&&!window.confirm(tr('فرمول ثبت نشده است. آن را کنار بگذارم؟','Discard this uninserted formula?')))return;closeEdit();}
function commitQuick(){if(!quickMode()||busy||!mlReady)return;const q=quickRead(),expr=quickExpression(q.kind,q.a,q.b);if(!expr||(mlReady&&!validML(expr))){$('quick-error').textContent=tr('خانه‌ها را کامل کن یا از ویرایشگر پیشرفته استفاده کن.','Complete the fields or use the advanced editor.');return;}try{commitFormulaLocal(expr,q.display);}catch(e){$('quick-error').textContent=e.message;}}
function advanceQuick(){if(!quickMode()||busy)return;const q=quickRead(),simple=quickExpression(q.kind,q.a,q.b);const a=quickValue(q.a)??q.a,b=quickValue(q.b)??q.b;const source=simple??({fraction:`\\frac{${a}}{${b}}`,power:`{${a}}^{${b}}`,root:`\\sqrt{${a}}`,expression:a}[q.kind]);const range=docEditRange,display=q.display,target=edit.target;restoring=true;try{closeEdit();openStructured(target,{docRange:range,source,rawFormula:!simple&&!!(q.a.trim()||q.b.trim()),display,tree:S.seq()});}finally{restoring=false;flushDraft();}}
for(const id of ['quick-a','quick-b']){$(id).addEventListener('input',()=>quickPaint());$(id).addEventListener('keydown',e=>{if(e.key!=='Enter'||e.isComposing)return;e.preventDefault();if(id==='quick-a'&&!$('quick-second').hidden)$('quick-b').focus();else commitQuick();});}
$('quick-delete').onclick=()=>{if(!edit?.quick||!edit.target||busy||docTargetPos===null)return;if(docEditor.removeMath(docTargetPos)){syncParts();closeEdit();changed();docEditor.focus();}};
$('quick-display').addEventListener('change',()=>quickPaint());$('quick-commit').onclick=commitQuick;$('quick-cancel').onclick=cancelQuick;$('quick-advanced').onclick=advanceQuick;
for(const b of $('quick-tools').querySelectorAll('[data-quick]')){b.addEventListener('pointerdown',e=>e.preventDefault());b.onclick=()=>openQuick(b.dataset.quick);}
// Existing advanced engine is retained behind an explicit action. Keep old ID/handler for compatibility.
$('add-math').onclick=()=>openStructured();
$('try-example').onclick=()=>{$('help').hidden=true;openQuick('fraction');};
function simpleLabels(){for(const b of $('quick-tools').querySelectorAll('[data-quick]')){const title=quickTitle(b.dataset.quick);b.querySelector('.quick-tool-label').textContent=title;b.removeAttribute('aria-label');b.title=title;}$('quick-tools').setAttribute('aria-label',tr('ابزارهای ریاضی','Math tools'));$('add-math').textContent=tr('بیشتر…','More…');$('options-label').textContent=tr('ابزارها و تنظیمات','Tools & settings');$('guide-step').textContent=tr('کسر را انتخاب کن، صورت و مخرج را بنویس و درج در پیام را بزن.','Choose Fraction, enter numerator and denominator, then Insert in message.');quickLabels();}
const simpleLocale=applyLocale;applyLocale=function(){simpleLocale();simpleLabels();};
const simpleEditState=editState;editState=function(on){simpleEditState(on);for(const b of $('quick-tools').querySelectorAll('button'))b.disabled=on||busy||!spec;if(on&&quickMode())$('struct-panel').hidden=true;};
const simpleReady=updateReadiness;updateReadiness=function(){simpleReady();for(const b of $('quick-tools').querySelectorAll('button'))b.disabled=!!edit||busy||!spec;};
const simpleClose=closeEdit;closeEdit=function(){hideQuick();simpleClose();};
const simpleInit=init;init=async function(){await simpleInit();simpleLabels();updateReadiness();};
simpleLabels();

/* Simple Composer R2: one delivery controller, immediate local preview and keyboard-aware editing. */
let diagnosticCode='',preparedInline=null,deliveryUncertain=false;
function clearDiagnostic(){if(diagnosticCode)status('');diagnosticCode='';$('copy-diagnostic').hidden=true;$('copy-diagnostic').textContent=tr('کپی گزارش خطا','Copy diagnostic');}
function deliveryError(stage,e){const suffix=typeof e?.code==='string'&&/^[A-Z_0-9]{1,32}$/.test(e.code)?e.code:'CLIENT';diagnosticCode=stage+'_'+suffix;$('copy-diagnostic').hidden=false;status(tr('['+diagnosticCode+'] ','['+diagnosticCode+'] ')+(e?.message||tr('عملیات کامل نشد. نوشته محفوظ است.','Operation incomplete. Draft kept.')));}
$('copy-diagnostic').onclick=async()=>{if(!diagnosticCode)return;const result='LTX Simple R2 | '+diagnosticCode+' | '+(/^(ios|android|android_x|macos|tdesktop|web|weba|webk)$/i.test(tg?.platform||'')?tg.platform:'other');try{await navigator.clipboard.writeText(result);$('copy-diagnostic').textContent=tr('کپی شد','Copied');}catch{status(result);}};
function nativeReady(){return !!tg?.initData&&supportsTelegram('shareMessage','8.0');}
function focusDismiss(){dismissSystemKeyboard();try{if(supportsTelegram('hideKeyboard','9.1'))tg.hideKeyboard();}catch{}}
function exposeInline(){ $('fallback').hidden=false; $('fallback').scrollIntoView({block:'nearest',behavior:'instant'}); }
function validQuery(q){return typeof q==='string'&&/^~[A-Za-z0-9_-]{24}$/.test(q);}
function failCode(code,fa,en){const e=Error(tr(fa,en));e.code=code;return e;}
function updateDeliveryControls(){
 const can=!!spec&&!edit&&!busy&&R.draftReadiness(snapshot())==='unverified';
 $('send').disabled=busy||!spec||(!edit&&!can);$('preview').disabled=!can;
 $('inline-share').disabled=!can;nativeShare.disabled=!can;
 $('open-inline').disabled=!preparedInline||busy;
 $('open-inline').hidden=!supportsTelegram('switchInlineQuery','6.7');
 if(!busy)$('send').textContent=edit?tr('ادامهٔ نوشتن','Continue writing'):tr('ارسال','Send');
}
const oldR2Ready=updateReadiness;updateReadiness=function(){oldR2Ready();updateDeliveryControls();};
const oldR2Changed=changed;changed=function(){cancelPreview();preparedInline=null;lastValidated='';if(!deliveryUncertain){clearDiagnostic();status('');}oldR2Changed();};
$('preview').onclick=()=>{
 if(busy||edit||!spec)return;focusDismiss();$('preview-card').hidden=false;
 preview(true);$('preview-card').scrollIntoView({block:'start',behavior:'instant'});
};
async function deliver(route='auto'){
 if(busy||!spec)return;
 if(edit){saveFormula();return;}
 const original=snapshot();if(R.draftReadiness(original)!=='unverified'){updateReadiness();return;}
 if(deliveryUncertain&&!window.confirm(tr('نتیجهٔ ارسال قبلی نامشخص است. ابتدا گفتگو را بررسی کن. ارسال دوباره؟','Previous send is unconfirmed. Check the chat first. Continue?')))return;
 deliveryUncertain=false;preparedInline=null;$('fallback').hidden=true;clearDiagnostic();focusDismiss();flushDraft();clearTimeout(timer);cancelPreview();
 const native=route!=='inline'&&nativeReady();let attempted=false;
 busy=true;docEditor?.editable(false);$('raw').disabled=true;updateDeliveryControls();$('send').textContent=tr('در حال آماده‌سازی…','Preparing…');
 status(tr('در حال بررسی پیام…','Validating message…'));
 try{
  if(native){
   const d=await req('/api/prepared',{message:original,initData:tg.initData});
   if(!R.sameDraft(original,snapshot()))throw failCode('DRAFT_CHANGED','نوشته تغییر کرد؛ دوباره امتحان کن.','Draft changed. Try again.');
   if(typeof d.id!=='string'||!d.id||!Number.isFinite(d.expiration_date)||d.expiration_date*1000<=Date.now())throw failCode('INVALID','پیام آماده معتبر نیست.','Invalid prepared message.');
   lastValidated=JSON.stringify(original);status(tr('در انتظار انتخاب مقصد در تلگرام…','Waiting for Telegram chat selection…'));
   attempted=true;const sent=await nativeShareResult(d.id);
   if(sent===true){status(tr('تلگرام ارسال را تأیید کرد. نوشته محفوظ است.','Telegram confirmed sending. Draft kept.'));}
   else if(sent===false){status(tr('ارسال انجام نشد یا لغو شد. نوشته محفوظ است.','Sending cancelled or not completed. Draft kept.'));}
   else{deliveryUncertain=true;deliveryError('SHARE',failCode('UNCONFIRMED','نتیجه نامشخص است؛ پیش از تلاش دوباره چت را بررسی کن.','Outcome unknown; check the chat before retrying.'));}
  }else{
   const d=await req('/api/draft',{message:original});
   if(!R.sameDraft(original,snapshot()))throw failCode('DRAFT_CHANGED','نوشته تغییر کرد؛ دوباره امتحان کن.','Draft changed. Try again.');
   if(!validQuery(d.query)||typeof spec.username!=='string'||!/^\w{5,32}$/.test(spec.username))throw failCode('QUERY_INVALID','فرمان ارسال نامعتبر است.','Invalid send command.');
   preparedInline={query:d.query,message:original};$('command').value='@'+spec.username+' '+d.query;exposeInline();
   status(tr('پیام آماده است؛ «بازکردن انتخاب چت» را بزن یا فرمان را کپی کن.','Message ready. Open chat selection or copy the command.'));
  }
 }catch(e){if(attempted)deliveryUncertain=true;deliveryError(native?'PREPARED':'DRAFT',e);if(native&&!attempted){$('options').open=true;status($('status').textContent+' '+tr('در ابزارها، ارسال Inline هم موجود است.','Inline sending is available in Tools.'));}}
 finally{busy=false;docEditor?.editable(true);$('raw').disabled=false;flushDraft();updateReadiness();}
}
$('send').onclick=()=>deliver();nativeShare.onclick=()=>deliver('native');$('inline-share').onclick=()=>deliver('inline');
$('open-inline').onclick=()=>{if(busy||!preparedInline||!R.sameDraft(preparedInline.message,snapshot()))return;try{if(!supportsTelegram('switchInlineQuery','6.7'))throw failCode('UNSUPPORTED','فرمان را کپی کن.','Copy the command.');flushDraft();tg.switchInlineQuery(preparedInline.query,['users','bots','groups','channels']);status(tr('اگر انتخاب چت باز نشد، فرمان را کپی کن.','If chat selection does not open, copy the command.'));}catch(e){deliveryError('INLINE',e);}};
// A single gesture on an atom opens its one editor, even when the WebView first selects the atom.
let mathTap=null;
$('parts').addEventListener('touchstart',e=>{const chip=e.target.closest?.('.formula-chip');mathTap=(!edit&&!busy&&chip&&e.touches.length===1)?{chip,x:e.touches[0].clientX,y:e.touches[0].clientY}:null;},{passive:true});
$('parts').addEventListener('touchcancel',()=>{mathTap=null;},{passive:true});
$('parts').addEventListener('touchend',e=>{const t=mathTap;mathTap=null;if(!t||edit||busy||rawMode||!docEditor||e.changedTouches.length!==1)return;const p=e.changedTouches[0];if(Math.hypot(t.x-p.clientX,t.y-p.clientY)>12||!t.chip.isConnected||!t.chip.contains(e.target))return;const chips=[...$('parts').querySelectorAll('.tiptap .formula-chip')],formulas=parts.filter(p=>p.type==='math');if(chips.length!==formulas.length)return;const i=chips.indexOf(t.chip);if(i<0||!formulas[i])return;e.preventDefault();e.stopPropagation();openFormulaForEditing(formulas[i]);},{passive:false,capture:true});
// Only move the active caret when it is outside the visible viewport. No continuous forced scroll.
function caretDelta(rect,top,bottom,margin=12){if(!rect||!Number.isFinite(rect.top)||!Number.isFinite(rect.bottom)||bottom-top<2*margin+8)return 0;if(rect.top<top+margin)return rect.top-top-margin;if(rect.bottom>bottom-margin)return rect.bottom-bottom+margin;return 0;}
let focusFrame=0,focusTimers=[];
function revealCaret(){
 const active=document.activeElement;if(!mobileMath||!active||!active.matches('input:not([readonly]),textarea,[contenteditable=true],[contenteditable=plaintext-only]')||visualMobile())return;
 const vv=window.visualViewport;if(vv&&Math.abs(vv.scale-1)>.05)return;
 let rect=active.getBoundingClientRect();if(active.isContentEditable){const s=window.getSelection();let located=false;if(docEditor?.editor?.view?.dom===active){try{const r=docEditor.editor.view.coordsAtPos(docEditor.editor.state.selection.head);if(Number.isFinite(r.top)&&r.bottom>=r.top){rect=r;located=true;}}catch{}}if(!located&&s?.rangeCount&&active.contains(s.anchorNode)){const r=s.getRangeAt(0).getBoundingClientRect();if(r.height>0&&Number.isFinite(r.top)){rect=r;located=true;}else{const n=s.anchorNode.nodeType===1?s.anchorNode:s.anchorNode.parentElement;const p=n?.closest?.('p, .cm-line');if(p)rect=p.getBoundingClientRect();}}if(!located&&rect.bottom-rect.top>48)rect={top:rect.top,bottom:rect.top+28};}
 const top=vv?.offsetTop||0;let bottom=top+(vv?.height||innerHeight);const footer=document.querySelector('footer');if(footer&&getComputedStyle(footer).display!=='none'&&!quickMode())bottom=Math.min(bottom,footer.getBoundingClientRect().top);
 const delta=caretDelta(rect,top,bottom);if(Math.abs(delta)>2)window.scrollBy({top:delta,behavior:'instant'});
}
function scheduleCaret(){if(focusFrame)cancelAnimationFrame(focusFrame);focusFrame=requestAnimationFrame(()=>{focusFrame=0;revealCaret();});}
function settleCaret(){scheduleCaret();for(const t of focusTimers)clearTimeout(t);focusTimers=[setTimeout(scheduleCaret,100),setTimeout(scheduleCaret,350)];}
const baseR2Viewport=viewport;viewport=function(){baseR2Viewport();const v=window.visualViewport;const clipped=mobileMath&&!visualMobile()&&v&&v.scale>=.95&&v.scale<=1.05?Math.max(0,innerHeight-v.height-v.offsetTop):0;document.documentElement.style.setProperty('--typing-occlusion',Math.round(clipped)+'px');document.documentElement.classList.toggle('typing-compact',mobileMath&&!visualMobile()&&!!v&&v.height<430);};
document.addEventListener('focusin',settleCaret);document.addEventListener('input',scheduleCaret);window.addEventListener('resize',settleCaret);window.visualViewport?.addEventListener('resize',settleCaret);try{tg?.onEvent?.('viewportChanged',()=>{viewport();settleCaret();});}catch{}
const r2Locale=applyLocale;applyLocale=function(){r2Locale();$('inline-share').textContent=tr('ارسال از طریق Inline','Send via Inline');$('open-inline').textContent=tr('بازکردن انتخاب چت','Open chat selection');$('copy-diagnostic').textContent=tr('کپی گزارش خطا','Copy diagnostic');$('stop-share-wait').textContent=tr('توقف انتظار','Stop waiting');updateDeliveryControls();};

// R4.3.4 audit candidate: keep the established local editor and transport contract.
function cancelActiveFormula(){
 if(!edit||busy)return;
 if(quickMode()){cancelQuick();return;}
 const source=rawFormula?window.LTXCode.field('formula-raw').value:mlSource();
 const original=edit.target?.fields?.expr||'';
 const dirty=source!==original||$('struct-display').checked!==!!edit.target?.display;
 if(dirty&&!confirm(tr('تغییرات ثبت نشدهٔ فرمول کنار گذاشته شود؟','Discard unsaved formula changes?')))return;
 closeEdit();if(!mobileMath)docEditor?.focus();
}
$('struct-cancel').onclick=cancelActiveFormula;
$('retry-open').onclick=()=>{flushDraft();location.reload();};
const auditLocale=applyLocale;
applyLocale=function(){auditLocale();$('retry-open').textContent=tr('تلاش دوباره','Try again');$('local-save-warning').textContent=tr('ذخیرهٔ محلی ممکن نشد؛ پیش از بستن، نوشته را کپی کن.','Local saving failed; copy your draft before closing.');$('share-warning').textContent=tr('نتیجهٔ ارسال قبلی نامشخص است؛ پیش از ارسال مجدد، چت را بررسی کن.','The previous send is unconfirmed; check the chat before sending again.');$('quick-error').setAttribute('aria-live','polite');if(quickMode())quickPaint();for(const id of ['raw','formula-raw']){const field=$(id);field.parentElement.querySelector('.cm-content')?.setAttribute('aria-label',field.getAttribute('aria-label'));}labelFormulaChips();};
const auditEditState=editState;
editState=function(on){auditEditState(on);$('help-toggle').disabled=on;$('help').hidden=true;$('language-toggle').disabled=busy;};
const auditReadiness=updateReadiness;
updateReadiness=function(){auditReadiness();$('share-warning').hidden=!deliveryUncertain;$('language-toggle').disabled=busy;$('clear-message').disabled=!spec||busy||!!edit;$('raw-mode').disabled=!spec||busy||!!edit;$('add-text').disabled=!spec||busy||!!edit;$('text-style').disabled=!spec||busy||!!edit;for(const id of ['simple-mode','export-visual','import-source','rich-example'])$(id).disabled=!spec||busy||!!edit;syncDocUndo();};
const auditClose=closeEdit;
closeEdit=function(){auditClose();docEditRange=null;docTargetPos=null;};
document.addEventListener('keydown',e=>{if(e.key!=='Escape'||e.isComposing||e.defaultPrevented||busy)return;if(edit){e.preventDefault();cancelActiveFormula();}else if(!$('preview-card').hidden){e.preventDefault();$('close-preview').click();}else if(!$('help').hidden){e.preventDefault();$('close-help').click();}else if(!$('link-panel').hidden){e.preventDefault();$('link-panel').hidden=true;}});
const auditInit=init;init=async function(){await auditInit();if(deliveryUncertain&&spec)deliveryError('SHARE',failCode('UNCONFIRMED','نتیجهٔ ارسال قبلی نامشخص است؛ ابتدا چت را بررسی کن.','Previous send is unconfirmed; check the chat before retrying.'));};
$('help-toggle').setAttribute('aria-expanded','false');new MutationObserver(()=>$('help-toggle').setAttribute('aria-expanded',String(!$('help').hidden))).observe($('help'),{attributes:true,attributeFilter:['hidden']});
// Before entering an editor, keep its existing draft even on a short interruption.
window.addEventListener('blur',()=>{if(spec)flushDraft();});
/* Audit2: measure the actual usable space rather than assuming a fixed footer. */
(function adaptiveSpace(){
 const root=document.documentElement, footer=document.querySelector('footer');
 let frame=0, last='';
 function measure(){frame=0;const v=window.visualViewport;
  const h=v&&Math.abs(v.scale-1)<.05?v.height:window.innerHeight;
  const w=root.clientWidth||window.innerWidth;
  const f=footer&&!footer.hidden?Math.ceil(footer.getBoundingClientRect().height):0;
  const values=[Math.max(1,Math.floor(w)),Math.max(1,Math.floor(h)),Math.max(0,f)];
  const key=values.join(':');if(key===last)return;last=key;
  root.style.setProperty('--ltx-available-width',values[0]+'px');root.style.setProperty('--ltx-available-height',values[1]+'px');
  root.style.setProperty('--ltx-footer-height',values[2]+'px');
  root.classList.toggle('ltx-short-space',values[1]<440);
 }
 function schedule(){if(!frame)frame=requestAnimationFrame(measure)}
 if(typeof ResizeObserver==='function'&&footer){const observer=new ResizeObserver(schedule);observer.observe(footer)}
 else if(footer)new MutationObserver(schedule).observe(footer,{childList:true,subtree:true,attributes:true,characterData:true});
 window.addEventListener('resize',schedule);window.addEventListener('orientationchange',schedule);
 window.visualViewport?.addEventListener('resize',schedule);window.visualViewport?.addEventListener('scroll',schedule);
 for(const event of ['viewportChanged','safeAreaChanged','contentSafeAreaChanged'])try{tg?.onEvent?.(event,schedule)}catch{}
 schedule();
})();
/* Audit3: lazy MathLive, independent of the text composer. No changes to API or document schema. */
let mathLoad=null, mathLoadError=false;
function resolveInitialLocale(){
 let chosen=spec?.language;try{const saved=localStorage.getItem('ltx-language-v1');if(saved==='en'||saved==='fa')chosen=saved;}catch{};
 if(chosen==='en'||chosen==='fa')locale=chosen;try{localStorage.setItem('ltx-startup-language-v1',locale);}catch{}document.documentElement.lang=locale;document.documentElement.dir=locale==='en'?'ltr':'rtl';
}
function storedMathNeedsEngine(){try{const d=JSON.parse(sessionStorage.getItem('ltx-current-'+ticket));return !!(d&&d.v===1&&Date.now()-d.at<=3600000&&(d.edit||d.parts?.some(p=>p.type==='math')))}catch{return false;}}
function refreshRecoveredMath(){
 const chips=[...$('parts').querySelectorAll('.formula-chip')], formulas=parts.filter(p=>p.type==='math');
 if(chips.length===formulas.length)chips.forEach((chip,i)=>{if(chip.querySelector('.source-fallback')){const source=formulas[i].fields?.expr;if(source){const rendered=mathNode(null,source);if(rendered.classList.contains('ml-preview'))chip.replaceChildren(rendered);}}});
 labelFormulaChips();if(edit&&rawFormula&&!edit.quick)queueRawPreview();
}
/* Audit8: MathLive static styles are needed only with the math engine.
   Load JS/CSS together; retry just the missing asset and never re-register the custom element. */
let mathStyleReady=false,mathStylePending=null;
function loadMathStyle(){
 if(mathStyleReady)return Promise.resolve();if(mathStylePending)return mathStylePending;
 mathStylePending=new Promise((resolve,reject)=>{
  const link=document.createElement('link');link.rel='stylesheet';link.href='/vendor/mathlive-262ef9aec0d3555764ba/mathlive-static.css';
  link.onload=()=>{mathStyleReady=true;resolve();};link.onerror=()=>{link.remove();reject(Error('MATH_STYLE_NETWORK'));};document.head.append(link);
 }).finally(()=>{mathStylePending=null;});return mathStylePending;
}
function loadMathScript(){
 if(window.MathLive&&customElements.get('math-field'))return Promise.resolve();
 return new Promise((resolve,reject)=>{
  const script=document.createElement('script');script.src='/vendor/mathlive-262ef9aec0d3555764ba/mathlive.min.js';script.async=true;
  script.onload=()=>{if(window.MathLive&&customElements.get('math-field'))resolve();else{script.remove();reject(Error('MATH_ENGINE_UNAVAILABLE'));}};
  script.onerror=()=>{script.remove();reject(Error('MATH_ENGINE_NETWORK'));};document.head.append(script);
 });
}
function loadMathEngine(){
 if(mlReady)return Promise.resolve();if(mathLoad)return mathLoad;
 mathLoadError=false;
 // Wait for both outcomes before retrying; a late script must not be injected twice.
 mathLoad=Promise.allSettled([loadMathScript(),loadMathStyle()]).then(results=>{
  const failure=results.find(x=>x.status==='rejected');if(failure)throw failure.reason;
  ML=window.MathLive;if(!ML||!customElements.get('math-field')||!mathStyleReady)throw Error('MATH_ENGINE_UNAVAILABLE');
  MathfieldElement.fontsDirectory='/vendor/mathlive-262ef9aec0d3555764ba/fonts';MathfieldElement.soundsDirectory=null;MathfieldElement.keypressVibration=$('haptic').checked;mlReady=true;
  refreshRecoveredMath();
 }).catch(e=>{mlReady=false;mathLoadError=true;throw e;}).finally(()=>{mathLoad=null;});
 return mathLoad;
}
function warmQuick(){loadMathEngine().then(()=>{if(quickMode())quickPaint();}).catch(()=>{if(quickMode())quickPaint();});if(quickMode())quickPaint();}
const preAudit3Quick=openQuick;openQuick=function(...args){preAudit3Quick(...args);if(quickMode()&&!mlReady)warmQuick();};
$('quick-commit').onclick=()=>commitQuick();$('math-retry').onclick=warmQuick;
let mathActionPending=false;
function withMathEngine(action,button=null){
 if(mlReady){action();return;}if(mathActionPending)return;
 const context=edit,mode=rawMode,doc=docEditor?.editor.state.doc,sel=docEditor?.selection;
 mathActionPending=true;if(button)button.setAttribute('aria-busy','true');
 const loading=tr('در حال بارگذاری موتور ریاضی…','Loading math engine…');if(context?.quick)$('quick-error').textContent=loading;else if(context)structStatus(loading);else status(loading);
 loadMathEngine().then(()=>{if(!spec||busy||edit!==context||rawMode!==mode||(!context&&(docEditor?.editor.state.doc!==doc||docEditor?.selection?.from!==sel?.from||docEditor?.selection?.to!==sel?.to)))return;if(!context&&$('status').textContent===loading)status('');action();}).catch(()=>{const msg=tr('موتور ریاضی بارگذاری نشد؛ نوشته محفوظ است. دوباره تلاش کن.','Math engine failed to load; draft kept. Retry.');if(edit?.quick)quickPaint();else if(edit)structStatus(msg,true);else status(msg);}).finally(()=>{mathActionPending=false;if(button)button.removeAttribute('aria-busy');if(!context&&$('status').textContent===loading)status('');});
}
for(const id of ['add-math','quick-advanced','convert-selection','visual-mode','import-source']){const b=$(id),handler=b.onclick;b.onclick=e=>withMathEngine(()=>handler.call(b,e),b);}
const preAudit3EditFormula=openFormulaForEditing;openFormulaForEditing=function(p){if(quickExisting(p.fields?.expr)){preAudit3EditFormula(p);return;}withMathEngine(()=>{if(parts.includes(p))preAudit3EditFormula(p);});};
// Keep title and current text aligned even when a formula node view replaces its markup.
let labelFrame=0;new MutationObserver(()=>{if(!labelFrame)labelFrame=requestAnimationFrame(()=>{labelFrame=0;labelFormulaChips();});}).observe($('parts'),{childList:true,subtree:true,characterData:true});
/* Audit5: keep the rotated disclosure and focused math controls inside their real bounds. */
function panelFocusDelta(rect,top,bottom,margin=4){
 if(!rect||![rect.top,rect.bottom,top,bottom].every(Number.isFinite)||bottom-top<=2*margin)return 0;
 if(rect.top<top+margin)return rect.top-top-margin;
 if(rect.bottom>bottom-margin)return rect.bottom-bottom+margin;
 return 0;
}
function revealPanelFocus(target){
 const panel=$('struct-panel'),root=document.documentElement;
 if(!target||!panel.contains(target)||!(root.classList.contains('visual-math-open')||root.classList.contains('desktop-math-open'))||panel.hidden)return;
 const r=panel.getBoundingClientRect(),v=window.visualViewport,footer=document.querySelector('footer');
 const normalZoom=!v||Math.abs(v.scale-1)<.05;
 const top=Math.max(r.top,normalZoom?(v?.offsetTop||0):r.top);
 let bottom=Math.min(r.bottom,normalZoom?((v?.offsetTop||0)+(v?.height||innerHeight)):r.bottom);
 if(footer&&getComputedStyle(footer).display!=='none')bottom=Math.min(bottom,footer.getBoundingClientRect().top);
 const delta=panelFocusDelta(target.getBoundingClientRect(),top,bottom);
 if(Math.abs(delta)>1)panel.scrollTop+=delta;
}
document.addEventListener('focusin',e=>{const target=e.target;if(!$('struct-panel').contains(target))return;revealPanelFocus(target);requestAnimationFrame(()=>{if(document.activeElement===target)revealPanelFocus(target)});});
/* Keep the 100 KB extended catalog off the cold text/Quick path. The full catalog
   is loaded on first palette use; incomplete results are never called complete. */
let catalogLoading=null,catalogFailed=false;
function syncCatalogCategories(){
 const select=$('struct-categories');const existing=new Set([...select.options].map(o=>o.value));
 for(const g of P.groups)if(!existing.has(g)){const o=el('option',locale==='en'?(R.GROUP_EN[g]||g):g);o.value=g;select.append(o);}
 select.value=group;select.disabled=false;
}
function loadExtendedCatalog(){
 if(window.LTXMathLibrary)return Promise.resolve();if(catalogLoading)return catalogLoading;catalogFailed=false;
 catalogLoading=new Promise((resolve,reject)=>{
  const script=document.createElement('script');script.src='/math-catalog.js?v=8';script.async=true;
  script.onload=()=>{if(window.LTXMathLibrary){resolve();}else{script.remove();reject(Error('CATALOG_UNAVAILABLE'));}};
  script.onerror=()=>{script.remove();reject(Error('CATALOG_NETWORK'));};document.head.append(script);
 }).then(()=>{syncCatalogCategories();paletteKey=null;}).catch(e=>{catalogFailed=true;throw e;}).finally(()=>{catalogLoading=null;});
 return catalogLoading;
}
const renderCompleteCatalog=renderPalette;
function catalogNotice(){
 const out=$('struct-tools');out.replaceChildren();$('struct-categories').disabled=true;
 const note=el('p',catalogFailed?tr('کتابخانهٔ کامل بارگذاری نشد؛ نوشته محفوظ است.','Full library could not load; your draft is kept.'):tr('در حال بارگذاری کتابخانهٔ ریاضی…','Loading math library…'),'catalog-load-status');note.setAttribute('role','status');out.append(note);
 if(catalogFailed){const retry=btn(tr('تلاش دوباره','Try again'),()=>{catalogFailed=false;renderPalette();},'catalog-retry');out.append(retry);}
}
renderPalette=function(){
 if($('palette-panel').hidden){paletteKey=null;return;}
 if(window.LTXMathLibrary){syncCatalogCategories();renderCompleteCatalog();return;}
 catalogNotice();if(catalogFailed||catalogLoading)return;
 loadExtendedCatalog().then(()=>{if(!$('palette-panel').hidden)renderPalette();}).catch(()=>{if(!$('palette-panel').hidden)catalogNotice();});
};
/* Audit9: preserve exact plain starter text without copying markup or silently
   merging it with a seeded, raw, styled, mathematical or unconfirmed draft. */
function adoptStartupDraft(candidate,restored){
 const starter=window.LTXStartup;if(!starter)return;
 const current=docEditor?starter.plainDoc(docEditor.editor.getJSON()):null;
 if(!candidate?.dirty){starter.hide();return;}
 if(!rawMode&&!edit&&!deliveryUncertain&&docEditor&&starter.mayAdopt(candidate,restored,spec?.seed,current)){
  const old=docEditor.editor.getJSON();
  try{
   const next=starter.plainJSON(candidate.value);
   if(!docEditor.editor.commands.setContent(next,{emitUpdate:false})||starter.plainDoc(docEditor.editor.getJSON())!==candidate.value)throw Error('STARTUP_TEXT_MISMATCH');
   syncParts();
   // Native textarea offsets count UTF-16 code units, as ProseMirror does.
   // Each paragraph boundary consumes two positions vs. one newline.
   const pos=n=>{const prefix=candidate.value.slice(0,n);return 1+n+(prefix.match(/\n/g)||[]).length;};
   docEditor.editor.commands.setTextSelection({from:pos(candidate.selection[0]),to:pos(candidate.selection[1])});
   changed();flushDraft();
   const saved=JSON.parse(sessionStorage.getItem('ltx-current-'+ticket));
   if(starter.plainDoc(saved?.docJSON)!==candidate.value||!starter.clear()){
    starter.recovery(candidate.value);
   }else starter.hide();
   return;
  }catch(e){try{docEditor.editor.commands.setContent(old,{emitUpdate:false});syncParts();changed();flushDraft()}catch{}}
 }
 starter.recovery(candidate.value);
}
const startupLocale=applyLocale;applyLocale=function(){startupLocale();window.LTXStartup?.relabel();};
const startupReadiness=updateReadiness;updateReadiness=function(){startupReadiness();if(window.LTXStartup?.active)window.LTXStartup.relabel();};
applyLocale();updateReadiness();init();
