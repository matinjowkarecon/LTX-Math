"""Small deterministic MathML renderer. Unsupported constructs fail to source preview.
No HTML interpolation, external fonts, TeX subprocesses, or network dependencies.
"""
import re
from .model import parse_math, Invalid

class Unsupported(ValueError): pass

SYMBOLS=dict(zip('alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi rho sigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega'.split(), 'α β γ δ ϵ ε ζ η θ ϑ ι κ λ μ ν ξ π ρ σ τ υ ϕ φ χ ψ ω Γ Δ Θ Λ Ξ Π Σ Υ Φ Ψ Ω'.split()))
SYMBOLS.update({'infty':'∞','partial':'∂','nabla':'∇','cdot':'⋅','times':'×','div':'÷','pm':'±','mp':'∓','le':'≤','leq':'≤','ge':'≥','geq':'≥','ne':'≠','neq':'≠','approx':'≈','equiv':'≡','in':'∈','notin':'∉','to':'→','rightarrow':'→','leftarrow':'←','sum':'∑','prod':'∏','int':'∫','iint':'∬','iiint':'∭','oint':'∮','forall':'∀','exists':'∃','emptyset':'∅','cap':'∩','cup':'∪','ldots':'…','cdots':'⋯','langle':'⟨','rangle':'⟩','{':'{','}':'}','%':'%','$':'$','_':'_','#':'#','&':'&'})
SYMBOLS.update({'varpi':'ϖ','varrho':'ϱ','varsigma':'ς','varnothing':'∅','subset':'⊂','subseteq':'⊆','supset':'⊃','supseteq':'⊇','setminus':'∖','mapsto':'↦','leftrightarrow':'↔','Rightarrow':'⇒','Leftarrow':'⇐','Leftrightarrow':'⇔','iff':'⇔','implies':'⇒','neg':'¬','land':'∧','lor':'∨','nexists':'∄','propto':'∝','perp':'⊥','parallel':'∥','mid':'∣','lvert':'|','rvert':'|','vert':'|','lVert':'‖','rVert':'‖','Vert':'‖','lfloor':'⌊','rfloor':'⌋','lceil':'⌈','rceil':'⌉','vdots':'⋮','ddots':'⋱','hbar':'ℏ','ell':'ℓ','aleph':'ℵ','degree':'°','angle':'∠','star':'⋆','circ':'∘','bullet':'•'})
EXTRA_SYMBOLS={'wedge':'∧','vee':'∨','lnot':'¬','ni':'∋','subsetneq':'⊊','supsetneq':'⊋','cong':'≅','sim':'∼','simeq':'≃','ll':'≪','gg':'≫','coprod':'∐','longrightarrow':'⟶','longleftarrow':'⟵','longleftrightarrow':'⟷','Longrightarrow':'⟹','Longleftarrow':'⟸','Longleftrightarrow':'⟺','uparrow':'↑','downarrow':'↓','updownarrow':'↕','Uparrow':'⇑','Downarrow':'⇓','Updownarrow':'⇕','Re':'ℜ','Im':'ℑ','wp':'℘','imath':'ı','jmath':'ȷ','lbrace':'{','rbrace':'}','top':'⊤','bot':'⊥','nmid':'∤','prime':'′','ast':'∗','square':'□','flat':'♭','natural':'♮','sharp':'♯'}
EXTRA_FUNCTIONS=frozenset('arcsin arccos arctan coth limsup liminf'.split())
LARGE=frozenset('sum prod coprod int iint iiint oint lim limsup liminf max min sup inf'.split())
FUNCTIONS=frozenset('sin cos tan cot sec csc log ln exp lim max min sup inf det sinh cosh tanh gcd Pr'.split())
LARGE=LARGE|frozenset(('bigcup', 'bigcap', 'bigvee', 'bigwedge', 'bigoplus', 'bigotimes', 'bigodot', 'biguplus', 'bigsqcup'))
for _name,_glyph in {'alpha': 'α', 'eta': 'η', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ', 'epsilon': 'ϵ', 'varepsilon': 'ε', 'zeta': 'ζ', 'theta': 'θ', 'vartheta': 'ϑ', 'iota': 'ι', 'kappa': 'κ', 'varkappa': 'ϰ', 'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'xi': 'ξ', 'pi': 'π', 'varpi': 'ϖ', 'rho': 'ρ', 'varrho': 'ϱ', 'sigma': 'σ', 'varsigma': 'ς', 'tau': 'τ', 'upsilon': 'υ', 'phi': 'ϕ', 'varphi': 'φ', 'chi': 'χ', 'psi': 'ψ', 'omega': 'ω', 'Gamma': 'Γ', 'Delta': 'Δ', 'Theta': 'Θ', 'Lambda': 'Λ', 'Xi': 'Ξ', 'Pi': 'Π', 'Sigma': 'Σ', 'Upsilon': 'Υ', 'Phi': 'Φ', 'Psi': 'Ψ', 'Omega': 'Ω', 'digamma': 'ϝ', 'leqslant': '⩽', 'geqslant': '⩾', 'lesssim': '≲', 'gtrsim': '≳', 'lessapprox': '⪅', 'gtrapprox': '⪆', 'lessgtr': '≶', 'gtrless': '≷', 'leqq': '≦', 'geqq': '≧', 'lneq': '⪇', 'gneq': '⪈', 'lneqq': '≨', 'gneqq': '≩', 'nleq': '≰', 'ngeq': '≱', 'nless': '≮', 'ngtr': '≯', 'prec': '≺', 'succ': '≻', 'preceq': '⪯', 'succeq': '⪰', 'precsim': '≾', 'succsim': '≿', 'nprec': '⊀', 'nsucc': '⊁', 'asymp': '≍', 'approxeq': '≊', 'thicksim': '∼', 'backsim': '∽', 'backsimeq': '⋍', 'bumpeq': '≏', 'Bumpeq': '≎', 'doteq': '≐', 'doteqdot': '≑', 'triangleq': '≜', 'circeq': '≗', 'fallingdotseq': '≒', 'risingdotseq': '≓', 'coloneqq': '≔', 'eqqcolon': '≕', 'ncong': '≇', 'nsim': '≁', 'nparallel': '∦', 'therefore': '∴', 'because': '∵', 'nearrow': '↗', 'searrow': '↘', 'swarrow': '↙', 'nwarrow': '↖', 'hookrightarrow': '↪', 'hookleftarrow': '↩', 'twoheadrightarrow': '↠', 'twoheadleftarrow': '↞', 'rightarrowtail': '↣', 'leftarrowtail': '↢', 'longmapsto': '⟼', 'rightsquigarrow': '⇝', 'leftrightsquigarrow': '↭', 'leadsto': '⇝', 'curvearrowleft': '↶', 'curvearrowright': '↷', 'circlearrowleft': '↺', 'circlearrowright': '↻', 'looparrowleft': '↫', 'looparrowright': '↬', 'leftleftarrows': '⇇', 'rightrightarrows': '⇉', 'leftrightarrows': '⇆', 'rightleftarrows': '⇄', 'leftharpoonup': '↼', 'leftharpoondown': '↽', 'rightharpoonup': '⇀', 'rightharpoondown': '⇁', 'rightleftharpoons': '⇌', 'leftrightharpoons': '⇋', 'upharpoonleft': '↿', 'upharpoonright': '↾', 'downharpoonleft': '⇃', 'downharpoonright': '⇂', 'nleftarrow': '↚', 'nrightarrow': '↛', 'nleftrightarrow': '↮', 'nLeftarrow': '⇍', 'nRightarrow': '⇏', 'nLeftrightarrow': '⇎', 'oplus': '⊕', 'ominus': '⊖', 'otimes': '⊗', 'oslash': '⊘', 'odot': '⊙', 'circledast': '⊛', 'circledcirc': '⊚', 'boxplus': '⊞', 'boxminus': '⊟', 'boxtimes': '⊠', 'boxdot': '⊡', 'uplus': '⊎', 'sqcup': '⊔', 'sqcap': '⊓', 'sqsubset': '⊏', 'sqsupset': '⊐', 'sqsubseteq': '⊑', 'sqsupseteq': '⊒', 'nsubseteq': '⊈', 'nsupseteq': '⊉', 'subsetneqq': '⫋', 'supsetneqq': '⫌', 'smallsetminus': '∖', 'wr': '≀', 'amalg': '⨿', 'ltimes': '⋉', 'rtimes': '⋊', 'leftthreetimes': '⋋', 'rightthreetimes': '⋌', 'intercal': '⊺', 'veebar': '⊻', 'barwedge': '⊼', 'curlywedge': '⋏', 'curlyvee': '⋎', 'vdash': '⊢', 'models': '⊨', 'Vdash': '⊩', 'Vvdash': '⊪', 'Dashv': '⫤', 'dashv': '⊣', 'nvdash': '⊬', 'nvDash': '⊭', 'nVdash': '⊮', 'nVDash': '⊯', 'bigcup': '⋃', 'bigcap': '⋂', 'bigvee': '⋁', 'bigwedge': '⋀', 'bigoplus': '⨁', 'bigotimes': '⨂', 'bigodot': '⨀', 'biguplus': '⨄', 'bigsqcup': '⨆', 'measuredangle': '∡', 'sphericalangle': '∢', 'triangleleft': '◁', 'triangleright': '▷', 'vartriangleleft': '⊲', 'vartriangleright': '⊳', 'trianglelefteq': '⊴', 'trianglerighteq': '⊵', 'bigtriangleup': '△', 'bigtriangledown': '▽', 'blacktriangle': '▲', 'blacktriangledown': '▼', 'blacktriangleleft': '◀', 'blacktriangleright': '▶', 'lozenge': '◊', 'blacklozenge': '⧫', 'blacksquare': '■', 'diamond': '⋄', 'checkmark': '✓', 'complement': '∁', 'hslash': 'ℏ', 'beth': 'ℶ', 'gimel': 'ℷ', 'daleth': 'ℸ', 'eth': 'ð', 'mho': '℧', 'Finv': 'Ⅎ', 'Game': '⅁', 'Bbbk': '𝕜', 'backprime': '‵', 'varpropto': '∝', 'surd': '√', 'dagger': '†', 'ddagger': '‡'}.items():
    if _name not in EXTRA_SYMBOLS and _name not in SYMBOLS: EXTRA_SYMBOLS[_name]=_glyph
