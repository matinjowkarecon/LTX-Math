"""Bounded explicit macro registry and document reference index.
No persistence, automatic substitution or native export of unresolved references.
"""
from dataclasses import dataclass
import re
from .model import Invalid, CONTROL, COMMANDS, DENIED, MAX, parse_math, _group_arg

@dataclass(frozen=True)
class Macro:
    name:str
    body:str
    arity:int=0

class MacroRegistry:
    def __init__(self, definitions=()):
        definitions=tuple(definitions)
        if len(definitions)>128: raise Invalid('Too many macros')
        self._defs={}
        for m in definitions:
            if not isinstance(m,Macro) or not re.fullmatch(r'[A-Za-z]{1,32}',m.name) or m.name in COMMANDS|DENIED or m.name in self._defs or type(m.arity) is not int or not 0<=m.arity<=9 or len(m.body)>2048: raise Invalid('Invalid macro definition')
            self._defs[m.name]=m
        for m in definitions:
            if re.search(r'#(?![1-9])',m.body) or any(int(x)>m.arity for x in re.findall(r'#([1-9])',m.body)): raise Invalid('Invalid macro parameter')
            parse_math(re.sub(r'#[1-9]','x',m.body),known_macros=self._defs)
    def dependency_graph(self):
        return {name: tuple(sorted({m[0][1:] for m in CONTROL.finditer(d.body) if m[0][1:] in self._defs})) for name,d in self._defs.items()}

    def expand(self,expr, *, budget=None):
        budget=[512] if budget is None else budget
        def expand_inner(text,stack):
            if len(stack)>24 or len(text)>MAX: raise Invalid('Macro expansion limit')
            out=[]; size=0; i=0
            while i<len(text):
                m=CONTROL.match(text,i) if text[i]=='\\' else None
                if m and m[0][1:] in self._defs:
                    name=m[0][1:]; d=self._defs[name]; i=m.end(); budget[0]-=1
                    if budget[0]<0 or name in stack: raise Invalid('Macro recursion or expansion limit')
                    args=[]
                    for _ in range(d.arity):
                        arg=_group_arg(text,i)
                        if not arg: raise Invalid('Missing macro argument')
                        i=arg[1]; args.append(arg[2])
                    # Bound intermediate allocation before expanding repeated parameters.
                    projected=len(d.body)+sum(len(args[int(p[1])-1]) for p in re.finditer(r'#([1-9])',d.body))
                    if projected>MAX: raise Invalid('Macro expansion limit',code='macro_intermediate_limit')
                    replaced=re.sub(r'#([1-9])',lambda x:'{'+args[int(x[1])-1]+'}',d.body)
                    # Explicit grouping prevents adjacent tokens merging; not TeX-exact expansion.
                    piece='{'+expand_inner(replaced,stack+(name,))+'}'
                elif m: piece=m[0];i=m.end()
                else: piece=text[i];i+=1
                size+=len(piece)
                if size>MAX: raise Invalid('Macro expansion limit')
                out.append(piece)
            return ''.join(out)
        parse_math(expr,known_macros=self._defs)
        result=expand_inner(expr,());parse_math(result);return result

def reference_index(document):
    labels={}; refs=[]
    for n in document.nodes:
        if n.kind not in ('inline','display'): continue
        def walk(node):
            yield node
            for child in node.children: yield from walk(child)
        for token in walk(n.children[0]):
            if token.kind=='command' and token.value in ('label','ref','eqref'):
                arg=_group_arg(n.value,token.end)
                if not arg: continue
                if token.value=='label':
                    if arg[2] in labels: raise Invalid('Duplicate document label')
                    labels[arg[2]]=n.start
                else: refs.append(arg[2])
    return {'labels':labels,'references':refs,'unresolved':sorted(set(refs)-labels.keys())}
