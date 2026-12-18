#!/usr/bin/env python3
"""Offline tests of the supplied Python snapshot. No Worker or Telegram I/O."""
import argparse,asyncio,hashlib,hmac,json,pathlib,sqlite3,sys,time,types,urllib.parse,unittest
ROOT=pathlib.Path(__file__).resolve().parent
P=argparse.ArgumentParser();P.add_argument('--tree',choices=['baseline','candidate'],default='candidate');P.add_argument('--payloads',action='store_true');A=P.parse_args();sys.path.insert(0,str(ROOT.parent/'src'))
workers=types.ModuleType('workers');workers.WorkerEntrypoint=type('WorkerEntrypoint',(),{});workers.Response=type('Response',(),{})
async def no_network(*a,**kw):raise AssertionError('Network prohibited in offline tests')
workers.fetch=no_network;sys.modules['workers']=workers
import message,scientific_rich,telegram_ux,telegram_delivery,security,message_lifecycle,entry
from scientific_core import Invalid,compile_delivery,preview
from scientific_core.rich_text import valid_url
class DB:
 def __init__(self):self.conn=sqlite3.connect(':memory:');self.conn.row_factory=sqlite3.Row
 def prepare(self,sql):return Statement(self,sql,())
class Statement:
 def __init__(self,db,sql,args):self.db=db;self.sql=sql;self.args=args
 def bind(self,*args):return Statement(self.db,self.sql,args)
 async def run(self):self.db.conn.execute(self.sql,self.args);self.db.conn.commit()
 async def first(self,key=None):
  row=self.db.conn.execute(self.sql,self.args).fetchone();self.db.conn.commit();return None if row is None else row[key] if key else dict(row)
def signed(uid=123,stamp=1000,extra=None):
 token='synthetic-key';fields={'auth_date':str(stamp),'user':json.dumps({'id':uid})};fields.update(extra or {});key=hmac.new(b'WebAppData',token.encode(),hashlib.sha256).digest();check='\n'.join(f'{k}={v}' for k,v in sorted(fields.items()));fields['hash']=hmac.new(key,check.encode(),hashlib.sha256).hexdigest();return urllib.parse.urlencode(fields),token
formulae=[r'x^2',r'\frac{3}{5}',r'\sqrt[3]{8}',r'\int_0^1 x^2\,dx',r'\begin{pmatrix}1&0\\0&1\end{pmatrix}',r'\sum_{k=1}^n k',r'\alpha+\beta\leq\infty',r'\left(\frac{x}{y}\right)',r'\binom{n}{k}',r'\text{GDP}',r'\partial f/\partial x',r'\mathbb{E}[X]']
long='\n'.join('$'+('x+'*600)+'x$' for _ in range(10))
rich='!ltxdoc\n::heading 2 Title\n'+long+'\n::proof Calculation\n$x^2$\n::end'
parts={'parts':[{'type':'math','kind':'raw','fields':{'expr':'x+'*600+'x'},'display':True} for _ in range(10)]}
samples=[{'source':f'فارسی $'+f+'$ English'} for f in formulae]+[{'source':scientific_rich.EXAMPLE},{'source':long},{'source':rich},parts,{'source':'!rich\n[[b]]Bold [[i]]italic[[/i]][[/b]] $x^2$'}, {'source':'!rich\n[[b]][[i]][[u]][[s]][[sub]][[sup]]x[[/sup]][[/sub]][[/s]][[/u]][[/i]][[/b]]'}]
if A.payloads:
 print(json.dumps([scientific_rich.compile_message(x)['payload'] for x in samples],ensure_ascii=False,sort_keys=True));sys.exit(0)
