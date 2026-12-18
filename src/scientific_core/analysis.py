"""Bounded advisory analysis for profile r3. No source edits or TeX execution.
Diagnostics are not a complete TeX grammar or a native-client verdict.
"""
from bisect import bisect_right
from collections import Counter
from .model import Invalid, MAX, _group_arg, parse_math, _check_source
from .documents import walk, _preamble

MAX_FORMULA_REPORTS=80
MAX_MESSAGE_REPORTS=200
# Exact command spelling aliases; suggestions only, no automatic conversion.
ALIASES={'ne':'neq','le':'leq','ge':'geq','to':'rightarrow','land':'wedge','lor':'vee','lnot':'neg'}
ARG_COUNTS={**dict.fromkeys('overline underline widehat widetilde hat tilde bar vec dot ddot acute grave breve check mathbb mathbf mathcal mathrm mathsf mathtt mathit mathfrak boldsymbol phantom hphantom vphantom overbrace underbrace cancel bcancel xcancel fbox'.split(),1),**dict.fromkeys('overset underset stackrel textcolor'.split(),2)}
BIDI=frozenset('\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069')


def _report(code, start, end, message, severity='warning'):
    return dict(code=code,start=start,end=end,message=message,severity=severity)


def _formula_analysis(node):
    """Inspect a successfully parsed formula; offsets in original codepoints."""
    offset=node.start+(2 if node.end-node.start-len(node.value)==4 else 1)
    expr=node.value; diagnostics=[]; suggestions=[]; counts={}; total=0; references=[]
    def add(code,start,end,msg,severity='warning'):
        nonlocal total
        total+=1
        if len(diagnostics)<MAX_FORMULA_REPORTS:diagnostics.append(_report(code,offset+start,offset+end,msg,severity))
    tokens=list(walk(node.children[0])); forbidden_ranges=[]
    for t in tokens:
        if t.kind=='command' and t.value in ('text','textrm','textbf','textit','operatorname','color','textcolor','hspace','kern','label','ref','eqref'):
            # Avoid spelling suggestions in non-math arguments (including textcolor body conservatively).
            arg=_group_arg(expr,t.end)
            if arg:
                end=arg[1]
                if t.value=='textcolor':
                    second=_group_arg(expr,end)
                    if second:end=second[1]
                forbidden_ranges.append((arg[0],end))
    # Merge spans, so lookup cannot become quadratic on deeply nested groups.
    merged=[]
    for a,b in sorted(forbidden_ranges):
        if merged and a<=merged[-1][1]:merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
        else:merged.append((a,b))
    starts=[a for a,b in merged]
    def sensitive(p):
        i=bisect_right(starts,p)-1
        return i>=0 and p<merged[i][1]
    # Per lexical container: delimiters and script groups cannot cross it.
    for frame in tokens:
        if frame.kind not in ('math','group','environment'):continue
        if frame.kind=='environment' and frame.value in ('matrix','pmatrix','bmatrix','Bmatrix','vmatrix','Vmatrix','smallmatrix','cases','aligned','gathered'):
            widths=[1]
            for t in frame.children:
                if t.kind=='literal' and t.value=='&':widths[-1]+=1
                elif t.kind=='command' and t.value==chr(92):widths.append(1)
            if len(set(widths))>1:add('ragged_environment',frame.start,frame.end,'Rows have different column counts; local rectangular preview unavailable.')
            if len(widths)>(128 if frame.value in ('aligned','gathered') else 50) or max(widths)>50 or sum(widths)>625:add('environment_preview_budget',frame.start,frame.end,'Environment exceeds the local preview row, column or cell budget.')
        stack=[]; previous=None; scripts=set(); waiting=False
        for t in frame.children:
            if t.kind=='literal' and t.value.isspace():continue
            if t.kind=='command' and t.value=='left':stack.append(t)
            elif t.kind=='command' and t.value=='right':
                if stack:stack.pop()
                else:add('unmatched_right',t.start,t.end,'Unmatched right delimiter in this group.')
            elif t.kind=='command' and t.value=='middle' and not stack:add('unmatched_middle',t.start,t.end,'Middle delimiter outside left/right pair.')
            if t.kind=='script':
                if previous is None:add('script_without_base',t.start,t.end,'Script has no preceding atom in this group.')
                if t.value in scripts:add('duplicate_script',t.start,t.end,'Repeated script; use an explicit group if intended.')
                scripts.add(t.value);waiting=True
            elif waiting:waiting=False
            else:scripts.clear()
            previous=t
        for t in stack:add('unmatched_left',t.start,t.end,'Unmatched left delimiter in this group.')
    for t in tokens:
        if t.kind=='command':
            counts[t.value]=counts.get(t.value,0)+1
            if t.value in ('label','ref','eqref'):
                a=_group_arg(expr,t.end)
                if a:references.append(dict(kind=t.value,name=a[2],start=offset+t.start,end=offset+a[1]))
            if t.value in ARG_COUNTS:
                j=t.end
                for _ in range(ARG_COUNTS[t.value]):
                    a=_group_arg(expr,j)
                    if not a:
                        add('unbraced_or_missing_argument',t.start,t.end,'Expected a braced argument in the supported preview profile; native behavior not verified.');break
                    j=a[1]
            if t.value in ALIASES and not sensitive(t.start):
                # A longer command cannot merge with the following character:
                # the lexical parser consumed the full ASCII control word.
                suggestions.append(dict(code='command-alias',start=offset+t.start,end=offset+t.end,original=expr[t.start:t.end],output='\\'+ALIASES[t.value],requires_approval=True))
        if t.kind=='literal' and t.value in BIDI:add('bidi_control',t.start,t.end,'Explicit directional control in formula; check intended order.')
    return diagnostics,total,suggestions,counts,references


