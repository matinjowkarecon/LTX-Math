'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const src=fs.readFileSync(path.join(process.argv[2]||'changes','startup.js'),'utf8');
const app=fs.readFileSync(path.join(process.argv[2]||'changes','app.js'),'utf8');
const checks=[];const eq=(a,b)=>assert.equal(JSON.stringify(a),JSON.stringify(b));
const make=(initial={},search='?ticket=synthetic',failStorage=false)=>{
 const data=new Map(Object.entries(initial));const nodes=new Map();
 function node(id){
  if(nodes.has(id))return nodes.get(id);
  const x={id,hidden:true,textContent:'فارسی',value:'',readOnly:false,disabled:false,selectionStart:0,selectionEnd:0,dataset:{},attrs:{},events:{},isConnected:true,addEventListener(k,f){(this.events[k]??=[]).push(f)},fire(k){for(const f of this.events[k]||[])f({})},setAttribute(k,v){this.attrs[k]=v},getAttribute(k){return this.attrs[k]??null},hasAttribute(k){return k in this.attrs},getBoundingClientRect(){return {width:300}},focus(){doc.activeElement=this},select(){},};
  nodes.set(id,x);return x;
 }
 const doc={documentElement:node('html'),activeElement:null,getElementById:node,querySelector:node};
 const store={getItem:k=>data.get(k)??null,setItem:(k,v)=>{if(failStorage)throw Error('quota');data.set(k,v)},removeItem:k=>{if(failStorage)throw Error('quota');data.delete(k)}};
 const c=vm.createContext({console,URLSearchParams,Date,JSON,WeakMap,document:doc,navigator:{language:'en-US'},location:{search,reload(){}},sessionStorage:store,localStorage:{getItem:()=>null},matchMedia:()=>({matches:false}),MutationObserver:class{observe(){}disconnect(){}},requestAnimationFrame:f=>f(),performance:{mark(){}},setTimeout:()=>1,clearTimeout(){},confirm:()=>true,addEventListener(){}});
 c.window=c;vm.runInContext(src,c);return {api:c.LTXStartup,doc,node,store,data,c};
};
async function check(name,fn){try{await fn();checks.push({name,pass:true})}catch(e){checks.push({name,pass:false,error:String(e.stack||e)})}}
(async()=>{
 const recKey='ltx-current-synthetic',pendingKey='ltx-startup-v1:synthetic';
 const rec=(text,extra={})=>JSON.stringify({v:1,at:Date.now(),parts:[{type:'text',style:'plain',text,url:''}],rawMode:false,raw:'',...extra});
 await check('new composer genuinely editable',()=>{const x=make();assert(x.api.active);assert.equal(x.node('startup-box').hidden,false);assert.equal(x.node('startup-text').readOnly,false);assert.equal(x.doc.documentElement.lang,'en');});
 await check('existing plain draft exact, no edit needs no transfer',async()=>{const x=make({[recKey]:rec('Existing فارسی')});assert.equal(x.node('startup-text').value,'Existing فارسی');assert.equal((await x.api.prepare()).dirty,false);x.api.hide();assert(!x.api.active);});
 await check('existing raw/styled/math/uncertain drafts are not flattened',()=>{for(const r of [{raw:'$x$'},{rawMode:true},{edit:{}},{deliveryUncertain:true},{parts:[{type:'math',fields:{expr:'x'}}]},{parts:[{type:'text',style:'b',text:'Hi'}]}])assert(!make({[recKey]:rec('x',r)}).api.active);});
 await check('plain JSON preserves whitespace, unicode, line breaks and literal markup',()=>{const x=make();for(const t of ['',' فارسی\n\n$x$\n','<img src=x onerror=alert(1)>','a\n😀b\n'])assert.equal(x.api.plainDoc(x.api.plainJSON(t)),t);});
 await check('pending draft stored exactly and cleared only explicitly',async()=>{const x=make();const f=x.node('startup-text');f.value='متن\n\nText';f.fire('input');assert.equal(JSON.parse(x.store.getItem(pendingKey)).value,f.value);const p=await x.api.prepare();assert(p.dirty);assert.equal(p.value,f.value);assert(f.readOnly);assert(x.api.hasPending);assert(x.api.clear());assert.equal(x.store.getItem(pendingKey),null);});
 await check('focus and IME wait; exact latest text after blur',async()=>{const x=make(),f=x.node('startup-text');f.focus();f.fire('compositionstart');f.value='اول';f.fire('input');let done=false;const p=x.api.prepare().then(v=>{done=true;return v});await Promise.resolve();assert(!done);assert(!x.node('startup-continue').hidden);x.doc.activeElement=null;f.fire('blur');await Promise.resolve();assert(!done);f.value='آخر';f.fire('compositionend');assert.equal((await p).value,'آخر');});
 await check('reload recovers matching ticket, different base becomes conflict',async()=>{const a=make();a.node('startup-text').value='pending';a.node('startup-text').fire('input');const saved=a.store.getItem(pendingKey);const b=make({[pendingKey]:saved});const p=await b.api.prepare();assert.equal(p.value,'pending');assert(!p.conflict);const c=make({[pendingKey]:saved,[recKey]:rec('other')});assert((await c.api.prepare()).conflict);});
 await check('new seed and incompatible restore never implicitly merge',async()=>{const x=make();x.node('startup-text').value='early';x.node('startup-text').fire('input');const p=await x.api.prepare();assert(x.api.mayAdopt(p,false,'',''));assert(!x.api.mayAdopt(p,false,'seed','seed'));assert(!x.api.mayAdopt(p,true,'','changed'));assert(!x.api.mayAdopt({...p,conflict:true},false,'',''));});
 await check('recovery remains addressable, text exact and conflict persisted',()=>{const x=make();x.api.recovery('unmerged');assert(x.api.hasPending);assert(!x.node('startup-recovery').hidden);assert.equal(x.node('startup-recovery-text').value,'unmerged');assert(JSON.parse(x.store.getItem(pendingKey)).conflict);x.node('startup-dismiss').onclick();assert(!x.api.hasPending);assert(x.node('startup-recovery').hidden);});
 await check('storage denial leaves warning and in-memory input',async()=>{const x=make({},'?ticket=synthetic',true);x.node('startup-text').value='unsaved';x.node('startup-text').fire('input');assert(!x.node('startup-storage-warning').hidden);assert.equal((await x.api.prepare()).value,'unsaved');assert(!x.api.clear());});
 await check('unscoped bootstrap recovery is not auto-merged across launches',async()=>{const x=make({},'');x.node('startup-text').value='earlier';x.node('startup-text').fire('input');const y=make({'ltx-startup-v1:bootstrap':x.store.getItem('ltx-startup-v1:bootstrap')},'');assert((await y.api.prepare()).conflict);});
 await check('bootstrap buffer follows newly issued ticket atomically',async()=>{const x=make({},'');x.node('startup-text').value='before ticket';x.node('startup-text').fire('input');x.api.bindTicket('issued');assert.equal(x.store.getItem('ltx-startup-v1:bootstrap'),null);assert.equal(JSON.parse(x.store.getItem('ltx-startup-v1:issued')).value,'before ticket');const y=make({'ltx-startup-v1:issued':x.store.getItem('ltx-startup-v1:issued')},'?ticket=issued');assert.equal((await y.api.prepare()).value,'before ticket');});
 await check('language originals retained for established full language toggle',()=>{const x=make();assert.equal(x.api.faText.get(x.node('#editor h2')),'فارسی');assert.equal(x.node('#editor h2').textContent,'Message');assert(app.includes('LTXStartup?.faText.get(n)'));});
 const failure=checks.filter(x=>!x.pass);console.log(JSON.stringify({passed:checks.length-failure.length,failed:failure.length,checks},null,2));if(failure.length)process.exitCode=1;
})();
