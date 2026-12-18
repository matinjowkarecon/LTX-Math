"""Opt-in native Rich Message document syntax. Existing inputs are unchanged.
Every fragment uses the existing compiler; unsupported content fails explicitly.
"""
import re, unicodedata
from message import compose as base_compose, raw_message, PreviewBudget
from scientific_core import Invalid
from scientific_core.model import _check_source
from telegram_delivery import checked
HEADER='!ltxdoc\n'
EXAMPLE='''!ltxdoc
::heading 2 Derivative
For $f(x)=x^2$:
::proof Calculation
$$\\frac{d}{dx}x^2=2x$$
::end
::list ordered
Choose a function.
Differentiate with respect to $x$.
::end
::table
$x$ | $f(x)$
1 | 1
2 | 4
::end
::quote
Check the derivative at $x=1$.
::end'''

def structured(source):
    _check_source(source)
    if not source.startswith(HEADER):return raw_message(source)
    lines=source[len(HEADER):].splitlines();blocks=[];local=[];pending=[];i=0;budget=PreviewBudget()
    def fail(message,line):raise Invalid(f'Rich document, line {line}: {message}')
    def fragment(s,line):
        try:d=raw_message(s,preview_budget=budget)
        except Invalid as e:fail(str(e),line)
        local.extend(d['local_preview']);return d['payload']['blocks']
    def inline(s,line):
        b=fragment(s,line)
        if len(b)!=1 or b[0]['type']!='paragraph':fail('Expected one inline paragraph.',line)
        return b[0]['text']
    def flush():
        if any(x.strip() for x in pending):blocks.extend(fragment('\n'.join(pending),i-len(pending)+2))
        pending.clear()
    while i<len(lines):
        line=lines[i];n=i+2
        if not line.startswith('::'):
            pending.append(line);i+=1;continue
        flush();i+=1
        m=re.fullmatch(r'::heading ([1-6]) (.+)',line)
        if m:
            blocks.append({'type':'heading','size':int(m[1]),'text':inline(m[2],n)});continue
        if line=='::divider':blocks.append({'type':'divider'});continue
        mode,_,arg=line[2:].partition(' ')
        if not ((mode=='proof' and arg.strip()) or (mode in ('quote','table') and not arg) or (mode=='list' and arg in ('ordered','bullet'))):fail('Unknown or malformed directive.',n)
        start=i;body=[]
        while i<len(lines) and lines[i]!='::end':
            if lines[i].startswith('::'):fail('Nested directives are not supported.',i+2)
            body.append(lines[i]);i+=1
        if i>=len(lines):fail('Missing ::end.',n)
        i+=1
        if not body or not any(x.strip() for x in body):fail('Empty block.',n)
        if mode=='proof':
            summary=inline(arg,n);children=fragment('\n'.join(body),start+2)
            blocks.append({'type':'details','summary':summary,'blocks':children})
        elif mode=='quote':blocks.append({'type':'blockquote','blocks':fragment('\n'.join(body),start+2)})
        elif mode=='list':
            if len(body)>50 or any(not x.strip() for x in body):fail('List requires 1–50 nonempty lines.',n)
            items=[]
            for k,row in enumerate(body):
                item={'blocks':fragment(row,start+k+2)}
                if arg=='ordered':item.update({'type':'1','value':k+1})
                items.append(item)
            blocks.append({'type':'list','items':items})
        else:
            cells=[];width=None
            if len(body)>30:fail('Table supports at most 30 rows.',n)
            for k,row in enumerate(body):
                columns=row.split(' | ')
                if width is None:width=len(columns)
                if not 1<=len(columns)<=10 or len(columns)!=width or any(not x.strip() for x in columns):fail('Table requires 1–10 nonempty columns per row, separated by space | space.',start+k+2)
                cells.append([{'text':inline(x,start+k+2),**({'is_header':True} if k==0 else {})} for x in columns])
            blocks.append({'type':'table','cells':cells,'is_bordered':True})
    flush()
    def texts(x):
        if isinstance(x,str):yield x
        elif isinstance(x,list):
            for y in x:yield from texts(y)
        elif isinstance(x,dict):
            for key in ('text','summary','blocks','items','cells'):
                if key in x:yield from texts(x[key])
    rtl=False
    for c in ''.join(texts(blocks)):
        direction=unicodedata.bidirectional(c)
        if direction in ('L','R','AL'):rtl=direction!='L';break
    return checked({'payload':{'blocks':blocks,'is_rtl':rtl},'local_preview':local})

def compile_message(data):
    if isinstance(data,dict) and set(data)=={'source'} and isinstance(data['source'],str) and data['source'].startswith(HEADER):return structured(data['source'])
    return base_compose(data)
