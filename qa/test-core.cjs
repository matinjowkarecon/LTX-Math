'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=process.argv[2]||path.join(__dirname,'changes');
const app=fs.readFileSync(path.join(root,'app.js'),'utf8');
const between=(a,b)=>{const i=app.indexOf(a),j=app.indexOf(b,i);assert(i>=0&&j>i,a);return app.slice(i,j);};
const ctx=vm.createContext({console,Date,styles:[['plain'],['b'],['url']]});
vm.runInContext(between('const QUICK_MODES=','function openFormulaForEditing(')+between('function responseIssue(','async function req(')+between('function validQuery(','function failCode(')+between('function validStoredPart(','function restore(')+between('function caretDelta(','let focusFrame=')+'\nglobalThis.testAPI={quickValue,quickExpression,quickExisting,QUICK_SYMBOLS,responseIssue,validStoredPart,caretDelta,validQuery};',ctx);
const a=ctx.testAPI;let passed=0,failed=[];function check(name,fn){try{fn();passed++;}catch(e){failed.push({name,error:e.message});}}const eq=(x,y)=>assert.deepEqual(JSON.parse(JSON.stringify(x)),JSON.parse(JSON.stringify(y)));
for(let i=0;i<10;i++){for(const base of [1776,1632])check('digit '+base+' '+i,()=>eq(a.quickValue('x+'+String.fromCharCode(base+i)),'x+'+i));}
for(const [input,expected] of [[' ۱۲٫۵ ','12.5'],['١٢،٣','12,3'],['x\u00a0+2','x +2'],['2×3','2\\times 3'],['a≤b','a\\le b'],['x−3','x-3'],['x!','x!'],['(0,1]','(0,1]'],['[0,1)','[0,1)'],['(x+[y])','(x+[y])'],['|x|','|x|'],['3/5','3/5'],['∞','\\infty ']])check('quick '+input,()=>eq(a.quickValue(input),expected));
for(const input of ['', ' ', 'x+', 'x=', 'x÷', 'x/', 'x≤','x(',')x','(x','x)','x^2','x_1','\\frac{1}{2}','متن','<script>','x\n2','a'.repeat(161),'!', '()','x&y','x$y'])check('reject '+JSON.stringify(input),()=>eq(a.quickValue(input),null));
for(const [symbol,tex] of Object.entries(a.QUICK_SYMBOLS)){check('symbol '+symbol,()=>eq(a.quickValue('x'+symbol+'y'),'x'+tex+'y'));check('roundtrip '+symbol,()=>{let e=a.quickExpression('fraction','x'+symbol+'y','2');let q=a.quickExisting(e);assert(q);eq(a.quickExpression(q.kind,q.a,q.b),e);});}
for(const [kind,x,y,e] of [['fraction','3','5','\\frac{3}{5}'],['root','x+1','','\\sqrt{x+1}'],['power','x','2','{x}^{2}'],['expression','2x+3=7','','2x+3=7'],['fraction','x','',null],['power','','2',null],['bad','1','2',null]])check('mode '+kind+' '+x+' '+y,()=>eq(a.quickExpression(kind,x,y),e));
for(const [name,route,data,expect] of [
 ['open','/api/open',{username:'ltxmathbot',seed:''},null],['open invalid','/api/open',{username:'a'},'OPEN_INVALID'],['open bad seed','/api/open',{username:'ltxmathbot',seed:42},'OPEN_INVALID'],['boot','/api/bootstrap',{ticket:'abc'},null],['boot missing','/api/bootstrap',{},'BOOTSTRAP_INVALID'],['draft','/api/draft',{query:'~'+'a'.repeat(24)},null],['draft bad','/api/draft',{query:'@bad'},'QUERY_INVALID'],['prepared','/api/prepared',{id:'demo',expiration_date:Date.now()/1000+60},null],['prepared expired','/api/prepared',{id:'demo',expiration_date:0},'PREPARED_INVALID'],['prepared wrong type','/api/prepared',{id:4,expiration_date:Date.now()/1000+60},'PREPARED_INVALID'],['preview','/api/preview',{payload:{blocks:[]},local_preview:[]},null],['preview bad','/api/preview',{payload:{}},'PREVIEW_INVALID'],['preview missing local','/api/preview',{payload:{blocks:[]}},'PREVIEW_INVALID'],['null','/api/open',null,'RESPONSE_INVALID'],['array','/api/open',[],'RESPONSE_INVALID']])check('api '+name,()=>eq(a.responseIssue(route,data),expect));
