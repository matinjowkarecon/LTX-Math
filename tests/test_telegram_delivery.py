"""Delivery gates with actual compiler, real SQLite, and mocked Telegram."""
import unittest,time
from telegram_delivery import checked,metrics,split_payload
from telegram_ux import compile_input,seed_for,describe_payload
from scientific_core import Invalid
import test_cloud,entry

def payload(*texts):return {'blocks':[{'type':'paragraph','text':x} for x in texts],'is_rtl':False}
class PureDelivery(unittest.TestCase):
    def test_payload_metrics(self):
        p=payload(['سلام😀',{'type':'url','text':'abc','url':'https://example.org'}, {'type':'mathematical_expression','expression':'x^2'}]);self.assertEqual(metrics(p),{'characters':11,'blocks':1})
    def test_exact_limit(self):self.assertEqual(checked({'payload':payload('x'*32768)})['payload']['blocks'][0]['text'],'x'*32768)
    def test_over_limit(self):
        with self.assertRaises(Invalid):checked({'payload':payload('x'*32769)})
    def test_block_limit(self):
        with self.assertRaises(Invalid):checked({'payload':payload(*['x']*501)})
    def test_depth_limit(self):
        x='a'
        for _ in range(17):x={'type':'bold','text':x}
        with self.assertRaises(Invalid):metrics(payload(x))
    def test_unknown_shape(self):
        with self.assertRaises(Invalid):metrics({'blocks':[{'type':'table'}]})
    def test_split_lossless(self):
        p=compile_input('One\n$$x^2$$\nTwo\n$$y^3$$')['payload'];q=split_payload(p,characters=5,blocks=2);self.assertEqual([b for x in q for b in x['blocks']],p['blocks']);self.assertTrue(all(metrics(x)['characters']<=5 for x in q))
    def test_split_block_cap(self):self.assertEqual([len(x['blocks']) for x in split_payload(payload(*['x']*161))],[80,80,1])
    def test_no_split_block(self):
        with self.assertRaises(Invalid):split_payload(payload('a'*3501))
    def test_quick_comparison(self):
        for s in ('=x>=2','=x<=2','=x!=2'):
            p=compile_input(s)['payload'];self.assertEqual(compile_input(seed_for(s))['payload'],p)
        self.assertIn(r'\geq',describe_payload(compile_input('=x>=2')['payload'],'en'))
    def test_preview_no_url_leak(self):self.assertNotIn('secret',describe_payload(payload({'type':'url','text':'label','url':'https://example.org/secret'}),'en'))

