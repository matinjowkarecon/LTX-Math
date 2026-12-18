"""Scoped document features for the r2 profile. No TeX execution or persistence.
A leading, one-line newcommand preamble defines grouped substitution macros.
Numbering covers only explicitly labelled display formulas, not TeX counters.
"""
from dataclasses import dataclass
from bisect import bisect_right
import re
from .model import Invalid, Node, Document, parse_document, parse_math, _group_arg, CONTROL, MAX, IDENT, _check_source, MAX_BLOCKS
from .dependencies import Macro, MacroRegistry
from .rich_text import HEADER, parse_parts, direction

PROFILE = 'document-subset-1.1'
META = frozenset('newcommand renewcommand providecommand label ref eqref tag notag nonumber'.split())
TEXT_CONTEXT = frozenset('text textrm textbf textit operatorname mathop color textcolor hspace kern'.split())
NUMBERED_ENV = frozenset('equation equation* align align* gather gather* multline multline*'.split())

@dataclass(frozen=True)
class Edit:
    start:int
    end:int
    code:str
    original:str
    output:str

@dataclass(frozen=True)
class PreparedDocument:
    document:Document
    formulas:tuple # (node index, resolved expression)
    edits:tuple
    labels:tuple # (name, number)
    macro_names:tuple


def walk(node):
    yield node
    for child in node.children: yield from walk(child)


def _fail(code, msg, n=None):
    raise Invalid(msg, code=code, start=n.start if n else None, end=n.end if n else None)


def _preamble(source):
    """Only explicit declarations at beginning, one per LF/CRLF line."""
    _check_source(source)
    defs=[]; nodes=[]; pos=0
    while source.startswith(r'\newcommand',pos):
        end=source.find('\n',pos)
        if end<0: end=len(source)
        else: end+=1
        line=source[pos:end].rstrip('\r\n'); start=len(r'\newcommand')
        name=_group_arg(line,start)
        if not name or not re.fullmatch(r'\\[A-Za-z]{1,32}',name[2]):
            raise Invalid('تعریف ماکرو نامعتبر است.',code='macro_declaration',start=pos,end=end)
        j=name[1]
        while j<len(line) and line[j].isspace(): j+=1
        arity=0
        if j<len(line) and line[j]=='[':
            m=re.match(r'\[([0-9])\]',line[j:])
            if not m: raise Invalid('فقط تعداد آرگومان ۰ تا ۹ پشتیبانی می‌شود.',code='macro_arity',start=pos,end=end)
            arity=int(m[1]); j+=m.end()
        body=_group_arg(line,j)
        if not body or line[body[1]:].strip(): raise Invalid('بدنهٔ ماکرو یا انتهای خط نامعتبر است.',code='macro_declaration',start=pos,end=end)
        defs.append(Macro(name[2][1:],body[2],arity)); nodes.append(Node('macro_definition',pos,end,source[pos:end])); pos=end
        if len(defs)>128: raise Invalid('تعداد ماکرو بیش از ۱۲۸ است.',code='macro_limit',start=0,end=pos)
    # Never silently emit apparent declarations in the middle of prose.
    if re.search(r'(?m)^[ \t]*\\(?:newcommand|renewcommand|providecommand)\b',source[pos:]):
        raise Invalid('تعریف ماکرو فقط در ابتدای سند، هر تعریف در یک خط، پشتیبانی می‌شود.',code='macro_position')
    names=tuple(m.name for m in defs)
    try: registry=MacroRegistry(defs)
    except Invalid as e: raise Invalid(str(e),code='macro_definition',start=0,end=pos) from None
    graph={}
    for m in defs:
        # Document metadata must not be introduced by expansion. Text macro
        # arguments are not TeX-equivalent under grouped substitution.
        root=parse_math(re.sub(r'#[1-9]','x',m.body),known_macros=names)
        graph[m.name]={t.value for t in walk(root) if t.kind=='command' and t.value in names}
        if any(t.kind=='command' and t.value in META|TEXT_CONTEXT for t in walk(root)):
            raise Invalid('ماکروهای این پروفایل فقط برای عبارت ریاضی هستند.',code='macro_context',start=0,end=pos)
    visiting=set();visited=set()
    def visit(name):
        if name in visiting: raise Invalid('وابستگی چرخه‌ای ماکرو.',code='macro_cycle',start=0,end=pos)
        if name in visited:return
        visiting.add(name)
        for dep in sorted(graph[name]):visit(dep)
        visiting.remove(name);visited.add(name)
    for name in names:visit(name)
    return registry,names,tuple(nodes),pos