check('preview bounded recursion',()=>{let obj={};for(let i=0;i<70;i++)obj={child:obj};eq(a.responseIssue('/api/preview',{payload:{blocks:[obj]},local_preview:[]}),'PREVIEW_COMPLEX');});
check('preview bounded nodes',()=>eq(a.responseIssue('/api/preview',{payload:{blocks:Array.from({length:50001},()=>({}))},local_preview:[]}),'PREVIEW_COMPLEX'));
for(const [input,expected] of [[{type:'text',text:'abc',style:'plain'},true],[{type:'text',text:4,style:'plain'},false],[{type:'text',text:'x',style:'oops'},false],[{type:'math',kind:'raw',fields:{expr:'x^2'}},true],[{type:'math',kind:'raw',fields:{expr:5}},false],[{type:'math',kind:'raw',fields:[]},false],[null,false]])check('stored '+JSON.stringify(input),()=>eq(!!a.validStoredPart(input),expected));
for(const [rect,t,b,expect] of [[{top:50,bottom:70},0,100,0],[{top:3,bottom:20},0,100,-9],[{top:80,bottom:97},0,100,9],[{top:20,bottom:30},0,25,0],[null,0,100,0]])check('caret '+JSON.stringify(rect),()=>eq(a.caretDelta(rect,t,b),expect));
// Optional original fixture paths: isolated catalog and structured parser tests, no DOM or vendor stubs presented as real browser validation.
if(fs.existsSync(path.join(root,'structure.js'))){const c=vm.createContext({console,LTXRefine:{GROUP_EN:{}}});c.window=c;for(const f of ['structure.js','palette.js','math-catalog.js'])vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),c);const P=c.LTXPalette,lib=c.LTXMathLibrary,S=c.LTXStructure;
 check('catalog unique IDs',()=>eq(new Set(P.all.map(x=>x.id)).size,P.all.length));
 for(const row of lib.active)check('catalog mapping '+row.catalogId,()=>assert(P.all.some(x=>x.id===row.toolId)));
 for(const g of P.groups)check('catalog group '+g,()=>assert(P.search('',g).every(x=>x.group===g)));
 for(const q of ['fraction','کسر','alpha','آلفا','\\Gamma','انتگرال','matrix','اقتصاد','variance','derivative','limit'])check('catalog search '+q,()=>assert(P.search(q,'').length>0));
 check('structure fraction model',()=>{const n=S.node('fraction');assert(n.children.length===2);});
 console.log('Catalog mappings checked:',lib.active.length,'(isolated catalog; not full editor bundle)');
}

