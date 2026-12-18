"""Beginner-friendly structured message compiler; no HTML, storage or network."""
import re, unicodedata
from scientific_core import Invalid, compile_delivery
from scientific_core.model import _check_source, parse_math, MAX, MAX_BLOCKS, CONTROL, _group_arg
from scientific_core.render import render_or_source
from scientific_core.rich_text import STYLES, valid_url, direction

TEMPLATES={
 'expression': [('expr','عبارت','x + 2 = 5')],
 'fraction': [('top','صورت','1'),('bottom','مخرج','2')],
 'power': [('base','پایه','x'),('exponent','توان','2')],
 'root': [('expr','زیر رادیکال','x + 1')],
 'nthroot': [('index','درجهٔ ریشه','3'),('expr','زیر رادیکال','8')],
 'subscript': [('base','پایه','a'),('index','اندیس','1')],
 'integral': [('lower','کران پایین','0'),('upper','کران بالا','1'),('expr','تابع','x^2'),('var','متغیر','x')],
 'sum': [('index','از','i=1'),('upper','تا','n'),('expr','عبارت','i')],
 'limit': [('var','متغیر','x'),('target','به سمت','0'),('expr','عبارت','sin(x)/x')],
 'derivative': [('expr','تابع','x^2'),('var','متغیر','x')],
 'partial': [('expr','تابع','f'),('var','متغیر','x')],
 'log': [('base','پایه','2'),('expr','عبارت','8')],
 'absolute': [('expr','عبارت','x - 2')],
 'matrix': [('a','بالا چپ','1'),('b','بالا راست','0'),('c','پایین چپ','0'),('d','پایین راست','1')],
 'binomial': [('n','عدد بالا','n'),('k','عدد پایین','k')],
 'raw': [('expr','LaTeX','\\frac{1}{2}')],
}
LABELS={'expression':'عبارت ساده','fraction':'کسر','power':'توان','root':'ریشه','nthroot':'ریشهٔ nام','subscript':'اندیس','integral':'انتگرال معین','sum':'مجموع','limit':'حد','derivative':'مشتق','partial':'مشتق جزئی','log':'لگاریتم','absolute':'قدر مطلق','matrix':'ماتریس ۲×۲','binomial':'ترکیب','raw':'LaTeX'}
SYMBOLS={'π':r'\pi ','α':r'\alpha ','β':r'\beta ','γ':r'\gamma ','δ':r'\delta ','θ':r'\theta ','λ':r'\lambda ','μ':r'\mu ','σ':r'\sigma ','φ':r'\phi ','ω':r'\omega ','Δ':r'\Delta ','Σ':r'\Sigma ','∞':r'\infty ','×':r'\times ','÷':r'\div ','·':r'\cdot ','≤':r'\leq ','≥':r'\geq ','≠':r'\neq ','≈':r'\approx ','±':r'\pm ','→':r'\rightarrow ','∈':r'\in ','∉':r'\notin ','∪':r'\cup ','∩':r'\cap ','∅':r'\emptyset ','∀':r'\forall ','∃':r'\exists ','−':'-','٪':r'\%','%':r'\%'}
DIGITS=str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩','01234567890123456789')
SUP=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺','0123456789-+')
SUB=str.maketrans('₀₁₂₃₄₅₆₇₈₉₋₊','0123456789-+')

def simple(value):
    if not isinstance(value,str) or not value.strip() or len(value)>512: raise Invalid('همهٔ خانه‌های فرمول را پر کن.')
    value=value.strip().translate(DIGITS)
    # Plain fields are not a TeX escape hatch. Literal parentheses are allowed.
    if any(c in value for c in '\\{}$&\r\n') or any(ord(c)<32 for c in value): raise Invalid('در خانه‌های ساده از نمادها و عبارت معمولی استفاده کن؛ برای LaTeX حالت تخصصی را بزن.')
    if re.search(r'[\^_]\s*[-+]\s*\d',value): raise Invalid('توان یا اندیس منفی را با ابزار آماده وارد کن.')
    # Group common multi-digit or parenthesized scripts to avoid ambiguous output.
    value=re.sub(r'([\^_])\s*\(([^()]+)\)',r'\1{\2}',value)
    value=re.sub(r'([\^_])\s*(\d+)',r'\1{\2}',value)
    value=re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+',lambda m:'^{'+m[0].translate(SUP)+'}',value)
    value=re.sub(r'[₀₁₂₃₄₅₆₇₈₉₋₊]+',lambda m:'_{'+m[0].translate(SUB)+'}',value)
    # No implicit rewrite of a slash; use the fraction builder for a stacked fraction.
    if '√' in value: raise Invalid('برای رادیکال از دکمهٔ «ریشه» استفاده کن.')
    value=''.join(SYMBOLS.get(c,c) for c in value)
    value=re.sub(r'(?<![A-Za-z\\])(sin|cos|tan|cot|log|ln|exp)(?=\s*\()',lambda m:'\\'+m[0]+' ',value)
    return value