def _context_checks(root,expr,names,node):
    tokens=list(walk(root)); by_start={t.start:t for t in tokens if t.kind=='command'}
    # Forbid macro/reference substitution inside text-like or literal first arguments, and inside
    # the literal array column specification. This deliberately prefers rejection.
    sensitive=set(names)|META
    positions=sorted(p for p,x in by_start.items() if x.value in sensitive)
    for t in by_start.values():
        if t.value not in TEXT_CONTEXT: continue
        arg=_group_arg(expr,t.end)
        if arg and (k:=bisect_right(positions,arg[0]))<len(positions) and positions[k]<arg[1]:
            _fail('scientific_context','تبدیل ماکرو یا ارجاع داخل متن پشتیبانی نمی‌شود.',node)
    for t in tokens:
        if t.kind=='environment' and t.value=='array':
            # Parse environment's opening argument and literal column spec.
            m=CONTROL.match(expr,t.start); arg=_group_arg(expr,m.end()) if m else None
            spec=_group_arg(expr,arg[1]) if arg else None
            if not spec or not re.fullmatch(r'[lcr| ]+',spec[2]): _fail('array_spec','ساختار ستون‌های array پشتیبانی نمی‌شود.',node)
    return tokens


def prepare_document(source):
    registry,names,prefix,pos=_preamble(source)
    doc=parse_document(source,known_macros=names,prefix=prefix,start_at=pos)
    edits=[Edit(n.start,n.end,'macro-declaration',n.value,'') for n in prefix]
    labels={}; formula_labels={}; parsed=[]
    for i,n in enumerate(doc.nodes):
        if n.kind not in ('inline','display'): continue
        root=n.children[0]; tokens=_context_checks(root,n.value,names,n)
        for t in tokens:
            if t.kind!='command' or t.value not in META: continue
            if t.value not in ('label','ref','eqref'): _fail('unsupported_document_command','دستور ساختاری هنوز در این پروفایل پشتیبانی نمی‌شود.',n)
            a=_group_arg(n.value,t.end)
            if not a or not IDENT.fullmatch(a[2]): _fail('invalid_reference','شناسهٔ ارجاع نامعتبر است.',n)
            if t.value=='label':
                if n.kind!='display' or t not in root.children or not n.value[:t.start].strip() or n.value[a[1]:].strip() or i in formula_labels:
                    _fail('label_position','برچسب باید در انتهای فرمول مستقل و در سطح اصلی باشد.',n)
                if any(x.kind=='environment' and x.value in NUMBERED_ENV for x in tokens): _fail('numbering_profile','شماره‌گذاری محیط TeX در این پروفایل فعال نیست.',n)
                if a[2] in labels: _fail('duplicate_label','برچسب تکراری است.',n)
                labels[a[2]]=len(labels)+1; formula_labels[i]=a[2]
        parsed.append((i,n,tokens))
    formulas=[]; total=sum(len(n.value) for n in doc.nodes if n.kind=='text')
    for i,n,tokens in parsed:
        expr=n.value; replacements=[]
        for t in tokens:
            if t.kind!='command' or t.value not in ('label','ref','eqref'): continue
            a=_group_arg(expr,t.end); label=a[2]
            if label not in labels: _fail('unresolved_reference','ارجاع بدون برچسب معتبر است.',n)
            number=str(labels[label]); value='' if t.value=='label' else ('{('+number+')}' if t.value=='eqref' else '{'+number+'}')
            replacements.append((t.start,a[1],value))
        if replacements:
            # Non-overlapping because identifiers are restricted literal names.
            for a,b,value in sorted(replacements,reverse=True): expr=expr[:a]+value+expr[b:]
            if i in formula_labels: expr=expr.rstrip()+r'\quad ('+str(labels[formula_labels[i]])+')'
            edits.append(Edit(n.start,n.end,'reference-resolution',n.value,expr))
        if names:
            # Check macro expansion even if a body contains an invalid reference
            # introduced through a user argument. Do not expand document meta.
            try: expanded=registry.expand(expr)
            except Invalid as e: raise Invalid(str(e),code='macro_expansion',start=n.start,end=n.end) from None
            if expanded!=expr:
                # Recheck output context: arguments may introduce text commands.
                check=parse_math(expanded)
                _context_checks(check,expanded,(),n)
                if any(t.kind=='command' and t.value in META for t in walk(check)): _fail('macro_metadata','تبدیل ماکرو شامل دستور ساختاری پشتیبانی‌نشده است.',n)
                edits.append(Edit(n.start,n.end,'macro-expansion',expr,expanded)); expr=expanded
        if expr!=n.value: parse_math(expr)
        total+=len(expr)
        if total>MAX: _fail('expanded_document_limit','طول فرمول‌های آماده‌شده بیش از حد است.',n)
        formulas.append((i,expr.strip()))
    if total>MAX: raise Invalid('طول محتوای آماده‌شده بیش از حد است.',code='expanded_document_limit')
    if len(edits)>256: raise Invalid('تعداد تغییرات سازگاری بیش از ۲۵۶ است.',code='transformation_limit')
    return PreparedDocument(doc,tuple(formulas),tuple(edits),tuple(labels.items()),names)