// Audit4: execute the actual Quick functions with a deliberately controlled mock UI.
{
 const nodes={};for(const id of ['quick-result','quick-commit','quick-a','quick-b','quick-second','quick-display','quick-error','struct-display','math-retry'])nodes[id]={hidden:false,disabled:false,textContent:'',value:'',checked:false,replaceChildren(){this.content=[]},append(x){this.content.push(x)},setAttribute(k,v){this[k]=v}};
 const c=vm.createContext({console, nodes, q:{kind:'fraction',a:'۳',b:'۵',display:false},mlReady:false,mathLoadError:false,busy:false,commits:[],saves:0,$:id=>nodes[id],tr:(fa,en)=>en,mathNode:(x,y)=>({source:y}),validML:()=>true});
 vm.runInContext(between('const QUICK_MODES=','function openFormulaForEditing(')+`\nfunction quickMode(){return q;}function quickRead(){return q;}function saveSession(){saves++;}function commitFormulaLocal(expr,display){commits.push({expr,display});}\n`+between('function quickPaint()','function quickLabels()')+between('function commitQuick()','function advanceQuick()'),c);
 const run=(code)=>vm.runInContext(code,c);
 for(const state of ['pending','failed','ready','invalid','busy'])check('audit4 quick lifecycle '+state,()=>{
  run(`mlReady=${['ready','invalid','busy'].includes(state)};mathLoadError=${state==='failed'};busy=${state==='busy'};q.a='۳';q.b=${state==='invalid'?"''":"'۵'"};commits=[];quickPaint();commitQuick();`);
  assert.equal(nodes['quick-commit'].disabled,state!=='ready');assert.equal(nodes['math-retry'].hidden,state!=='failed');
  if(state==='ready')eq(c.commits,[{expr:'\\frac{3}{5}',display:false}]);else eq(c.commits,[]);
 });
 check('audit4 pending/failure repeated input and display changes never enable commit',()=>{run(`mlReady=false;mathLoadError=true;busy=false;commits=[];for(let i=1;i<=100;i++){q.a=String(i);q.b='5';q.display=!!(i%2);quickPaint();if(!nodes['quick-commit'].disabled)throw Error('enabled during failure');commitQuick();}`);eq(c.commits,[]);assert.equal(c.q.a,'100');});
 check('audit4 stale listener regression',()=>{assert(app.includes("addEventListener('input',()=>quickPaint())"));assert(app.includes("addEventListener('change',()=>quickPaint())"));assert(!app.includes('const preAudit3QuickPaint='));});
 check('audit4 engine validation still required',()=>{run(`mlReady=true;mathLoadError=false;busy=false;validML=()=>false;q.a='3';q.b='5';commits=[];quickPaint();commitQuick();`);assert.equal(nodes['quick-commit'].disabled,true);eq(c.commits,[]);});
 // Test actual label updater with content-bearing, zero-width-only, and empty nodes.
 const chip=(text)=>({textContent:text,attributes:{'aria-label':'stale'},setAttribute(k,v){this.attributes[k]=v},removeAttribute(k){delete this.attributes[k]}});
 const cs=[chip('5\n3\u200b'),chip('x2'),chip('\u200b'),chip('')];const lc=vm.createContext({$:()=>({querySelectorAll:()=>cs}),tr:(fa,en)=>en});vm.runInContext(between('function labelFormulaChips()','redraw=function(){makeDocument()')+'\nlabelFormulaChips();',lc);
 for(let j=0;j<cs.length;j++)check('audit4 formula accessible-name policy '+j,()=>{assert.equal(cs[j].attributes['aria-label'],j<2?undefined:'Edit formula');assert.equal(cs[j].attributes['aria-description'],'Edit formula');});
}
// Audit5: exercise the exact focus geometry helper independently of a browser.
{
 const c=vm.createContext({});vm.runInContext(between('function panelFocusDelta(','function revealPanelFocus(')+'\nglobalThis.delta=panelFocusDelta;',c);
 for(const [r,t,b,expected] of [[{top:403,bottom:427},0,411,20],[{top:4,bottom:28},0,411,0],[{top:1,bottom:25},0,411,-3],[{top:20,bottom:40},15,60,0],[{top:20,bottom:70},15,60,14],[null,0,411,0],[{top:0,bottom:24},0,4,0],[{top:NaN,bottom:30},0,411,0]])check('audit5 panel focus delta '+JSON.stringify(r),()=>eq(c.delta(r,t,b),expected));
 check('audit5 disclosure glyph is a fixed square',()=>assert(fs.readFileSync(path.join(root,'style.css'),'utf8').includes('flex:0 0 24px;width:24px;height:24px;line-height:1;')));
 check('audit5 extended catalog not loaded eagerly',()=>assert(!fs.readFileSync(path.join(root,'index.html'),'utf8').includes('src="/math-catalog.js')));
}
console.log(JSON.stringify({passed,failed:failed.length,failures:failed},null,2));if(failed.length)process.exitCode=1;