class DeliveryTest(unittest.IsolatedAsyncioTestCase):
    asyncSetUp=test_cloud.CloudTest.asyncSetUp;asyncTearDown=test_cloud.CloudTest.asyncTearDown;call=test_cloud.CloudTest.call
    async def push(self,kind,obj,n=1):return await self.call('/telegram/webhook',{'update_id':n,kind:obj},self.hook)
    async def inline(self,s,n=1):
        await self.push('inline_query',{'id':'q','from':{'id':42,'language_code':'en'},'query':s},n);return self.calls[-1][1]
    async def private(self,s,n=1,mid=None):
        m={'from':{'id':42,'language_code':'en'},'chat':{'id':42,'type':'private'},'text':s,'message_id':n}
        if mid:m['reply_to_message']={'message_id':mid}
        return await self.push('message',m,n)
    async def test_reuse_inline_seed(self):
        a=await self.inline('=1/2');b=await self.inline('=1/2',2);self.assertEqual(a['button']['web_app']['url'],b['button']['web_app']['url'])
    async def test_inline_churn_does_not_evict_open(self):
        old=await self.store.put('ticket',42,'old');k=(await self.inline('=1/2'))['button']['web_app']['url'].split('=')[-1];self.assertEqual((await self.call('/api/open',{'ticket':k})).status,200);self.assertIsNone(await self.store.get('inline_ticket',k))
        for n in range(70):await self.store.put('inline_ticket',42,str(n))
        self.assertEqual((await self.store.get('ticket',old))[1],'old');self.assertEqual((await self.store.get('ticket',k))[1],r'=\frac{1}{2}')
        self.assertEqual(self.db.db.execute("SELECT count(*) FROM ltx_temp WHERE kind='inline_ticket'").fetchone()[0],64)
    async def test_activation_preserves_expiry(self):
        k=await self.store.put('inline_ticket',42,'hi');expiry=int(time.time())+300;self.db.db.execute('UPDATE ltx_temp SET expires=? WHERE k=?',(expiry,k));await self.call('/api/open',{'ticket':k});self.assertEqual(self.db.db.execute('SELECT expires FROM ltx_temp WHERE k=?',(k,)).fetchone()[0],expiry)
    async def test_activation_wrong_owner(self):
        k=await self.store.put('inline_ticket',99,'secret');await self.store.activate_ticket(42,k);self.assertEqual((await self.store.get('inline_ticket',k))[0],'99');self.assertEqual((await self.store.get('inline_ticket',k))[0],'99');self.assertEqual((await self.call('/api/open',{'ticket':k})).status,200);self.assertEqual((await self.store.get('ticket',k))[0],'99')
    async def test_clear_new_pools(self):
        a=await self.store.put('guest_seed',42,'a');b=await self.store.put('inline_ticket',42,'b');other=await self.store.put('guest_seed',99,'c');await self.store.clear_drafts(42);self.assertIsNone(await self.store.get('guest_seed',a));self.assertIsNone(await self.store.get('inline_ticket',b));self.assertIsNotNone(await self.store.get('guest_seed',other))
    async def test_inline_completion(self):
        for n,s in enumerate(('=sqrt(',r'=\frac{'),1):
            p=await self.inline(s,n);self.assertEqual(len(p['results']),1);self.assertIn('optional',p['results'][0]['title']);self.assertIn('button',p)
    async def test_inline_warning(self):
        p=await self.inline('x'*220);self.assertIn('Near inline limit',p['button']['text']);self.assertEqual(len(p['results']),1)
    async def test_guest_continue(self):
        m={'from':{'id':42,'language_code':'en'},'text':'@ltxmathbot =','guest_query_id':'g'};await self.push('guest_message',m);p=self.calls[-1][1]['result'];url=p['reply_markup']['inline_keyboard'][0][0]['url'];arg=url.split('=')[-1];self.assertNotIn('=',arg);await self.private('/start '+arg,2);ticket=self.calls[-1][1]['reply_markup']['inline_keyboard'][0][0]['web_app']['url'].split('=')[-1];self.assertEqual((await self.store.get('ticket',ticket))[1],'=')
    async def test_guest_wrong_owner(self):
        k=await self.store.put('guest_seed',99,'private');await self.private('/start g_'+k);self.assertNotIn('reply_markup',self.calls[-1][1]);self.assertNotIn('private',self.calls[-1][1]['text'])
    async def test_guest_expired(self):
        k=await self.store.put('guest_seed',42,'private');self.db.db.execute('UPDATE ltx_temp SET expires=0 WHERE k=?',(k,));await self.private('/start g_'+k);self.assertNotIn('reply_markup',self.calls[-1][1])
    async def test_native_sample(self):
        await self.private('/sample');self.assertEqual(self.calls[-1][0],'sendRichMessage');self.assertEqual(self.calls[-1][1]['rich_message']['blocks'][0]['type'],'mathematical_expression')
    async def test_split_confirmation(self):
        p=payload('a'*2000,'b'*2000);await self.store.remember_sent(42,'42:10',{'source':'a'*2000+'\n'+'b'*2000,'payload':p});await self.private('/split',1,10);self.assertEqual(self.calls[-1][0],'sendMessage');self.assertIn('2 exact parts',self.calls[-1][1]['text']);old=entry.api
        async def fake(token,method,**kw):
            if method=='sendRichMessage':self.calls.append((method,kw));return {'chat':{'id':42,'type':'private'},'message_id':100+len(self.calls)}
            return await old(token,method,**kw)
        entry.api=fake;await self.private('/split confirm',2,10);self.assertEqual([b for method,kw in self.calls if method=='sendRichMessage' for b in kw['rich_message']['blocks']],p['blocks']);self.assertIn('All 2 parts confirmed',self.calls[-1][1]['text'])
    async def test_split_uncertain_stops(self):
        p=payload('a'*2000,'b'*2000,'c'*2000);await self.store.remember_sent(42,'42:10',{'source':'long','payload':p});old=entry.api;attempts=[]
        async def fake(token,method,**kw):
            if method=='sendRichMessage':
                attempts.append(kw)
                if len(attempts)==2:raise RuntimeError('unknown')
                return {'chat':{'id':42,'type':'private'},'message_id':100}
            return await old(token,method,**kw)
        entry.api=fake;await self.private('/split confirm',1,10);await self.private('/split confirm',1,10);self.assertEqual(len(attempts),2);self.assertIn('1 of 3 confirmed',self.calls[-1][1]['text'])