# Shared native-payload construction: one source of truth for analysis and delivery.
def compatible_math(expr):
    """Remove unsupported boxed decoration without changing mathematical content.

    Only rewrite a literal TeX control word with a balanced braced argument.
    Preserve the original source in Store; other commands remain untouched.
    """
    # An iterative scan keeps deeply nested user input bounded by MAX.
    tokens=[]; i=0; stack=[]; groups={}
    control=re.compile(r'\\(?:[A-Za-z]+|.)',re.S)
    while i<len(expr):
        if expr[i]=='\\':
            m=control.match(expr,i)
            if m: i+=len(m[0]); continue
        if expr[i]=='{': stack.append(i)
        elif expr[i]=='}' and stack: groups[stack.pop()]=i
        i+=1
    i=0
    while i<len(expr):
        if expr[i]=='\\':
            m=control.match(expr,i)
            if m:
                token=m[0]; end=i+len(token)
                if token==r'\boxed':
                    j=end
                    while j<len(expr) and expr[j].isspace(): j+=1
                    if j not in groups: raise Invalid('دستور \\boxed باید یک آرگومان داخل آکولاد داشته باشد.')
                    # Keep grouping for scripts and surrounding expressions.
                    i=j; continue
                tokens.append(token); i=end; continue
        tokens.append(expr[i]); i+=1
    result=''.join(tokens)
    # For a sole boxed expression, the outer group is unnecessary but valid TeX.
    if result!=expr and expr.startswith(r'\boxed'):
        j=len(r'\boxed')
        while j<len(expr) and expr[j].isspace(): j+=1
        if groups.get(j)==len(expr)-1: result=result[1:-1]
    return result

@dataclass(frozen=True)
class Transformation:
    start:int
    end:int
    code:str
    original:str
    output:str

@dataclass(frozen=True)
class Delivery:
    document:object
    payload:dict
    transformations:tuple
    resolved_formulas:tuple=()
    labels:tuple=()
    macro_names:tuple=()

def _check_delimiter_balance(expr,node):
    """Conservative lexical grouping contract for scalable delimiters.

    Do not infer matching glyph types: TeX permits mixed/invisible delimiters.
    Check resolved expressions, including macro expansion, without editing source.
    """
    root=parse_math(expr)
    def fail(code,t):
        if expr==node.value.strip():
            offset=node.start+(2 if node.end-node.start-len(node.value)==4 else 1)+len(node.value)-len(node.value.lstrip())
            start,end=offset+t.start,offset+t.end
        else:start,end=node.start,node.end
        raise Invalid('Unbalanced scalable delimiter in supported delivery profile.',code=code,start=start,end=end)
    for frame in walk(root):
        if frame.kind not in ('math','group','environment'):continue
        stack=[]
        for token in frame.children:
            if token.kind!='command':continue
            if token.value=='left':stack.append(token)
            elif token.value=='right':
                if not stack:fail('unmatched_right',token)
                stack.pop()
            elif token.value=='middle' and not stack:fail('unmatched_middle',token)
        if stack:fail('unmatched_left',stack[0])


def compile_prepared(prepared):
    doc=prepared.document; blocks=[]; parts=[]; buf=[]
    first=next((i for i,n in enumerate(doc.nodes) if n.kind!='macro_definition'),None)
    rich_mode=first is not None and doc.nodes[first].kind=='text' and doc.nodes[first].value.startswith(HEADER)
    changes=[Transformation(t.start,t.end,t.code,t.original,t.output) for t in prepared.edits]
    expressions=dict(prepared.formulas)
    def flush_text():
        if buf: parts.append(''.join(buf)); buf.clear()
    def flush_para():
        flush_text()
        items=parse_parts(parts) if rich_mode else parts
        if any(not isinstance(x,str) or x.strip() for x in items):
            blocks.append({'type':'paragraph','text':items[0] if len(items)==1 else list(items)})
        parts.clear()
    for idx,node in enumerate(doc.nodes):
        if node.kind=='macro_definition': continue
        if node.kind=='text':
            # Preserve v0.4 escaped dollar treatment (odd/even backslashes).
            value=node.value[len(HEADER):] if rich_mode and idx==first else node.value; i=0
            while i<len(value):
                if value.startswith(r'\$',i):
                    n=0; j=i-1
                    while j>=0 and value[j]=='\\': n+=1; j-=1
                    if n%2==0: buf.append('$'); i+=2; continue
                if value[i]=='\n': flush_para()
                else: buf.append(value[i])
                i+=1
            continue
        expr=expressions[idx]; normalized=compatible_math(expr)
        if not normalized.strip(): raise Invalid('فرمول خالی است.')
        _check_delimiter_balance(expr,node)
        if normalized!=expr:
            if len(changes)>=256: raise Invalid('تعداد تغییرات سازگاری بیش از ۲۵۶ است.',code='transformation_limit')
            changes.append(Transformation(node.start,node.end,'boxed-decoration',expr,normalized))
        atom={'type':'mathematical_expression','expression':normalized}
        if node.kind=='display': flush_para(); blocks.append(atom)
        else: flush_text(); parts.append(atom)
    flush_para()
    if not blocks: raise Invalid('محتوای قابل نمایش ندارد.')
    if len(blocks)>MAX_BLOCKS: raise Invalid('تعداد بلوک‌ها بیش از ۵۰۰ است.')
    return Delivery(doc,{'blocks':blocks,'is_rtl':direction(blocks) if rich_mode else doc.is_rtl},tuple(changes),prepared.formulas,prepared.labels,prepared.macro_names)