def analyze(source, prepared=None, delivery_error=None):
    """Advisory analysis, including independent recovery for delimited blocks.
    Invalid input remains invalid for compile_delivery. On parse failure, a
    bounded lexical scan recovers isolated well-delimited formula diagnostics.
    """
    from .documents import prepare_document, PreparedDocument, Delivery, compile_prepared
    from .model import Node
    diagnostics=[]; total=0; suggestions=[]; formulas=[]; counts={}; failure=None; macros=[]; reference_items=[]; suggestion_total=0
    def record(items,n):
        nonlocal total
        total+=n; diagnostics.extend(items[:max(0,MAX_MESSAGE_REPORTS-len(diagnostics))])
    try:
        # A prepared argument is only a hint, never an authority. Rebuild from
        # the literal source and compare all fields (not merely its source tag).
        supplied=prepared
        prepared=None
        canonical=prepare_document(source)
        if supplied is not None:
            if type(supplied) is PreparedDocument:
                consistent=supplied==canonical
            elif type(supplied) is Delivery:
                consistent=supplied==compile_prepared(canonical)
            else:consistent=False
            if not consistent:
                raise Invalid('Prepared document does not match the source.',code='prepared_mismatch')
        prepared=canonical
        formulas=[n for n in prepared.document.nodes if n.kind in ('inline','display')]
    except Invalid as e:
        failure=e.diagnostic(); record([failure],1)
        if not isinstance(source,str) or len(source)>MAX:return _result(diagnostics,total,[],0,{},[],False)
        try:_check_source(source)
        except Invalid:return _result(diagnostics,total,[],0,{},[],False)
        try:reg,names,_,pos=_preamble(source)
        except Invalid: names=();pos=0
        # A lexical recovery scan. Stop on an unclosed delimiter; never guess
        # an intended close. Recovered blocks are diagnostic-only.
        pairs=(('$$','$$','display'),(r'\[',r'\]','display'),(r'\(',r'\)','inline'),('$','$','inline'))
        def escaped(i):
            k=i-1
            while k>=0 and source[k]=='\\':k-=1
            return (i-k-1)%2==1
        i=pos; scanned=0
        while i<len(source) and scanned<500:
            p=next((x for x in pairs if source.startswith(x[0],i) and not escaped(i)),None)
            if not p:i+=1;continue
            a,b,kind=p;j=i+len(a)
            while j<len(source):
                if source.startswith(b,j) and not escaped(j):
                    if b=='$' and source.startswith('$$',j):j+=2;continue
                    break
                j+=1
            if j>=len(source):break
            expr=source[i+len(a):j];scanned+=1
            try:root=parse_math(expr,known_macros=names);formulas.append(Node(kind,i,j+len(b),expr,(root,)))
            except Invalid as ex:
                d=ex.diagnostic();d['start']=i+len(a)+(ex.start or 0);d['end']=i+len(a)+ex.end if ex.end is not None else j
                if d!=failure:record([d],1)
            i=j+len(b)
    # A direct advisory call must use exactly the same native payload budget
    # and transformation checks as compile_delivery. Preview already supplies
    # a successfully compiled Delivery; no duplicate compile is needed.
    if failure is None and delivery_error is None and isinstance(prepared,PreparedDocument):
        try:compile_prepared(prepared)
        except Invalid as e:delivery_error=e
    delimiter_failure=None
    if delivery_error is not None and failure is None:
        if not isinstance(delivery_error,Invalid):delivery_error=Invalid('Invalid delivery error hint.',code='invalid_error_hint')
        failure=delivery_error.diagnostic()
        if failure['code'] in ('unmatched_left','unmatched_right','unmatched_middle'):
            delimiter_failure=failure
        else:record([failure],1)
    for n in formulas:
        d,num,s,c,refs=_formula_analysis(n)
        if delimiter_failure is not None:
            for report in d:
                if all(report[k]==delimiter_failure[k] for k in ('code','start','end')):
                    report.update(delimiter_failure);delimiter_failure=None;break
            # If the resolved expression has no exact original-token span,
            # attribute the error to its original formula, retaining the cap.
            if delimiter_failure is not None and delimiter_failure['start']==n.start and delimiter_failure['end']==n.end:
                d=[delimiter_failure,*d][:MAX_FORMULA_REPORTS];num+=1;delimiter_failure=None
        record(d,num)
        suggestion_total+=len(s); suggestions.extend(s[:max(0,256-len(suggestions))]);reference_items.extend(refs)
        for k,v in c.items():counts[k]=counts.get(k,0)+v
    # A resolved macro can introduce an error not visible in original tokens.
    if delimiter_failure is not None:record([delimiter_failure],1)
    # Scope macro dependencies and direct use counts from the original source.
    if prepared is not None:
        reg,names,_,_=_preamble(source)
        graph=reg.dependency_graph()
        for name in names:
            seen=set();pending=list(graph[name])
            while pending:
                dep=pending.pop()
                if dep in seen:continue
                seen.add(dep);pending.extend(graph[dep])
            macros.append(dict(name=name,direct=sorted(graph[name]),transitive=sorted(seen),direct_uses=counts.get(name,0)))
    # Never offer edits to invalid source or to macro declarations.
    result=_result(diagnostics,total,suggestions if failure is None else [],len(formulas),counts,macros,failure is None)
    # Line/column are one-based Unicode codepoints, not UTF-16 offsets.
    if isinstance(source,str):
        newlines=[i for i,c in enumerate(source) if c=='\n']
        for d in result['diagnostics']:
            if isinstance(d.get('start'),int):
                k=bisect_right(newlines,d['start']-1)
                d['line']=k+1;d['column']=d['start']-(newlines[k-1] if k else -1)
    label_counts=Counter(r['name'] for r in reference_items if r['kind']=='label')
    numbers=dict(prepared.labels) if prepared is not None else {}
    for r in reference_items:
        r['status']='duplicate' if label_counts[r['name']]>1 else 'label-present' if label_counts[r['name']]==1 else 'unresolved'
        r['number']=numbers.get(r['name'])
    result.update(reference_dependencies=reference_items[:500],reference_dependencies_total=len(reference_items),reference_dependencies_truncated=len(reference_items)>500,suggestions_total=suggestion_total if failure is None else 0,suggestions_truncated=failure is None and suggestion_total>len(suggestions))
    return result


def _result(diags,total,suggestions,formulas,counts,macros,valid):
    return dict(profile='advisory-r3',valid=valid,diagnostics=diags,diagnostics_total=total,diagnostics_truncated=total>len(diags),suggestions=suggestions,formula_count=formulas,command_counts=counts,macro_dependencies=macros,reference_dependencies=[],reference_dependencies_total=0,reference_dependencies_truncated=False,suggestions_total=len(suggestions),suggestions_truncated=False,scope='structural advisory only; not native verification')

