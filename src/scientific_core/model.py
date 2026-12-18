from dataclasses import dataclass
import re
import unicodedata

MAX=32768
MAX_DEPTH=64
MAX_BLOCKS=500
MAX_COMMANDS=4096
SCHEMA_VERSION='1.0'
class Invalid(ValueError):
    def __init__(self,message,*,code='invalid_source',start=None,end=None):
        super().__init__(message);self.code=code;self.start=start;self.end=end
    def diagnostic(self):
        return {'severity':'error','code':self.code,'message':str(self),'start':self.start,'end':self.end}


@dataclass(frozen=True)
class Node:
    kind:str
    start:int
    end:int
    value:str=''
    children:tuple=()

@dataclass(frozen=True)
class Document:
    source:str
    nodes:tuple
    is_rtl:bool
    schema_version:str=SCHEMA_VERSION

CONTROL=re.compile(r'\\(?:[A-Za-z]+|.)',re.S)
ENV=re.compile(r'[A-Za-z]+\*?')
IDENT=re.compile(r'[A-Za-z0-9:_.-]{1,128}')
# These are lexical capabilities, not a claim of Telegram renderer support.
ENVIRONMENTS=frozenset('matrix pmatrix bmatrix Bmatrix vmatrix Vmatrix smallmatrix cases aligned alignedat gathered split array equation equation* align align* gather gather* multline multline*'.split())
COMMANDS=frozenset(r'''frac dfrac tfrac sqrt binom dbinom tbinom boxed overline underline widehat widetilde hat tilde bar vec dot ddot acute grave breve check mathbb mathbf mathcal mathrm mathsf mathtt mathit mathfrak boldsymbol text textrm textbf textit operatorname operatorname* left right middle big Big bigg Bigg bigl bigr Bigl Bigr biggl biggr Biggl Biggr begin end label ref eqref tag notag nonumber newcommand renewcommand providecommand alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi varpi rho varrho sigma varsigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega sin cos tan cot sec csc arcsin arccos arctan sinh cosh tanh coth log ln exp lim limsup liminf max min sup inf det gcd Pr mod bmod pmod sum prod coprod int iint iiint oint partial nabla infty cdot times div pm mp ast star circ bullet cap cup setminus emptyset varnothing in notin ni subset subseteq supset supseteq subsetneq supsetneq le leq ge geq neq ne approx sim simeq equiv cong propto ll gg to mapsto leftarrow rightarrow leftrightarrow Leftarrow Rightarrow Leftrightarrow implies iff longrightarrow longleftarrow longleftrightarrow Longrightarrow Longleftarrow Longleftrightarrow uparrow downarrow updownarrow Uparrow Downarrow Updownarrow forall exists nexists neg land lor lnot wedge vee top bot perp parallel mid nmid lvert rvert vert lVert rVert Vert langle rangle lceil rceil lfloor rfloor lbrace rbrace ldots cdots vdots ddots dots colon quad qquad enspace thinspace medspace thickspace hspace kern limits nolimits displaystyle textstyle scriptstyle scriptscriptstyle mathop mathrel mathord mathbin mathopen mathclose mathpunct mathinner phantom hphantom vphantom overset underset stackrel overbrace underbrace cancel bcancel xcancel not Re Im aleph hbar ell imath jmath prime degree angle triangle square diamondsuit heartsuit clubsuit spadesuit checkmark mho wp flat natural sharp fbox color textcolor'''.split())
# No arbitrary execution, file access, catcode changes, HTML, URL or network commands.
DENIED=frozenset('input include openin openout read write immediate special usepackage documentclass catcode csname endcsname def gdef edef xdef let futurelet loop repeat shipout directlua pdfobj pdfximage includegraphics href url htmlClass htmlId htmlStyle htmlData require unicode'.split())
COMMANDS=COMMANDS|frozenset(('Bbbk', 'Bumpeq', 'Dashv', 'Delta', 'Finv', 'Game', 'Gamma', 'Lambda', 'Omega', 'Phi', 'Pi', 'Psi', 'Sigma', 'Theta', 'Upsilon', 'Vdash', 'Vvdash', 'Xi', 'alpha', 'amalg', 'approxeq', 'arccos', 'arcsin', 'arctan', 'arg', 'asymp', 'backprime', 'backsim', 'backsimeq', 'barwedge', 'because', 'beta', 'beth', 'bigcap', 'bigcup', 'bigodot', 'bigoplus', 'bigotimes', 'bigsqcup', 'bigtriangledown', 'bigtriangleup', 'biguplus', 'bigvee', 'bigwedge', 'blacklozenge', 'blacksquare', 'blacktriangle', 'blacktriangledown', 'blacktriangleleft', 'blacktriangleright', 'boxdot', 'boxminus', 'boxplus', 'boxtimes', 'bumpeq', 'checkmark', 'chi', 'circeq', 'circlearrowleft', 'circlearrowright', 'circledast', 'circledcirc', 'coloneqq', 'complement', 'cosh', 'cot', 'coth', 'csc', 'curlyvee', 'curlywedge', 'curvearrowleft', 'curvearrowright', 'dagger', 'daleth', 'dashv', 'ddagger', 'deg', 'delta', 'diamond', 'digamma', 'dim', 'doteq', 'doteqdot', 'downharpoonleft', 'downharpoonright', 'epsilon', 'eqqcolon', 'eta', 'eth', 'fallingdotseq', 'gamma', 'gcd', 'geqq', 'geqslant', 'gimel', 'gneq', 'gneqq', 'gtrapprox', 'gtrless', 'gtrsim', 'hom', 'hookleftarrow', 'hookrightarrow', 'hslash', 'intercal', 'iota', 'kappa', 'ker', 'lambda', 'leadsto', 'leftarrowtail', 'leftharpoondown', 'leftharpoonup', 'leftleftarrows', 'leftrightarrows', 'leftrightharpoons', 'leftrightsquigarrow', 'leftthreetimes', 'leqq', 'leqslant', 'lessapprox', 'lessgtr', 'lesssim', 'lg', 'lneq', 'lneqq', 'longmapsto', 'looparrowleft', 'looparrowright', 'lozenge', 'ltimes', 'measuredangle', 'mho', 'models', 'mu', 'nLeftarrow', 'nLeftrightarrow', 'nRightarrow', 'nVDash', 'nVdash', 'ncong', 'nearrow', 'ngeq', 'ngtr', 'nleftarrow', 'nleftrightarrow', 'nleq', 'nless', 'nparallel', 'nprec', 'nrightarrow', 'nsim', 'nsubseteq', 'nsucc', 'nsupseteq', 'nu', 'nvDash', 'nvdash', 'nwarrow', 'odot', 'omega', 'ominus', 'oplus', 'oslash', 'otimes', 'phi', 'pi', 'prec', 'preceq', 'precsim', 'psi', 'rho', 'rightarrowtail', 'rightharpoondown', 'rightharpoonup', 'rightleftarrows', 'rightleftharpoons', 'rightrightarrows', 'rightsquigarrow', 'rightthreetimes', 'risingdotseq', 'rtimes', 'searrow', 'sec', 'sigma', 'sinh', 'smallsetminus', 'sphericalangle', 'sqcap', 'sqcup', 'sqsubset', 'sqsubseteq', 'sqsupset', 'sqsupseteq', 'subsetneqq', 'succ', 'succeq', 'succsim', 'supsetneqq', 'surd', 'swarrow', 'tanh', 'tau', 'therefore', 'theta', 'thicksim', 'triangleleft', 'trianglelefteq', 'triangleq', 'triangleright', 'trianglerighteq', 'twoheadleftarrow', 'twoheadrightarrow', 'upharpoonleft', 'upharpoonright', 'uplus', 'upsilon', 'varepsilon', 'varkappa', 'varphi', 'varpi', 'varpropto', 'varrho', 'varsigma', 'vartheta', 'vartriangleleft', 'vartriangleright', 'vdash', 'veebar', 'wr', 'xi', 'zeta'))
assert not COMMANDS.intersection(DENIED)
BRACED={'frac':2,'dfrac':2,'tfrac':2,'binom':2,'dbinom':2,'tbinom':2,'boxed':1,'text':1,'operatorname':1,'label':1,'ref':1,'eqref':1,'begin':1,'end':1}

