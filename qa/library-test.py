"""Verify actual compiler + delivery + local MathML for every catalog example and filled template, inline and block, visual and raw source."""
import pathlib,sys,json,re,collections
HERE=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(pathlib.Path(sys.argv[1])/'src'))
from scientific_rich import compile_message
from scientific_core import Invalid
from scientific_core.model import COMMANDS,DENIED
from telegram_delivery import checked
D=json.loads((HERE/'catalog.json').read_text());items=D['items'];count=0;errors=[]
assert len({x['id'] for x in items})==len(items)
assert not COMMANDS.intersection(DENIED)
def verify(source):
    global count
    for block in (False,True):
        delm='$$' if block else '$'
        for m in ({'parts':[{'type':'math','kind':'raw','fields':{'expr':source},'display':block}]},{'source':delm+source+delm}):
            r=checked(compile_message(m));atom=r['payload']['blocks'][0];atom=atom if block else atom['text'];assert atom['expression']==source,(source,atom);assert r['local_preview'][0]['kind']=='mathml',(source,r['local_preview']);count+=1
for t in items:
    for typ,s in [('example',t['example']),('filled',re.sub(r'#[0?@]','x',t['template']).strip())]:
        try:verify(s)
        except Exception as e:errors.append((t['id'],typ,str(e)))
# Existing security boundaries remain in force.
for cmd in ('input','include','write','openout','href','url','htmlClass','require','includegraphics','def','catcode','directlua','unknownLTXcommand'):
    try:compile_message({'source':'$\\'+cmd+'{x}$'});raise AssertionError('Unexpected acceptance '+cmd)
    except Invalid:pass
if errors:print(json.dumps(errors,ensure_ascii=False,indent=2));raise SystemExit(1)
print(f'PASS {len(items)} catalog entries, {count} exact visual/source inline/block compiler + MathML checks, 13 negative safety cases')
print('Group inventory:',json.dumps(dict(collections.Counter(x['group'] for x in items)),ensure_ascii=False))
