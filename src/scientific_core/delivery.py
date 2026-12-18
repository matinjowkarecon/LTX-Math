"""Pure delivery adapter and conservative preview. No Telegram network I/O."""
import re
import hashlib, json
from dataclasses import dataclass
from .model import Invalid, parse_document, MAX_BLOCKS
from .documents import prepare_document, PROFILE, compile_prepared, compatible_math, Transformation, Delivery
from .analysis import analyze, MAX_FORMULA_REPORTS, MAX_MESSAGE_REPORTS

# These commands are recognized structurally but require document-level support.
UNSUPPORTED_NATIVE=frozenset('newcommand renewcommand providecommand tag notag nonumber'.split())

def _commands(node):
    if node.kind=='command': yield node.value
    for child in node.children: yield from _commands(child)

def compile_delivery(source):
    return compile_prepared(prepare_document(source))

def rich(source):
    return compile_delivery(source).payload

def consent_digest(delivery):
    """Bind advanced acknowledgement to exact source, version and transformation list."""
    from dataclasses import asdict
    data=json.dumps([PROFILE,delivery.document.source,[asdict(t) for t in delivery.transformations]],ensure_ascii=False,sort_keys=True,separators=(',',':'))
    return hashlib.sha256(data.encode()).hexdigest()

def preview(source):
    """Local subset MathML preview and explicit transformation report."""
    from .render import render_or_source
    d=compile_delivery(source)
    local=_preview_formulas(d,render_or_source)
    diagnostics=[{'severity':'warning','code':t.code,'start':t.start,'end':t.end,'message':'Explicit scientific transformation; original source retained.'} for t in d.transformations]
    diagnostics.extend({'severity':'info','code':'local_preview_fallback','start':d.document.nodes[i].start,'end':d.document.nodes[i].end,'message':p['reason']} for (i,_),p in zip(d.resolved_formulas,local) if p['kind']=='source')
    advisory=analyze(source,d)
    unified=_unified_diagnostics(d,diagnostics,advisory)
    return {'schema':d.document.schema_version,'compatibility_version':'1.1','document_profile':PROFILE,'labels':dict(d.labels),'macro_names':list(d.macro_names),'consent_digest':consent_digest(d),'source_preserved':True,'blocks':d.payload['blocks'],'is_rtl':d.payload['is_rtl'],
            'transformations':[{'start':t.start,'end':t.end,'code':t.code,'original':t.original,'output':t.output} for t in d.transformations],
            'local_preview':local,'diagnostics':diagnostics[:200],'diagnostics_total':len(diagnostics),'diagnostics_truncated':len(diagnostics)>200,
            'analysis':advisory,'unified_diagnostics':unified,'visual_rendering':'local_mathml_subset_not_telegram_equivalence'}


def _preview_formulas(delivery, renderer):
    remaining=4096
    out=[]
    for i,expr in delivery.resolved_formulas:
        if len(expr)>remaining:
            out.append({'kind':'source','source':expr,'reason':'Local preview resource budget exceeded.'})
        else:
            remaining-=len(expr); out.append(renderer(expr,extended=True))
        n=delivery.document.nodes[i]
        out[-1].update({'original_expression':n.value,'start':n.start,'end':n.end,'resolved_expression':expr})
    return out


def _unified_diagnostics(delivery, delivery_reports, advisory):
    """One bounded display stream; retain legacy fields for callers.
    Counts include diagnostics omitted by either prior cap. Transformation
    details and dependency tables are separate, not diagnostics.
    """
    from bisect import bisect_right
    nodes=delivery.document.nodes
    starts=[n.start for n in nodes]
    counts={}; visible=[]
    # Delivery warnings have priority; advisory reports stay in source order.
    for report in [*delivery_reports,*advisory['diagnostics']]:
        pos=report.get('start')
        idx=bisect_right(starts,pos)-1 if isinstance(pos,int) else -1
        formula=idx>=0 and nodes[idx].kind in ('inline','display') and pos<nodes[idx].end
        if formula and counts.get(idx,0)>=MAX_FORMULA_REPORTS:continue
        if len(visible)>=MAX_MESSAGE_REPORTS:break
        if formula:counts[idx]=counts.get(idx,0)+1
        visible.append(report)
    total=len(delivery_reports)+advisory['diagnostics_total']
    return {'profile':'unified-diagnostics-1.0','diagnostics':visible,'diagnostics_total':total,'diagnostics_truncated':total>len(visible),'reports_per_formula':MAX_FORMULA_REPORTS,'reports_per_message':MAX_MESSAGE_REPORTS}