def _group_arg(s,i):
    while i<len(s) and s[i].isspace(): i+=1
    if i>=len(s) or s[i]!='{': return None
    depth=1; j=i+1
    while j<len(s):
        if s[j]=='\\':
            m=CONTROL.match(s,j)
            if m: j=m.end(); continue
        if s[j]=='{': depth+=1
        elif s[j]=='}':
            depth-=1
            if depth==0: return i,j+1,s[i+1:j]
        j+=1
    return None

def _check_source(s):
    if not isinstance(s,str): raise Invalid('متن نامعتبر است.')
    if len(s)>MAX: raise Invalid('متن بیش از ۳۲۷۶۸ کاراکتر است.')
    try: s.encode('utf-8')
    except UnicodeError: raise Invalid('متن دارای کاراکتر نامعتبر است.') from None
    if any(ord(c)<32 and c not in '\n\r\t' for c in s): raise Invalid('کاراکتر کنترلی نامعتبر است.')

def parse_math(expr, *, strict=True, known_macros=()):
    """Lossless lexical AST: group nesting, controls, environments and scripts.

    Not a full TeX grammar; unknown commands fail closed in strict mode.
    Spans are relative to the untrimmed expression. No expansion/execution.
    """
    _check_source(expr)
    if not expr.strip(): raise Invalid('فرمول خالی است.')
    frames=[('root',0,'',[])]; i=0; labels=[]; refs=[]; commands=0
    while i<len(expr):
        ch=expr[i]; top=frames[-1][3]
        if ch=='\\':
            m=CONTROL.match(expr,i)
            if not m: raise Invalid('دستور LaTeX ناقص است.',code='incomplete_control',start=i,end=i+1)
            token=m[0]; name=token[1:]; end=m.end(); commands+=1
            if commands>MAX_COMMANDS: raise Invalid('تعداد دستورات بیش از ۴۰۹۶ است.',code='command_limit',start=i,end=end)
            if len(name)==1 and not name.isalpha() and name not in r'\{}%$#&_ ,;:!|/()[]': raise Invalid('نماد کنترلی ناشناخته است.',code='unknown_control_symbol',start=i,end=end)
            if not name.isascii(): raise Invalid('دستور کنترلی غیر ASCII پشتیبانی نشده است.',code='unknown_control_symbol',start=i,end=end)
            if name in DENIED: raise Invalid('دستور غیرمجاز در فرمول.',code='denied_command',start=i,end=end)
            if name.isascii() and name.isalpha() and name not in COMMANDS and name not in known_macros and strict:
                raise Invalid('دستور LaTeX ناشناخته یا پشتیبانی‌نشده است.',code='unknown_command',start=i,end=end)
            if name in ('begin','end'):
                arg=_group_arg(expr,end)
                if not arg or not ENV.fullmatch(arg[2]) or arg[2] not in ENVIRONMENTS: raise Invalid('محیط LaTeX نامعتبر یا پشتیبانی‌نشده است.',code='invalid_environment',start=i,end=arg[1] if arg else end)
                if name=='begin': frames.append(('environment',i,arg[2],[]))
                else:
                    if frames[-1][0]!='environment' or frames[-1][2]!=arg[2]: raise Invalid('محیط‌های LaTeX نامتوازن‌اند.',code='environment_mismatch',start=i,end=arg[1])
                    kind,start,value,children=frames.pop(); frames[-1][3].append(Node(kind,start,arg[1],value,tuple(children)))
                i=arg[1]
            else:
                j=end
                for _ in range(BRACED.get(name,0)):
                    arg=_group_arg(expr,j)
                    if not arg or not arg[2].strip(): raise Invalid('آرگومان دستور LaTeX ناقص یا خالی است.',code='missing_argument',start=i,end=arg[1] if arg else j)
                    j=arg[1]
                if name in ('label','ref','eqref'):
                    if not IDENT.fullmatch(arg[2]): raise Invalid('شناسه ارجاع نامعتبر است.',code='invalid_reference',start=arg[0],end=arg[1])
                    (labels if name=='label' else refs).append(arg[2])
                top.append(Node('command',i,end,name)); i=end
        elif ch=='{': frames.append(('group',i,'',[])); i+=1
        elif ch=='}':
            if frames[-1][0]!='group': raise Invalid('آکولادهای فرمول نامتوازن‌اند.',code='unexpected_group_end',start=i,end=i+1)
            kind,start,value,children=frames.pop(); frames[-1][3].append(Node(kind,start,i+1,value,tuple(children))); i+=1
        elif ch in '^_':
            j=i+1
            while j<len(expr) and expr[j].isspace(): j+=1
            if j==len(expr) or expr[j] in '}^_&': raise Invalid('توان یا زیرنویس ناقص است.',code='incomplete_script',start=i,end=min(len(expr),j+1))
            top.append(Node('script',i,i+1,ch)); i+=1
        elif ch=='$': raise Invalid('جداکنندهٔ ریاضی داخل فرمول پشتیبانی نشده است.',code='nested_delimiter',start=i,end=i+1)
        elif ch=='%':
            # TeX comments change lexical interpretation; no silent stripping.
            raise Invalid('برای درصد از \\% استفاده کن؛ comment پشتیبانی نشده است.',code='unsupported_comment',start=i,end=i+1)
        else: top.append(Node('literal',i,i+1,ch)); i+=1
        if len(frames)>MAX_DEPTH+1: raise Invalid('عمق ساختار فرمول بیش از حد است.',code='depth_limit',start=i-1,end=i)
    if len(frames)!=1: raise Invalid('آکولاد یا محیط LaTeX بسته نشده است.',code='unclosed_structure',start=frames[-1][1],end=len(expr))
    if len(set(labels))!=len(labels): raise Invalid('برچسب تکراری است.')
    return Node('math',0,len(expr),'',tuple(frames[0][3]))

