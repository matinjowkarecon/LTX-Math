"""Confirmed private Telegram send/edit fixtures with real SQLite/compiler."""
import unittest, time
import test_cloud, entry
from message_lifecycle import source_chunks, sent_record, sent_key
from telegram_ux import compile_input
from scientific_core import Invalid

class LifecyclePure(unittest.TestCase):
    def test_unicode_exact_chunks(self):
        s='  '+('α😀\\frac{x}{y}\n'*900)+'  '
        chunks=source_chunks(s);self.assertEqual(''.join(chunks),s);self.assertTrue(all(len(c.encode('utf-16-le'))//2<=3900 for c in chunks))
    def test_empty_source(self):
        with self.assertRaises(Invalid):source_chunks('')
    def test_unconfirmed_send(self):
        for r in (True,{}, {'chat':{'id':99,'type':'private'},'message_id':1}, {'chat':{'id':42,'type':'group'},'message_id':1}, {'chat':{'id':42,'type':'private'},'message_id':True}):self.assertIsNone(sent_record(42,r,'x',{}))
    def test_key(self):
        self.assertEqual(sent_key(42,10),'42:10')
        with self.assertRaises(Invalid):sent_key(42,False)

class LifecycleTest(unittest.IsolatedAsyncioTestCase):
    asyncSetUp=test_cloud.CloudTest.asyncSetUp;asyncTearDown=test_cloud.CloudTest.asyncTearDown;call=test_cloud.CloudTest.call
    async def push(self,text,update_id=1,mid=None,uid=42,chat_type='private'):
        m={'from':{'id':uid,'language_code':'fa'},'chat':{'id':uid if chat_type=='private' else -100,'type':chat_type},'text':text,'message_id':update_id}
        if mid is not None:m['reply_to_message']={'message_id':mid,'chat':m['chat']}
        return await self.call('/telegram/webhook',{'update_id':update_id,'message':m},self.hook)
    async def install_api(self):
        async def fake(token,method,**payload):
            self.calls.append((method,payload));
            if method in ('sendRichMessage','editMessageText'):return {'message_id':payload.get('message_id',100+len(self.calls)), 'chat':{'id':payload['chat_id'],'type':'private'}}
            return True
        entry.api=fake
    async def sent(self,source='=1/2'):
        await self.install_api();r=await self.push(source);self.assertTrue(r.data['ok']);self.assertEqual(self.calls[-1][0],'sendRichMessage');return 101
    async def test_confirmed_send_records_exact_source(self):
        mid=await self.sent(' $x^2$ ');self.assertEqual((await self.store.get('sent',sent_key(42,mid)))[1]['source'],' $x^2$ ')
    async def test_source_reply(self):
        mid=await self.sent();await self.push('/source',2,mid);p=self.calls[-1][1];self.assertEqual(p['text'],'=1/2');self.assertEqual(p['reply_markup']['inline_keyboard'][0][0]['copy_text']['text'],'=1/2')
    async def test_no_source_without_reply(self):
        await self.sent();await self.push('/source',2);self.assertNotEqual(self.calls[-1][1]['text'],'=1/2')
    async def test_wrong_message_id(self):
        await self.sent();await self.push('/source',2,999);self.assertNotEqual(self.calls[-1][1]['text'],'=1/2')
    async def test_reuse_seed(self):
        mid=await self.sent();await self.push('/reuse',2,mid);url=self.calls[-1][1]['reply_markup']['inline_keyboard'][0][0]['web_app']['url'];self.assertEqual((await self.store.get('ticket',url.split('=')[-1]))[1],r'=\frac{1}{2}')
    async def test_duplicate_exact_payload(self):
        mid=await self.sent();original=self.calls[-1][1]['rich_message'];await self.push('/duplicate',2,mid);self.assertEqual(self.calls[-1][1]['rich_message'],original);self.assertEqual((await self.store.get('sent','42:102'))[1]['payload'],original)
    async def test_edit(self):
        mid=await self.sent();await self.push('/edit $x^3$',2,mid);method,p=self.calls[-1];self.assertEqual(method,'editMessageText');self.assertEqual(p['message_id'],mid);self.assertEqual(p['rich_message'],compile_input('$x^3$')['payload']);self.assertEqual((await self.store.get('sent',sent_key(42,mid)))[1]['source'],'$x^3$')
    async def test_edit_invalid_preserves(self):
        mid=await self.sent();await self.push('/edit =',2,mid);self.assertEqual(self.calls[-1][0],'sendMessage');self.assertEqual((await self.store.get('sent',sent_key(42,mid)))[1]['source'],'=1/2')
    async def test_unknown_edit_invalidates(self):
        mid=await self.sent();old=entry.api
        async def fake(token,method,**payload):
            if method=='editMessageText':self.calls.append((method,payload));raise RuntimeError('uncertain')
            return await old(token,method,**payload)
        entry.api=fake;await self.push('/edit $x^3$',2,mid);self.assertIsNone(await self.store.get('sent',sent_key(42,mid)));await self.push('/edit $x^3$',2,mid);self.assertEqual(sum(x[0]=='editMessageText' for x in self.calls),1)
    async def test_atomic_consume(self):
        mid=await self.sent();k=sent_key(42,mid);v=(await self.store.get('sent',k))[1];self.assertFalse(await self.store.consume_sent(99,k,v));self.assertTrue(await self.store.consume_sent(42,k,v));self.assertFalse(await self.store.consume_sent(42,k,v))
    async def test_group_source_ignored(self):
        mid=await self.sent();n=len(self.calls);await self.push('/source@ltxmathbot',2,mid,chat_type='supergroup');self.assertEqual(len(self.calls),n)
    async def test_unapproved_source_ignored(self):
        mid=await self.sent('PRIVATE_SENTINEL');n=len(self.calls);await self.push('/source',2,mid,uid=99);self.assertEqual(len(self.calls),n+1);self.assertEqual(self.calls[-1][1]['chat_id'],99);self.assertNotIn('PRIVATE_SENTINEL',str(self.calls[-1][1]));self.assertEqual((await self.store.get('sent','42:'+str(mid)))[1]['source'],'PRIVATE_SENTINEL')
    async def test_expired(self):
        mid=await self.sent();self.db.db.execute("UPDATE ltx_temp SET expires=? WHERE kind='sent'",(int(time.time())-1,));await self.push('/source',2,mid);self.assertNotEqual(self.calls[-1][1]['text'],'=1/2')
    async def test_clear_requires_confirmation(self):
        mid=await self.sent();await self.push('/cleardrafts',2);self.assertIsNotNone(await self.store.get('sent',sent_key(42,mid)))
    async def test_clear_scoped(self):
        mid=await self.sent();other=await self.store.put('draft',99,{'x':1});await self.push('/cleardrafts confirm',2);self.assertIsNone(await self.store.get('sent',sent_key(42,mid)));self.assertIsNotNone(await self.store.get('draft',other));self.assertEqual(self.db.db.execute("SELECT count(*) FROM ltx_temp WHERE uid='42' AND kind IN ('ticket','draft','sent')").fetchone()[0],0)
    async def test_language_persists_and_resets(self):
        await self.push('/language en');self.assertEqual(await self.store.language(42,'fa'),'en');await self.push('/help',2);self.assertIn('LTX Math help',self.calls[-1][1]['text']);self.assertIn('ltx:tutorial',str(self.calls[-1][1]['reply_markup']));await self.push('/language auto',3);self.assertEqual(await self.store.language(42,'fa'),'fa')
    async def test_sent_cap(self):
        for i in range(1,23):await self.store.remember_sent(42,sent_key(42,i),{'source':'x','payload':{}})
        self.assertEqual(self.db.db.execute("SELECT count(*) FROM ltx_temp WHERE kind='sent'").fetchone()[0],20);self.assertIsNone(await self.store.get('sent','42:1'))
    async def test_versions_restore(self):
        mid=await self.sent();await self.push('/edit $x^3$',2,mid);await self.push('/source 2',3,mid);self.assertEqual(self.calls[-1][1]['text'],'=1/2');await self.push('/restore 2',4,mid);v=(await self.store.get('sent','42:101'))[1];self.assertEqual(v['source'],'=1/2');self.assertEqual(v['payload'],compile_input('=1/2')['payload']);self.assertEqual(v['previous'][0]['source'],'$x^3$')
    async def test_compare(self):
        mid=await self.sent();await self.push('/edit $x^3$',2,mid);await self.push('/compare 2',3,mid);self.assertIn('selected',self.calls[-1][1]['text'])
    async def test_history_bound(self):
        mid=await self.sent()
        for i in range(2,10):await self.push(f'/edit $x^{i}$',i,mid)
        v=(await self.store.get('sent','42:101'))[1];self.assertEqual(len(v['previous']),4)
    async def test_formula_reuse(self):
        mid=await self.sent('Text $x^2$\n$$y^3$$');await self.push('/formula 2',2,mid);url=self.calls[-1][1]['reply_markup']['inline_keyboard'][0][0]['web_app']['url'];self.assertEqual((await self.store.get('ticket',url.split('=')[-1]))[1],'$$y^3$$')
    async def test_exact_block(self):
        mid=await self.sent('Text $x^2$\n$$y^3$$');p=self.calls[-1][1]['rich_message'];await self.push('/block 2',2,mid);self.assertEqual(self.calls[-1][1]['rich_message'],{**p,'blocks':[p['blocks'][1]]});self.assertIsNone(await self.store.get('sent','42:102'))
    async def test_bad_revision(self):
        mid=await self.sent();await self.push('/restore 2',2,mid);self.assertEqual(self.calls[-1][0],'sendMessage');self.assertEqual((await self.store.get('sent','42:101'))[1]['source'],'=1/2')
    async def test_canonical_quick_seed(self):
        from telegram_ux import seed_for
        from message import raw_message
        for s in ('=x^2','=sin(x)','=۱/۲','=sqrt(x)','=a/b/c'):
            with self.subTest(source=s):
                seed=seed_for(s);self.assertEqual(raw_message('$'+seed[1:]+'$')['payload'],compile_input(s)['payload'])
    async def test_fork_old_revision(self):
        mid=await self.sent();await self.push('/edit $x^3$',2,mid);await self.push('/fork 2',3,mid);url=self.calls[-1][1]['reply_markup']['inline_keyboard'][0][0]['web_app']['url'];self.assertEqual((await self.store.get('ticket',url.split('=')[-1]))[1],r'=\frac{1}{2}');self.assertEqual((await self.store.get('sent','42:101'))[1]['source'],'$x^3$')
    async def test_scientific_reply(self):
        mid=await self.sent();await self.push('/replymath =x^2',2,mid);method,p=self.calls[-1];self.assertEqual(method,'sendRichMessage');self.assertEqual(p['reply_parameters'],{'message_id':mid});self.assertEqual(p['rich_message'],compile_input('=x^2')['payload'])