class Pure(unittest.TestCase):
 def test_all_modules_compile(self):
  for f in (ROOT.parent/'src').rglob('*.py'):
   with self.subTest(file=f.name):compile(f.read_text(),str(f),'exec')
 def test_math(self):
  for f in formulae:
   with self.subTest(formula=f):
    p=message.raw_message('$'+f+'$');self.assertEqual(p['payload']['blocks'][0]['text']['expression'],f);self.assertEqual(p['local_preview'][0]['source'],f)
 def test_structured(self):
  for sample in samples:
   with self.subTest(sample=str(sample)[:30]):
    out=scientific_rich.compile_message(sample);telegram_delivery.checked(out)
 def test_quick(self):
  for text,expr in [('=۱/۲',r'\frac{1}{2}'),('=sqrt(x)',r'\sqrt{x}'),('=x<=2',r'x\leq 2')]:
   with self.subTest(text=text):self.assertEqual(telegram_ux.compile_input(text)['payload']['blocks'][0]['text']['expression'],expr)
 def test_invalid(self):
  for text in [r'$\input{x}$',r'$\frac{1}{}$',r'$\left(x$',r'$\frac{1}{2$',r'$x%y$', '$'+('{'*65)+'x'+('}'*65)+'$', 'x'*32769]:
   with self.subTest(text=text[:30]),self.assertRaises(Invalid):message.raw_message(text)
 def test_url(self):
  for u,valid in [('https://example.org/a?x=1',True),('http://example.org',True),('javascript:alert(1)',False),('https://user@example.org',False),('https://example.org:99999',False),('https://example.org/\n',False)]:
   with self.subTest(url=u):self.assertEqual(valid_url(u),valid)
 def test_auth(self):
  s,key=signed();self.assertEqual(security.validated_uid(s,key,now=1000),123)
  for bad,k,now in [(s,key+'wrong',1000),(s+'&auth_date=1000',key,1000),(s,key,2801),(s,key,969),(s.replace('123','124'),key,1000),(signed(True)[0],key,1000)]:
   with self.subTest(case=bad[:15]),self.assertRaises(security.AuthError):security.validated_uid(bad,k,now=now)
 def test_source_chunks(self):
  s='😀الفx'*4000;chunks=message_lifecycle.source_chunks(s);self.assertEqual(''.join(chunks),s);self.assertTrue(all(len(x.encode('utf-16-le'))//2<=3900 for x in chunks))
 def test_preview_budget(self):
  if A.tree=='baseline':self.skipTest('new candidate invariant')
  for x in [{'source':long},{'source':rich},parts]:
   with self.subTest(kind=list(x)): 
    out=scientific_rich.compile_message(x);local=out['local_preview'];self.assertLessEqual(sum(len(p['source']) for p in local if p['kind']=='mathml'),4096);self.assertGreater(sum(p['kind']=='source' for p in local),0);self.assertEqual(len(local),11 if x.get('source')==rich else 10)
 def test_nested_list_bound(self):
  if A.tree=='baseline':self.skipTest('new candidate invariant')
  x='x'
  for _ in range(18):x=[x]
  with self.assertRaises(Invalid):telegram_delivery.metrics({'blocks':[{'type':'paragraph','text':x}]})
class StoreTests(unittest.IsolatedAsyncioTestCase):
 async def asyncSetUp(self):self.db=DB();await entry.schema(self.db);self.store=entry.Store(self.db)
 async def test_store_cycle(self):
  s=self.store;k=await s.put('inline_ticket',123,'seed');self.assertEqual(await s.get('ticket',k),('123','seed'));self.assertEqual(await s.put('inline_ticket',123,'seed'),k);await s.activate_ticket(999,k);self.assertIsNotNone(await s.get('inline_ticket',k));await s.activate_ticket(123,k);self.assertIsNone(await s.get('inline_ticket',k));self.assertEqual(await s.get('ticket',k),('123','seed'));await s.clear_drafts(999);self.assertIsNotNone(await s.get('ticket',k));await s.clear_drafts(123);self.assertIsNone(await s.get('ticket',k))
 async def test_claim_metrics(self):
  s=self.store;self.assertTrue(await s.claim(10));self.assertFalse(await s.claim(10));await s.count_metric('handled');await s.count_metric('handled');await s.count_metric('not-a-metric');self.assertEqual((await s.metrics_today())['handled'],2)
 async def test_preferences_and_retention(self):
  s=self.store;await s.set_language(123,'fa');self.assertEqual(await s.language(123,'en'),'fa');await s.set_language(123,'auto');self.assertEqual(await s.language(123,'en'),'en');await s.remember_sent(123,'123:1',{'source':'x','payload':{}});self.assertIsNotNone(await s.get('sent','123:1'));await s.set_preference(123,'management','off');self.assertIsNone(await s.get('sent','123:1'));await s.remember_sent(123,'123:2',{'source':'x','payload':{}});self.assertIsNone(await s.get('sent','123:2'));await s.set_preference(123,'management','on');await s.remember_sent(123,'123:2',{'source':'x','payload':{}});self.assertTrue(await s.consume_sent(123,'123:2',{'source':'x','payload':{}}));self.assertFalse(await s.consume_sent(123,'123:2',{'source':'x','payload':{}}))
if __name__=='__main__':unittest.main(argv=[sys.argv[0]],verbosity=2)
