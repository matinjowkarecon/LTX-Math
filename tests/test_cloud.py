import asyncio, importlib, json, sqlite3, sys, time, types, unittest
from pathlib import Path
class Response:
    def __init__(self,data,status=200,headers=None):self.data=data;self.status=status;self.headers=headers
    @classmethod
    def json(cls,data,**kwargs):return cls(data,**kwargs)
class WorkerEntrypoint:pass
async def unexpected(*args,**kwargs):raise AssertionError('unexpected network')
sys.modules['workers']=types.SimpleNamespace(WorkerEntrypoint=WorkerEntrypoint,Response=Response,fetch=unexpected)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import entry
class Statement:
    def __init__(self,db,sql):self.db=db;self.sql=sql;self.args=()
    def bind(self,*args):self.args=args;return self
    async def run(self):self.db.execute(self.sql,self.args);return {'success':True}
    async def first(self,col=None):
        r=self.db.execute(self.sql,self.args).fetchone()
        return None if r is None else (r[col] if col else dict(r))
class DB:
    def __init__(self):self.db=sqlite3.connect(':memory:');self.db.row_factory=sqlite3.Row
    def prepare(self,sql):return Statement(self.db,sql)
class Req:
    def __init__(self,path,data=None,headers=None,method='POST'):
        self.url='https://ltx-math-private.matinjowkar8.workers.dev'+path;self.data=data;self.headers=headers or {};self.method=method
    async def text(self):return self.data if isinstance(self.data,str) else json.dumps(self.data)
class CloudTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.db=DB();self.store=entry.Store(self.db);await entry.schema(self.db);await self.store.set_username('ltxmathbot');self.calls=[]
        self.worker=entry.Default();self.worker.env=types.SimpleNamespace(DB=self.db,BOT_TOKEN='123:fake-token',OPERATOR_KEY='x'*40,ALLOWED_USERS='42',BASE_URL='https://example.invalid',BOT_USERNAME='ltxmathbot')
        async def fake_api(token,method,**payload):
            self.calls.append((method,payload));return {'username':'ltxmathbot'} if method=='getMe' else {'url':self.worker.env.BASE_URL+'/telegram/webhook'} if method=='getWebhookInfo' else True
        self.old=entry.api;entry.api=fake_api
        self.json={'content-type':'application/json'}
        self.hook={'x-telegram-bot-api-secret-token':entry.hook_secret(self.worker.env.BOT_TOKEN,self.worker.env.OPERATOR_KEY)}
    async def asyncTearDown(self):entry.api=self.old;self.db.db.close()
    async def call(self,path,data,headers=None):return await self.worker.fetch(Req(path,data,headers if headers is not None else self.json))
    async def test_health(self):self.assertEqual((await self.worker.fetch(Req('/health',method='GET'))).status,200)
    async def test_missing_config(self):
        self.worker.env.ALLOWED_USERS='';self.assertEqual((await self.call('/api/open',{})).status,503)
    async def test_setup_wrong_secret(self):
        r=await self.call('/operator/setup','key=no',{'origin':self.worker.env.BASE_URL,'content-type':'application/x-www-form-urlencoded'});self.assertEqual(r.status,403);self.assertFalse(self.calls)
    async def test_setup(self):
        r=await self.call('/operator/setup','key='+'x'*40,{'origin':self.worker.env.BASE_URL,'content-type':'application/x-www-form-urlencoded'});self.assertEqual(r.status,200,r.data);self.assertEqual(r.data.get('bot'),'@ltxmathbot');self.assertTrue(r.data['webhook_configured']);self.assertEqual([c[0] for c in self.calls],['getMe','setWebhook','getWebhookInfo'])
    async def test_setup_rejects_wrong_bot(self):
        async def wrong_bot(token,method,**payload):
            self.calls.append((method,payload))
            return {'username':'other_math_bot'}
        entry.api=wrong_bot
        r=await self.call('/operator/setup','key='+'x'*40,{'origin':self.worker.env.BASE_URL,'content-type':'application/x-www-form-urlencoded'})
        self.assertEqual(r.status,503)
        self.assertEqual(r.data.get('stage'),'telegram_getMe')
        self.assertFalse(r.data.get('webhook_configured',False))
        self.assertEqual([c[0] for c in self.calls],['getMe'])
    async def test_hook_wrong_secret(self):
        self.assertEqual((await self.call('/telegram/webhook',{'update_id':1},{})).status,403);self.assertFalse(self.calls)
    async def test_duplicate(self):
        u={'update_id':7,'message':{'from':{'id':42},'chat':{'id':42,'type':'private'},'text':'/start'}}
        for i in range(2):self.assertEqual((await self.call('/telegram/webhook',u,self.hook)).status,200)
        self.assertEqual(len(self.calls),1)
    async def test_inline_handoff(self):
        u={'update_id':8,'inline_query':{'from':{'id':42},'id':'123','query':''}}
        await self.call('/telegram/webhook',u,self.hook);ticket=self.calls[-1][1]['button']['web_app']['url'].split('=')[1]
        r=await self.call('/api/open',{'ticket':ticket});self.assertEqual(r.data['username'],'ltxmathbot')
        m={'ticket':ticket,'message':{'parts':[{'type':'math','kind':'raw','fields':{'expr':r'\frac{\sqrt{x^2+1}}{2}'},'display':False}]}}
        p=await self.call('/api/preview',m);self.assertEqual(p.status,200)
        r=await self.call('/api/draft',m);self.assertEqual(r.status,200);query=r.data['query']
        u['update_id']=9;u['inline_query']['query']=query
        await self.call('/telegram/webhook',u,self.hook);self.assertEqual(self.calls[-1][1]['results'][0]['input_message_content']['rich_message'],p.data['payload'])
    async def test_unauthorized(self):
        u={'update_id':8,'inline_query':{'from':{'id':99},'id':'123','query':'x'}};await self.call('/telegram/webhook',u,self.hook);self.assertTrue(self.calls[-1][1]['results']);ticket=await self.store.put('ticket',99,'public seed');self.assertEqual((await self.call('/api/open',{'ticket':ticket})).data['seed'],'public seed');self.assertEqual((await self.call('/api/open',{'ticket':'A'*32})).status,400)
    async def test_expiry_cleanup(self):
        k=await self.store.put('ticket',42,'');self.db.db.execute('update ltx_temp set expires=? where k=?',(int(time.time())-1,k));self.assertIsNone(await self.store.get('ticket',k));await entry.cleanup(self.db);self.assertEqual(self.db.db.execute('select count(*) from ltx_temp where k=?',(k,)).fetchone()[0],0)
    async def test_origin(self):
        self.assertEqual((await self.call('/api/open',{}, {'origin':'https://evil.example','content-type':'application/json'})).status,403)
    async def test_owner_cap(self):
        for _ in range(35):await self.store.put('ticket',42,'')
        self.assertEqual(self.db.db.execute("select count(*) from ltx_temp where kind='ticket'").fetchone()[0],32)
    async def test_unknown_send_no_repeat(self):
        async def fail(*a,**kw):self.calls.append(a);raise RuntimeError('unknown')
        entry.api=fail;u={'update_id':9,'message':{'from':{'id':42},'chat':{'id':42,'type':'private'},'text':'/start'}}
        for _ in range(2):await self.call('/telegram/webhook',u,self.hook)
        self.assertEqual(len(self.calls),1)