# Visual editors may serialize single-token TeX arguments without braces.
# Normalize ONLY the safe, unambiguous fraction/binomial subset before the
# existing strict compiler. The client's source and draft are not changed.
_SHORT_BINARY=frozenset(('frac','dfrac','tfrac','binom','dbinom','tbinom'))
_SHORT_SYMBOLS=frozenset(('alpha','beta','gamma','delta','epsilon','varepsilon','zeta','eta','theta','vartheta','iota','kappa','lambda','mu','nu','xi','pi','varpi','rho','varrho','sigma','varsigma','tau','upsilon','phi','varphi','chi','psi','omega','Gamma','Delta','Theta','Lambda','Xi','Pi','Sigma','Upsilon','Phi','Psi','Omega','infty'))
_TEXT_CONTROLS=frozenset(('text','textrm','textbf','textit','operatorname','operatorname*'))

def normalize_short_math_args(expr):
    edits=[]; i=0
    while i<len(expr):
        if expr[i]!='\\':i+=1;continue
        match=CONTROL.match(expr,i)
        if not match:i+=1;continue
        name=match[0][1:];i=match.end()
        if name in _TEXT_CONTROLS:
            # Never rewrite the content of a text/operator label.
            j=i+1 if name=='operatorname' and expr[i:i+1]=='*' else i
            group=_group_arg(expr,j)
            if group:i=group[1]
            continue
        if name not in _SHORT_BINARY:continue
        j=i;pending=[]
        for _ in range(2):
            while j<len(expr) and expr[j].isspace():j+=1
            if j>=len(expr):break
            if expr[j]=='{':
                group=_group_arg(expr,j)
                if not group or not group[2].strip():break
                j=group[1];continue
            end=j+1
            if expr[j]=='\\':
                token=CONTROL.match(expr,j)
                if not token or token[0][1:] not in _SHORT_SYMBOLS:break
                end=token.end()
            elif not (expr[j].isascii() and expr[j].isalnum()):break
            pending.append((j,end));j=end
        else:edits.extend(pending)
    # All edits concern individual atoms, never overlapping braced groups.
    for a,b in sorted(set(edits),reverse=True):expr=expr[:a]+'{'+expr[a:b]+'}'+expr[b:]
    return expr

def formula(kind,fields):
    if kind not in TEMPLATES or not isinstance(fields,dict) or set(fields)!={f[0] for f in TEMPLATES[kind]}: raise Invalid('نوع فرمول معتبر نیست.')
    if kind=='raw':
        x=fields['expr']; _check_source(x)
        if len(x)>4096 or '$' in x: raise Invalid('فقط خود فرمول LaTeX را بدون علامت دلار بنویس.')
        return normalize_short_math_args(x.strip())
    f={k:simple(v) for k,v in fields.items()}; g=lambda k:'{'+f[k]+'}'
    if kind=='expression':return f['expr']
    if kind=='fraction':return r'\frac'+g('top')+g('bottom')
    if kind=='power':return g('base')+'^'+g('exponent')
    if kind=='root':return r'\sqrt'+g('expr')
    if kind=='nthroot':return r'\sqrt['+f['index']+']'+g('expr')
    if kind=='subscript':return g('base')+'_'+g('index')
    if kind in ('integral','derivative','partial','limit') and not re.fullmatch(r'[A-Za-z]|\\[A-Za-z]+\s*',f['var']):raise Invalid('متغیر باید یک حرف باشد، مانند x یا θ.')
    if kind=='integral':return r'\int_'+g('lower')+'^'+g('upper')+' '+f['expr']+r'\,d'+g('var')
    if kind=='sum':return r'\sum_'+g('index')+'^'+g('upper')+' '+f['expr']
    if kind=='limit':return r'\lim_{'+f['var']+r'\to '+f['target']+'} '+f['expr']
    if kind=='derivative':return r'\frac{d}{d'+f['var']+'}'+g('expr')
    if kind=='partial':return r'\frac{\partial}{\partial '+f['var']+'}'+g('expr')
    if kind=='log':return r'\log_'+g('base')+r'\left('+f['expr']+r'\right)'
    if kind=='absolute':return r'\left|'+f['expr']+r'\right|'
    if kind=='matrix':return r'\begin{pmatrix}'+f['a']+'&'+f['b']+r'\\'+f['c']+'&'+f['d']+r'\end{pmatrix}'
    if kind=='binomial':return r'\binom'+g('n')+g('k')
    raise Invalid('فرمول نامعتبر است.')

# Same aggregate local-preview source budget as scientific_core.delivery.
# This limits only optional MathML generation, not the native message payload.
LOCAL_PREVIEW_BUDGET=4096

