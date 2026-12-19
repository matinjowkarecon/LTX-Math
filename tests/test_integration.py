import unittest, json, zlib
import test_cloud
import entry
from telegram_widgets import widget_for

class WidgetTests(unittest.TestCase):
    def test_widget_budgets(self):
        for k in ('fraction','matrix','steps'):
            for lang in ('fa','en'):
                with self.subTest(k=k,lang=lang):
                    html=widget_for(k,lang);self.assertLessEqual(len(html.encode()),32768);self.assertLessEqual(len(zlib.compress(html.encode(),9)),4096)
                    self.assertNotIn('fetch(',html);self.assertNotIn('eval(',html);self.assertIn('https://t.me/ltxmathbot?start=math',html)
    def test_invalid_widget(self):
        with self.assertRaises(KeyError):widget_for('bad','en')

class Integration(unittest.IsolatedAsyncioTestCase):
    asyncSetUp=test_cloud.CloudTest.asyncSetUp;asyncTearDown=test_cloud.CloudTest.asyncTearDown;call=test_cloud.CloudTest.call
    async def private(self,text,n=1,uid=42,**extra):
        return await self.call('/telegram/webhook',{'update_id':n,'message':{'message_id':n,'from':{'id':uid,'language_code':'en'},'chat':{'id':uid,'type':'private'},'text':text,**extra}},self.hook)
    async def status(self,key='x'*40,origin=None):
        return await self.call('/operator/status','key='+key,{'content-type':'application/x-www-form-urlencoded','origin':origin or self.worker.env.BASE_URL})
    async def test_method_default(self):
        await self.private('/method latex');self.assertEqual(await self.store.preference(42,'method',''),'latex');self.assertIn('Settings',self.calls[-1][1]['text']);await self.private('/start',2);url=self.calls[-1][1]['reply_markup']['inline_keyboard'][0][0]['web_app']['url'];self.assertEqual((await self.store.get('ticket',url.split('=')[-1]))[1],'=')
        await self.private('/math',3);url=self.calls[-1][1]['reply_markup']['inline_keyboard'][0][0]['web_app']['url'];self.assertEqual((await self.store.get('ticket',url.split('=')[-1]))[1],'')
        await self.private('/method visual',4);self.assertEqual(await self.store.preference(42,'method',''),'visual')
    async def test_method_invalid(self):
        await self.private('/method secret');self.assertEqual(await self.store.preference(42,'method','visual'),'visual')
    async def test_preference_owner(self):
        await self.store.set_preference(99,'method','latex');self.assertEqual(await self.store.preference(42,'method','visual'),'visual')
    async def test_disable_management_clears_owner(self):
        await self.store.remember_sent(42,'42:1',{'source':'mine'});await self.store.remember_sent(99,'99:1',{'source':'other'});await self.private('/management off');self.assertIsNone(await self.store.get('sent','42:1'));self.assertIsNotNone(await self.store.get('sent','99:1'))
        await self.private('/source',2,reply_to_message={'message_id':1});self.assertIn('disabled',self.calls[-1][1]['text'])
    async def test_management_no_new_record(self):
        await self.store.set_preference(42,'management','off')
        async def fake(token,method,**kw):self.calls.append((method,kw));return {'chat':{'id':42,'type':'private'},'message_id':13}
        entry.api=fake;await self.private('=1/2');self.assertIsNone(await self.store.get('sent','42:13'));self.assertEqual(self.calls[-1][0],'sendRichMessage')
    async def test_onboarding_return(self):
        await self.private('/start');a=self.calls[-1][1]['text'];await self.private('/start',2);b=self.calls[-1][1]['text'];self.assertEqual(a,b);self.assertIn("Developed by Matin Jowkar",b);self.assertEqual(len(self.calls),2)
    async def test_sample_callback(self):
        q={'id':'q','from':{'id':42},'message':{'message_id':1,'chat':{'type':'private','id':42}},'data':'ltx:sample'}
        await self.call('/telegram/webhook',{'update_id':1,'callback_query':q},self.hook);self.assertEqual([x[0] for x in self.calls],['answerCallbackQuery','sendRichMessage'])
    async def test_widgets(self):
        for n,k in enumerate(('fraction','matrix','steps'),1):
            await self.private('/widget '+k,n);method,p=self.calls[-1];self.assertEqual(method,'sendRichMessage');self.assertIn('reply_markup',p);self.assertTrue(p['rich_message']['blocks'])
    async def test_feedback_no_content(self):
        await self.private('/feedback secret');await self.private('/feedback keyboard',2);r=await self.status();self.assertEqual(r.data['counts']['feedback_keyboard'],1);self.assertNotIn('secret',str(list(self.db.db.execute('SELECT data FROM ltx_temp'))));self.assertEqual(r.data['counts']['feedback_other'],0)
    async def test_metrics_duplicate(self):
        await self.private('/start');await self.private('/start');r=await self.status();self.assertEqual(r.data['counts']['handled'],1)
    async def test_metrics_rate_limit(self):
        async def fail(*a,**kw):raise entry.TelegramRejected(True)
        entry.api=fail;await self.private('/start');r=await self.status();self.assertEqual(r.data['counts']['rate_limited'],1);self.assertEqual(r.data['counts']['handled'],0)
    async def test_metrics_unknown(self):
        async def fail(*a,**kw):raise RuntimeError('private diagnostic')
        entry.api=fail;await self.private('/start');r=await self.status();self.assertEqual(r.data['counts']['unconfirmed'],1);self.assertNotIn('private diagnostic',json.dumps(r.data))
    async def test_status_protected(self):
        self.assertEqual((await self.status('bad')).status,403);self.assertEqual((await self.status(origin='https://bad.example')).status,403)
    async def test_status_readonly(self):
        r=await self.status();self.assertEqual(r.status,200);self.assertFalse(self.calls);self.assertTrue(all(v==0 for v in r.data['counts'].values()))
    async def test_privacy_description(self):
        await self.private('/privacy');self.assertIn('aggregate',self.calls[-1][1]['text'])