EXTRA_FUNCTIONS=EXTRA_FUNCTIONS|frozenset(('cot', 'sec', 'csc', 'arcsin', 'arccos', 'arctan', 'sinh', 'cosh', 'tanh', 'coth', 'arg', 'dim', 'ker', 'hom', 'deg', 'lg', 'gcd'))
SPACING={'quad':'1em','qquad':'2em',',':'0.167em',':':'0.222em',';':'0.278em',' ':'0.333em'}

def element(tag,*children,text=None,attrs=None):
    result={'tag':tag}
    if children: result['children']=list(children)
    if text is not None: result['text']=text
    if attrs: result['attrs']=attrs
    return result

def render(expr, *, extended=False):
    root=parse_math(expr)
    def matrix(n):
        if n.value not in ('matrix','pmatrix','bmatrix','Bmatrix','vmatrix','Vmatrix','smallmatrix','cases','aligned','gathered'):
            raise Unsupported('unsupported matrix environment')
        rows=[]; cells=[]; cell=[]
        for t in n.children:
            if t.kind=='literal' and t.value=='&':
                cells.append(cell);cell=[]
            elif t.kind=='command' and t.value==chr(92):
                cells.append(cell);rows.append(cells);cells=[];cell=[]
            else: cell.append(t)
        cells.append(cell);rows.append(cells)
        if len(rows)>(128 if n.value in ('aligned','gathered') else 50) or max(map(len,rows))>50 or sum(map(len,rows))>625 or len({len(r) for r in rows})!=1: raise Unsupported('matrix shape')
        if any(not c or all(t.kind=='literal' and t.value.isspace() for t in c) for r in rows for c in r): raise Unsupported('empty matrix cell')
        if n.value=='matrix' and len(rows)==1 and len(rows[0])==1: raise Unsupported('singleton bare matrix retained as source')
        if n.value=='cases' and len(rows[0])!=2: raise Unsupported('cases shape')
        if n.value=='gathered' and len(rows[0])!=1: raise Unsupported('gathered shape')
        table=element('mtable',*(element('mtr',*(element('mtd',sequence(c)) for c in row)) for row in rows))
        delimiters={'pmatrix':('(',')'),'bmatrix':('[',']'),'Bmatrix':('{','}'),'vmatrix':('|','|'),'Vmatrix':('‖','‖'),'cases':('{','')}
        if n.value not in delimiters: return table
        a,b=delimiters[n.value]
        return element('mrow',element('mo',text=a,attrs={'stretchy':'true'}),table,*([element('mo',text=b,attrs={'stretchy':'true'})] if b else []))
    def sequence(nodes):
        nodes=list(nodes); pos=0; result=[]
        def skip():
            nonlocal pos
            while pos<len(nodes) and nodes[pos].kind=='literal' and nodes[pos].value.isspace(): pos+=1
        def arg(group=False, script=False):
            nonlocal pos
            skip()
            if pos>=len(nodes) or (group and nodes[pos].kind!='group'): raise Unsupported('missing group')
            if script and nodes[pos].kind=='literal':
                n=nodes[pos]; pos+=1
                return element('mn' if n.value.isdigit() else 'mi' if n.value.isalpha() else 'mo',text=n.value)
            return atom()
        def atom():
            nonlocal pos
            skip()
            if pos>=len(nodes): raise Unsupported('missing atom')
            n=nodes[pos]; pos+=1
            if n.kind=='group': return sequence(n.children)
            if extended and n.kind=='environment': return matrix(n)
            if n.kind=='literal':
                c=n.value
                if c.isdigit() or (c=='.' and pos<len(nodes) and nodes[pos].value.isdigit()):
                    while pos<len(nodes) and nodes[pos].kind=='literal' and (nodes[pos].value.isdigit() or nodes[pos].value=='.'):
                        c+=nodes[pos].value; pos+=1
                    return element('mn',text=c)
                if c in "&#$'": raise Unsupported('alignment or special token')
                return element('mi' if c.isalpha() else 'mo',text=c)
            if n.kind!='command': raise Unsupported('unsupported structure')
            c=n.value
            if c in ('frac','dfrac','tfrac'): return element('mfrac',arg(True),arg(True))
            if c=='sqrt':
                skip()
                if extended and pos<len(nodes) and nodes[pos].kind=='literal' and nodes[pos].value=='[':
                    pos+=1; index=[]; depth=1
                    while pos<len(nodes):
                        token=nodes[pos];pos+=1
                        if token.kind=='literal' and token.value=='[': depth+=1
                        if token.kind=='literal' and token.value==']':
                            depth-=1
                            if not depth:break
                        index.append(token)
                    if depth or not index: raise Unsupported('invalid root index')
                    return element('mroot',arg(True),sequence(index))
                return element('msqrt',arg(True))
            if extended and c=='left':
                def delimiter():
                    nonlocal pos
                    skip()
                    if pos>=len(nodes): raise Unsupported('missing delimiter')
                    t=nodes[pos];pos+=1
                    value=t.value if t.kind=='literal' else SYMBOLS.get(t.value) if t.kind=='command' else None
                    if t.kind=='command' and t.value in ('lbrace','rbrace'):value='{' if t.value=='lbrace' else '}'
                    if value not in ('(',')','[',']','{','}','|','‖','⟨','⟩','⌊','⌋','⌈','⌉','.', '/', '∖'):raise Unsupported('unknown delimiter')
                    return value
                opening=delimiter(); depth=1; start=pos
                while pos<len(nodes):
                    token=nodes[pos]
                    if token.kind=='command' and token.value=='left':
                        depth+=1
                        if depth>64: raise Unsupported('delimiter nesting limit')
                    elif token.kind=='command' and token.value=='right':
                        depth-=1
                        if not depth:break
                    pos+=1
                if depth:raise Unsupported('unmatched left')
                inside=sequence(nodes[start:pos]);pos+=1;closing=delimiter()
                return element('mrow',*([element('mo',text=opening,attrs={'stretchy':'true'})] if opening!='.' else []),inside,*([element('mo',text=closing,attrs={'stretchy':'true'})] if closing!='.' else []))
            if extended and c in ('binom','dbinom','tbinom'):
                return element('mrow',element('mo',text='(',attrs={'stretchy':'true'}),element('mfrac',arg(True),arg(True),attrs={'linethickness':'0'}),element('mo',text=')',attrs={'stretchy':'true'}))
            if extended and c in ('overline','underline','hat','widehat','tilde','widetilde','bar','vec','dot','ddot'):
                marks={'overline':'¯','underline':'_','hat':'^','widehat':'^','tilde':'~','widetilde':'~','bar':'¯','vec':'→','dot':'˙','ddot':'¨'}
                return element('munder' if c=='underline' else 'mover',arg(True),element('mo',text=marks[c]),attrs={'accentunder' if c=='underline' else 'accent':'true'})
            if extended and c in ('overset','underset','stackrel'):
                above=arg(True);base=arg(True)
                return element('munder' if c=='underset' else 'mover',base,above)
            if c=='boxed': return element('menclose',arg(True),attrs={'notation':'box'})
            if c in ('mathbb','mathbf','mathrm','mathit','mathcal','mathsf','mathtt','mathfrak'):
                variant={'mathbb':'double-struck','mathbf':'bold','mathrm':'normal','mathit':'italic','mathcal':'script','mathsf':'sans-serif','mathtt':'monospace','mathfrak':'fraktur'}[c]
                return element('mstyle',arg(True),attrs={'mathvariant':variant})
            if c in ('text','operatorname'):
                skip()
                if pos>=len(nodes) or nodes[pos].kind!='group': raise Unsupported('missing text')
                group=nodes[pos];pos+=1
                if any(x.kind!='literal' for x in group.children): raise Unsupported('complex text')
                return element('mtext',text=''.join(x.value for x in group.children))
            if extended and c in EXTRA_SYMBOLS: return element('mi' if EXTRA_SYMBOLS[c].isalpha() else 'mo',text=EXTRA_SYMBOLS[c])
            if extended and c in EXTRA_FUNCTIONS: return element('mi',text=c,attrs={'mathvariant':'normal'})
            if extended and c in ('overbrace','underbrace'):
                return element('mover' if c=='overbrace' else 'munder',arg(True),element('mo',text='⏞' if c=='overbrace' else '⏟',attrs={'stretchy':'true'}))
            if extended and c in ('textrm','textbf','textit'):
                skip()
                if pos>=len(nodes) or nodes[pos].kind!='group':raise Unsupported('missing text')
                group=nodes[pos];pos+=1
                if any(x.kind!='literal' for x in group.children):raise Unsupported('complex text')
                return element('mstyle',element('mtext',text=''.join(x.value for x in group.children)),attrs={'mathvariant':{'textrm':'normal','textbf':'bold','textit':'italic'}[c]})
            if c in SYMBOLS: return element('mi' if SYMBOLS[c].isalpha() else 'mo',text=SYMBOLS[c])
            if c in FUNCTIONS: return element('mi',text=c,attrs={'mathvariant':'normal'})
            if c in SPACING: return element('mspace',attrs={'width':SPACING[c]})
            raise Unsupported('unsupported command')
        while True:
            skip()
            if pos==len(nodes): break
            head=nodes[pos];base=atom(); scripts={}; under_over=False
            if extended and head.kind=='command':
                skip()
                if pos<len(nodes) and nodes[pos].kind=='command' and nodes[pos].value in ('limits','nolimits'):
                    if head.value not in LARGE:raise Unsupported('limits on unsupported atom')
                    under_over=nodes[pos].value=='limits';pos+=1
                if head.value in ('overbrace','underbrace'):under_over=True
            while True:
                skip()
                if pos>=len(nodes) or nodes[pos].kind!='script': break
                kind=nodes[pos].value;pos+=1
                if kind in scripts: raise Unsupported('duplicate script')
                scripts[kind]=arg(script=True)
            if extended and head.kind=='command' and ((head.value=='overbrace' and '_' in scripts) or (head.value=='underbrace' and '^' in scripts)):
                raise Unsupported('unsupported brace annotation direction')
            if len(scripts)==2: base=element('munderover' if under_over else 'msubsup',base,scripts['_'],scripts['^'])
            elif '_' in scripts: base=element('munder' if under_over else 'msub',base,scripts['_'])
            elif '^' in scripts: base=element('mover' if under_over else 'msup',base,scripts['^'])
            result.append(base)
        return element('mrow',*result)
    return element('math',sequence(root.children))

def render_or_source(expr, *, extended=False):
    try: return {'kind':'mathml','tree':render(expr,extended=extended),'source':expr}
    except (Unsupported,Invalid,RecursionError): return {'kind':'source','source':expr,'reason':'Unsupported by local preview; no visual equivalence claim.'}