def parse_document(source, *, strict=True, known_macros=(), prefix=(), start_at=0):
    _check_source(source)
    if not source.strip(): raise Invalid('متن خالی است.')
    nodes=list(prefix); i=start_at; start=start_at; pairs=(('$$','$$','display'),(r'\[',r'\]','display'),(r'\(',r'\)','inline'),('$','$','inline'))
    def is_escaped(pos):
        # Called only at delimiters. Bounded by MAX source.
        n=0; p=pos-1
        while p>=0 and source[p]=='\\': n+=1; p-=1
        return n%2==1
    def text_to(end):
        nonlocal start
        if end>start: nodes.append(Node('text',start,end,source[start:end]))
    while i<len(source):
        pair=next((p for p in pairs if source.startswith(p[0],i) and not is_escaped(i)),None)
        if not pair: i+=1; continue
        a,b,kind=pair; j=i+len(a)
        while j<len(source):
            if source.startswith(b,j) and not is_escaped(j):
                if b=='$' and source.startswith('$$',j): j+=2; continue
                break
            j+=1
        if j>=len(source): raise Invalid('فرمول بسته نشده است؛ جداکننده را بررسی کن.',code='unclosed_delimiter',start=i,end=len(source))
        text_to(i); expr=source[i+len(a):j]
        try: root=parse_math(expr,strict=strict,known_macros=known_macros)
        except Invalid as e:
            offset=i+len(a)
            raise Invalid(str(e),code=e.code,start=offset+e.start if e.start is not None else offset,end=offset+e.end if e.end is not None else j) from None
        nodes.append(Node(kind,i,j+len(b),expr,(root,))); i=j+len(b); start=i
        if len(nodes)>MAX_BLOCKS*3: raise Invalid('تعداد بخش‌ها بیش از حد است.')
    text_to(len(source)); rtl=False
    for node in nodes:
        if node.kind=='text':
            strong=next((unicodedata.bidirectional(c) for c in node.value if unicodedata.bidirectional(c) in ('R','AL','L')),None)
            if strong: rtl=strong!='L'; break
    return Document(source,tuple(nodes),rtl)
