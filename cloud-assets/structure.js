/* Local structured math model. No network or external dependencies. */
(function(root){
'use strict';
const defs={
 fraction:['صورت','مخرج'],power:['پایه','توان'],root:['زیر رادیکال'],nthroot:['درجه','زیر رادیکال'],subscript:['پایه','اندیس'],
 integral:['کران پایین','کران بالا','تابع','متغیر'],indefinite:['تابع','متغیر'],sum:['از','تا','عبارت'],product:['از','تا','عبارت'],limit:['متغیر','به سمت','عبارت'],
 derivative:['تابع','متغیر'],partial:['تابع','متغیر'],secondDerivative:['تابع','متغیر'],secondPartial:['تابع','متغیر'],log:['پایه','عبارت'],absolute:['عبارت'],matrix:['بالا چپ','بالا راست','پایین چپ','پایین راست'],binomial:['عدد بالا','عدد پایین'],paren:['عبارت'],bracket:['عبارت'],set:['عبارت'],norm:['عبارت'],
 vector:['عبارت'],hat:['عبارت'],bar:['عبارت'],bold:['عبارت'],blackboard:['عبارت'],calligraphic:['عبارت'],cases:['عبارت اول','شرط اول','عبارت دوم','شرط دوم'],
 sin:['عبارت'],cos:['عبارت'],tan:['عبارت'],ln:['عبارت'],exp:['عبارت'],max:['شرط','عبارت'],min:['شرط','عبارت'],argmax:['شرط','عبارت'],argmin:['شرط','عبارت']
};
const leaf=(v='')=>({type:'text',value:v});
const seq=(...children)=>({type:'seq',children:children.length?children:[leaf()]});
const node=(type)=>{if(!Object.hasOwn(defs,type))throw Error('ساختار نامعتبر');return {type,children:defs[type].map(()=>seq()),...(['matrix','cases'].includes(type)?{rows:2,cols:2}:{})}};
const clone=x=>JSON.parse(JSON.stringify(x));
const at=(tree,path)=>path.reduce((n,i)=>n.children[i],tree);
/* Shared insertion policy: explicit selections always win; postfix tools
 * bind to the preceding atom, prefix tools open a new template. */
const wrapIndex={nthroot:1,integral:2,sum:2,product:2,limit:2,log:1,max:1,min:1,argmax:1,argmin:1};
const postfix=new Set(['power','subscript','fraction','vector','hat','bar','bold','blackboard','calligraphic']);
function atomStart(value,end){
 const left=value.slice(0,end);if(!left)return end;
 const close={')':'(',']':'[','}':'{'};if(close[left.at(-1)]){
  const stack=[];for(let i=left.length-1;i>=0;i--){const c=left[i];if(close[c])stack.push(close[c]);else if('([{'.includes(c)){if(stack.pop()!==c)return end;if(!stack.length)return i}}return end;
 }
 const m=left.match(/(?:[0-9۰-۹٠-٩]+(?:[.٫][0-9۰-۹٠-٩]+)?|[\p{L}\p{N}]|[∞])$/u);return m?end-m[0].length:end;
}
const atStart=path=>Object.assign(path,{offset:0});
const emptySeq=n=>n.type==='seq'&&n.children.every(c=>c.type==='text'&&!c.value);
function firstLeaf(n,path){if(n.type==='text')return path;return firstLeaf(n.children[0],[...path,0])}
function landing(item,path,hasContent){
 const target=wrapIndex[item.type]??0;
 if(hasContent){const i=item.children.findIndex(emptySeq);if(i!==-1)return firstLeaf(item.children[i],[...path,i]);return null}
 return firstLeaf(item.children[0],[...path,0]);
}
function insert(tree,path,type,from,to,{implicit=true}={}){
 const n=at(tree,path);if(n.type!=='text'||!Object.hasOwn(defs,type))throw Error('Invalid insertion');
 const pp=path.slice(0,-1),parent=at(tree,pp),index=path.at(-1),len=n.value.length;
 let a=Math.min(len,Math.max(0,Math.min(from,to))),b=Math.min(len,Math.max(0,Math.max(from,to)));
 const item=node(type),target=wrapIndex[type]??0;
 if(a===b&&implicit&&postfix.has(type)){
  a=atomStart(n.value,b);
  // A cursor immediately after a structural atom binds to that entire atom.
  if(a===b&&b===0){let j=index-1;while(j>=0&&parent.children[j].type==='text'&&!parent.children[j].value)j--;
   if(j>=0&&Object.hasOwn(defs,parent.children[j].type)){
    item.children[target]=seq(leaf(),parent.children[j],leaf());parent.children.splice(j,index-j+1,item,n);
    return landing(item,[...pp,j],true)||atStart([...pp,j+1]);
   }
  }
 }
 const selected=n.value.slice(a,b),before=n.value.slice(0,a),after=n.value.slice(b);
 if(selected)item.children[target]=seq(leaf(selected));
 parent.children.splice(index,1,leaf(before),item,leaf(after));
 return landing(item,[...pp,index+1],!!selected)||atStart([...pp,index+2]);
}
function wrapNode(tree,path,type){
 const n=at(tree,path),parent=at(tree,path.slice(0,-1)),i=path.at(-1);if(parent.type!=='seq'||!Object.hasOwn(defs,n.type))throw Error('انتخاب معتبر نیست.');
 const item=node(type),target=wrapIndex[type]??0;item.children[target]=seq(leaf(),n,leaf());parent.children[i]=item;
 const next=landing(item,path,true);if(next)return next;
 if(parent.children[i+1]?.type!=='text')parent.children.splice(i+1,0,leaf());return atStart([...path.slice(0,-1),i+1]);
}
function unwrapNode(tree,path){
 const n=at(tree,path),parent=at(tree,path.slice(0,-1)),i=path.at(-1);
 if(parent.type!=='seq'||n.children.length!==1)throw Error('برای حذف این ساختار، ابتدا محتوای موردنظر را انتخاب کن.');
 parent.children.splice(i,1,...n.children[0].children);return [...path.slice(0,-1),i];
}
function resizeGrid(n,axis,delta){
 if(!['matrix','cases'].includes(n.type)||!['rows','cols'].includes(axis)||![1,-1].includes(delta)||n.type==='cases'&&axis==='cols')throw Error('تغییر اندازه معتبر نیست.');
 const rows=n.rows||2,cols=n.cols||2,nextRows=rows+(axis==='rows'?delta:0),nextCols=cols+(axis==='cols'?delta:0);
 if(nextRows<1||nextCols<1||nextRows>10||nextCols>10)throw Error('اندازهٔ جدول باید بین ۱ و ۱۰ باشد.');
 const empty=x=>x.type==='text'?!x.value.trim():x.type==='seq'&&x.children.every(empty);
 for(let r=0;r<rows;r++)for(let c=0;c<cols;c++)if((r>=nextRows||c>=nextCols)&&!empty(n.children[r*cols+c]))throw Error('قبل از حذف سطر یا ستون، خانه‌های آن را خالی کن.');
 const children=[];for(let r=0;r<nextRows;r++)for(let c=0;c<nextCols;c++)children.push(r<rows&&c<cols?n.children[r*cols+c]:seq());
 n.children=children;n.rows=nextRows;n.cols=nextCols;
}
function removeNode(tree,path){const p=at(tree,path.slice(0,-1));if(p.type!=='seq')throw Error('انتخاب معتبر نیست.');p.children.splice(path.at(-1),1,leaf());return path;}
function changeNode(tree,path,type){
 const old=at(tree,path),next=node(type);const same=[['derivative','partial','secondDerivative','secondPartial'],['root','nthroot'],['integral','indefinite'],['paren','bracket','absolute','norm','set']];
 if(!same.some(xs=>xs.includes(old.type)&&xs.includes(type)))throw Error('تبدیل این ساختار در دسترس نیست.');
 if(['root','nthroot'].includes(old.type))next.children[type==='root'?0:1]=old.children[old.type==='root'?0:1];
 else if(['integral','indefinite'].includes(old.type)){const a=old.type==='integral'?2:0,b=type==='integral'?2:0;next.children[b]=old.children[a];next.children[b+1]=old.children[a+1];if(old.type===type&&type==='integral'){next.children[0]=old.children[0];next.children[1]=old.children[1]}}
 else next.children=old.children;
 at(tree,path.slice(0,-1)).children[path.at(-1)]=next;
 return path;
}
const unicode=Object.fromEntries([...('α β γ δ ε ϵ ζ η θ ϑ ι κ λ μ ν ξ π ρ σ τ υ φ ϕ χ ψ ω Γ Δ Θ Λ Ξ Π Σ Υ Φ Ψ Ω').split(' ')].map((c,i)=>[c,'\\'+('alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi rho sigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega'.split(' ')[i])+' ']));
Object.assign(unicode,{'∞':'\\infty ','×':'\\times ','÷':'\\div ','⋅':'\\cdot ','·':'\\cdot ','≤':'\\leq ','≥':'\\geq ','≠':'\\neq ','≈':'\\approx ','≡':'\\equiv ','±':'\\pm ','∓':'\\mp ','→':'\\to ','←':'\\leftarrow ','↔':'\\leftrightarrow ','⇒':'\\Rightarrow ','⇔':'\\Leftrightarrow ','∈':'\\in ','∉':'\\notin ','⊂':'\\subset ','⊆':'\\subseteq ','⊃':'\\supset ','⊇':'\\supseteq ','∪':'\\cup ','∩':'\\cap ','∅':'\\emptyset ','∀':'\\forall ','∃':'\\exists ','¬':'\\neg ','∧':'\\land ','∨':'\\lor ','∂':'\\partial ','∇':'\\nabla ','∏':'\\prod ','∑':'\\sum ','∫':'\\int ','−':'-','%':'\\%','٪':'\\%','#':'\\#','ℝ':'\\mathbb{R}','ℕ':'\\mathbb{N}','ℤ':'\\mathbb{Z}','ℚ':'\\mathbb{Q}','ℂ':'\\mathbb{C}','…':'\\ldots ','⋯':'\\cdots '});
const sup='⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺',sub='₀₁₂₃₄₅₆₇₈₉₋₊',ascii='0123456789-+';
function plain(s){
 if(typeof s!=='string'||s.length>4096||/[\\{}$&\n\r\x00-\x1f]/.test(s))throw Error('در خانهٔ ساده از نمادها و عبارت معمولی استفاده کن.');
 s=s.replace(/[۰-۹٠-٩]/g,c=>String(c.charCodeAt(0)-(c.charCodeAt(0)>=1776?1776:1632))).replace(/<=|>=|!=|->|\+\-/g,m=>({'<=':'≤','>=':'≥','!=':'≠','->':'→','+-':'±'}[m]));
 let out='';for(let i=0;i<s.length;i++){
  const c=s[i],table=sup.includes(c)?sup:sub.includes(c)?sub:null;
  if(table){let v='';while(i<s.length&&table.includes(s[i]))v+=ascii[table.indexOf(s[i++])];i--;out+=(table===sup?'^':'_')+'{'+v+'}';}
  else out+=unicode[c]??c;
 }
 return out.replace(/(?<![a-zA-Z\\])(sin|cos|tan|cot|ln|log|exp)(?=\s*\()/g,'\\$1 ').replace(/([\^_])([+-]?\d+)/g,'$1{$2}');
}
function latex(n,strict=true,depth=0){
 if(depth>48)throw Error('ساختار بیش از حد عمیق است.');
 if(n.type==='text')return plain(n.value);if(n.type==='seq')return n.children.map(c=>latex(c,strict,depth+1)).join('');
 if(!Object.hasOwn(defs,n.type))throw Error('ساختار نامعتبر'); const grid=['matrix','cases'].includes(n.type),rows=n.rows||2,cols=n.cols||2; if(grid&&(!Number.isInteger(rows)||!Number.isInteger(cols)||rows<1||rows>10||cols<1||cols>10||n.type==='cases'&&cols!==2)||n.children.length!==(grid?rows*cols:defs[n.type].length))throw Error('ساختار نامعتبر');
 const a=n.children.map(c=>latex(c,strict,depth+1));if(strict&&a.some(v=>!v.trim()))throw Error('همهٔ خانه‌های فرمول را تکمیل کن.');
 const g=i=>'{'+(a[i]||'')+'}',pair=(l,r)=>'\\left'+l+a[0]+'\\right'+r;
 switch(n.type){
 case'fraction':return '\\frac'+g(0)+g(1);case'power':return g(0)+'^'+g(1);case'root':return '\\sqrt'+g(0);case'nthroot':if(strict&&a[0].includes(']'))throw Error('درجهٔ ریشه را بررسی کن.');return '\\sqrt['+a[0]+']'+g(1);
 case'subscript':return g(0)+'_'+g(1);case'integral':return '\\int_'+g(0)+'^'+g(1)+' '+g(2)+'\\,d'+g(3);case'indefinite':return '\\int '+g(0)+'\\,d'+g(1);
 case'sum':case'product':return (n.type==='sum'?'\\sum':'\\prod')+'_'+g(0)+'^'+g(1)+' '+g(2);
 case'limit':return '\\lim_{'+a[0]+'\\to '+a[1]+'} '+g(2);
 case'derivative':case'partial':case'secondDerivative':case'secondPartial':{const d=n.type.toLowerCase().includes('partial')?'\\partial ':'d',order=n.type.startsWith('second')?'^2':'';return '\\frac{'+d+order+'}{'+d+g(1)+order+'}'+g(0)}
 case'log':return '\\log_'+g(0)+'\\left('+a[1]+'\\right)';case'absolute':return pair('|','|');case'paren':return pair('(',')');case'bracket':return pair('[',']');case'set':return pair('\\{','\\}');case'norm':return pair('\\lVert ','\\rVert');
 case'matrix':case'cases':{const env=n.type==='matrix'?'pmatrix':'cases';const lines=[];for(let r=0;r<rows;r++)lines.push(a.slice(r*cols,(r+1)*cols).join('&'));return '\\begin{'+env+'}'+lines.join('\\\\')+'\\end{'+env+'}'}
 case'binomial':return '\\binom'+g(0)+g(1);case'vector':return '\\vec'+g(0);case'hat':return '\\hat'+g(0);case'bar':return '\\bar'+g(0);case'bold':return '\\mathbf'+g(0);case'blackboard':return '\\mathbb'+g(0);case'calligraphic':return '\\mathcal'+g(0);
 case'sin':case'cos':case'tan':case'ln':case'exp':return '\\'+n.type+'\\left('+a[0]+'\\right)';
 case'max':case'min':case'argmax':case'argmin':return (n.type.startsWith('arg')?'\\operatorname{arg '+n.type.slice(3)+'}':'\\'+n.type)+'_'+g(0)+' '+g(1);
 }
}
/* Parse only a conservative visual subset. A round-trip equality check is
 * mandatory; unfamiliar TeX stays in the optional source editor. */
function parseStructured(source){
 if(typeof source!=='string'||source.length>4096||!source.trim())throw Error('سورس قابل تبدیل نیست.');
 let i=0;const reverse=Object.entries(unicode).filter(([c,t])=>t.startsWith('\\')).sort((a,b)=>b[1].length-a[1].length);
 const starts=t=>source.startsWith(t,i),take=t=>{if(!starts(t))throw Error('ساختار پشتیبانی نشده.');i+=t.length};
 const args={'\\frac':'fraction','\\binom':'binomial','\\vec':'vector','\\hat':'hat','\\bar':'bar','\\mathbf':'bold','\\mathbb':'blackboard','\\mathcal':'calligraphic'};
 function group(depth){take('{');const n=sequence('}',depth+1);take('}');return n}
 function sequence(stop='',depth=0){
  if(depth>40)throw Error('ساختار بیش از حد عمیق است.');
  const out=[];let text='';const flush=()=>{out.push(leaf(text));text=''};const add=n=>{flush();out.push(n)};
  while(i<source.length&&(!stop||!starts(stop))){
   let matched=false;
   for(const [command,type] of Object.entries(args)){if(starts(command+'{')){take(command);const n=node(type);n.children=n.children.map(()=>group(depth));add(n);matched=true;break}}if(matched)continue;
   if(starts('\\sqrt{')||starts('\\sqrt[')){take('\\sqrt');const nth=starts('['),n=node(nth?'nthroot':'root');if(nth){take('[');n.children[0]=sequence(']',depth+1);take(']')}n.children[nth?1:0]=group(depth);add(n);continue}
   const delims=[['\\left(','\\right)','paren'],['\\left[','\\right]','bracket'],['\\left|','\\right|','absolute'],['\\left\\{','\\right\\}','set'],['\\left\\lVert ','\\right\\rVert','norm']];
   const pair=delims.find(d=>starts(d[0]));if(pair){take(pair[0]);const n=node(pair[2]);n.children[0]=sequence(pair[1],depth+1);take(pair[1]);add(n);continue}
   const fn=['sin','cos','tan','ln','exp'].find(k=>starts('\\'+k+'\\left('));if(fn){take('\\'+fn+'\\left(');const n=node(fn);n.children[0]=sequence('\\right)',depth+1);take('\\right)');add(n);continue}
   if(starts('{')){const base=group(depth);if(!starts('^')&&!starts('_'))throw Error('گروه مستقل پشتیبانی نشده.');const type=source[i++]==='^'?'power':'subscript';const n=node(type);n.children=[base,group(depth)];add(n);continue}
   if(starts('^{')||starts('_{')){const sign=source[i++];take('{');const m=source.slice(i).match(/^[+-]?\d+\}/);if(!m)throw Error('توان تصویری پشتیبانی نشده.');text+=sign+m[0].slice(0,-1);i+=m[0].length;continue}
   if(starts('\\')){const pair=reverse.find(([c,t])=>starts(t));if(!pair)throw Error('دستور تصویری پشتیبانی نشده.');text+=pair[0];i+=pair[1].length;continue}
   if('}$&'.includes(source[i]))throw Error('ساختار پشتیبانی نشده.');text+=source[i++];
  }
  flush();return seq(...out);
 }
 const t=sequence();if(i!==source.length||latex(t)!==source)throw Error('تبدیل بدون تغییر سورس ممکن نیست.');return t;
}
/* Conservative paste: explicit grouped fractions and named roots only.
 * Ambiguous linear divisions are deliberately retained as ordinary text. */
function parseLinear(source,depth=0){
 if(typeof source!=='string'||source.length>4096||depth>20)return null;
 const s=source.trim();if(!s)return null;
 const enclosed=x=>{if(x[0]!=='('||x.at(-1)!==')')return false;let d=0;for(let i=0;i<x.length;i++){if(x[i]==='(')d++;else if(x[i]===')')d--;if(d<0||d===0&&i<x.length-1)return false}return d===0};
 const child=x=>parseLinear(x,depth+1)||seq(leaf(x));
 if(s.startsWith('sqrt')&&enclosed(s.slice(4))){const n=node('root');n.children[0]=child(s.slice(5,-1));return seq(leaf(),n,leaf())}
 let d=0,slash=[];for(let i=0;i<s.length;i++){if(s[i]==='(')d++;else if(s[i]===')')d--;else if(s[i]==='/'&&d===0)slash.push(i);if(d<0)return null}if(d!==0)return null;
 const atom=x=>/^(?:[A-Za-zα-ωΑ-Ω]|[0-9۰-۹٠-٩]+(?:\.[0-9۰-۹٠-٩]+)?)$/.test(x);
 if(slash.length===1){let a=s.slice(0,slash[0]).trim(),b=s.slice(slash[0]+1).trim();if((enclosed(a)||atom(a))&&(enclosed(b)||atom(b))){const n=node('fraction');n.children=[child(enclosed(a)?a.slice(1,-1):a),child(enclosed(b)?b.slice(1,-1):b)];return seq(leaf(),n,leaf())}}
 return null;
}
const api={defs,leaf,seq,node,clone,at,insert,wrapNode,unwrapNode,resizeGrid,removeNode,changeNode,latex,plain,unicode,parseStructured,parseLinear,atomStart,postfix};if(typeof module!=='undefined')module.exports=api;else root.LTXStructure=api;
})(globalThis);