class PreviewBudget:
    def __init__(self):self.remaining=LOCAL_PREVIEW_BUDGET
    def render(self,expr):
        if len(expr)>self.remaining:
            return {'kind':'source','source':expr,'reason':'Local preview resource budget exceeded.'}
        self.remaining-=len(expr)
        return render_or_source(expr,extended=True)

def raw_message(source, *, preview_budget=None):
    budget=PreviewBudget() if preview_budget is None else preview_budget
    d=compile_delivery(source)
    if d.transformations:raise Invalid('این نسخه از تبدیل خودکار فرمول پشتیبانی نمی‌کند؛ دستورهای ماکرو، ارجاع و boxed را حذف کن.')
    local=[budget.render(expr) for _,expr in d.resolved_formulas]
    return {'payload':d.payload,'local_preview':local}

def compose(data, *, preview_budget=None):
    budget=PreviewBudget() if preview_budget is None else preview_budget
    if not isinstance(data,dict):raise Invalid('پیام نامعتبر است.')
    if set(data)=={'source'}:return raw_message(data['source'],preview_budget=budget)
    if set(data)!={'parts'} or not isinstance(data['parts'],list) or not 1<=len(data['parts'])<=100:raise Invalid('حداکثر ۱۰۰ بخش در هر پیام مجاز است.')
    blocks=[]; paragraph=[]; local=[]; total=0; formula_count=0
    def flush():
        if paragraph and any(not isinstance(p,str) or p.strip() for p in paragraph):
            blocks.append({'type':'paragraph','text':paragraph[0] if len(paragraph)==1 else list(paragraph)})
        paragraph.clear()
    for p in data['parts']:
        if not isinstance(p,dict):raise Invalid('بخش پیام نامعتبر است.')
        if p.get('type')=='text':
            if set(p)!={'type','text','style','url','new_line'} or type(p['new_line']) is not bool:raise Invalid('بخش متن نامعتبر است.')
            text=p['text'];_check_source(text); total+=len(text)
            style=p['style']; url=p['url']
            if not isinstance(style,str) or style not in ('plain','url',*STYLES) or not isinstance(url,str):raise Invalid('قالب متن نامعتبر است.')
            if style=='url' and not valid_url(url):raise Invalid('آدرس کامل لینک با https:// یا http:// شروع شود.')
            if style!='url' and url:raise Invalid('لینک نامعتبر است.')
            if p['new_line']:flush()
            for i,line in enumerate(text.replace('\r\n','\n').replace('\r','\n').split('\n')):
                if i:flush()
                if not line:continue
                obj=line if style=='plain' else {'type':'url' if style=='url' else STYLES[style],'text':line}
                if style=='url':obj['url']=url
                paragraph.append(obj)
        elif p.get('type')=='math':
            if set(p)!={'type','kind','fields','display'} or type(p['display']) is not bool or not isinstance(p['kind'],str):raise Invalid('بخش فرمول نامعتبر است.')
            formula_count+=1
            if formula_count>64:raise Invalid('حداکثر ۶۴ فرمول در هر پیام مجاز است.')
            expr=''
            try:
                expr=formula(p['kind'],p['fields']);total+=len(expr)
                if len(expr)>4096:raise Invalid('فرمول بیش از حد طولانی است.',code='formula_limit')
                d=compile_delivery('$$'+expr+'$$')
            except Invalid as e:
                # Include only fixed error metadata, not message content.
                detail=''
                if e.code=='missing_argument' and type(e.start) is int:
                    token=CONTROL.match(expr,max(0,e.start-2))
                    if token and token[0][1:] in ('frac','dfrac','tfrac','binom','dbinom','tbinom','boxed','text','operatorname','label','ref','eqref'):
                        detail=' ('+token[0]+')'
                raise Invalid(f'فرمول {formula_count}{detail} [{e.code}]: {e}',code=e.code,start=e.start,end=e.end) from None
            if d.transformations or len(d.payload['blocks'])!=1 or d.payload['blocks'][0]['type']!='mathematical_expression':raise Invalid('این فرمول نیازمند تبدیل پشتیبانی‌نشده است.')
            obj=d.payload['blocks'][0]; local.append(budget.render(obj['expression']))
            if p['display']:flush();blocks.append(obj)
            else:paragraph.append(obj)
        else:raise Invalid('نوع بخش نامعتبر است.')
        if total>MAX or len(blocks)>MAX_BLOCKS:raise Invalid('پیام بیش از حد طولانی است.')
    flush()
    if not blocks:raise Invalid('ابتدا متن یا فرمولی بنویس.')
    if len(blocks)>MAX_BLOCKS:raise Invalid('تعداد خطوط پیام بیش از حد است.')
    return {'payload':{'blocks':blocks,'is_rtl':direction(blocks)},'local_preview':local}
