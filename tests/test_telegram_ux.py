"""Mock Telegram transport with real SQLite and real scientific compiler."""
import unittest, time, hmac, hashlib, json
from urllib.parse import urlencode
import test_cloud
from telegram_ux import quick_source, compile_input, command, WIDGET, UPDATES
from scientific_core import Invalid

class PureTelegram(unittest.TestCase):
    def test_quick(self):
        for a,b in [('=۱/۲',r'\frac{1}{2}'),('=sqrt(x)',r'\sqrt{x}'),('=x+1/2','x+1/2'),('=a/b/c','a/b/c'),('=x^2','x^2')]:
            with self.subTest(a=a):self.assertEqual(quick_source(a),b)
    def test_quick_raw(self):self.assertIsNone(quick_source(r'=\frac{x}{y}'))
    def test_quick_empty(self):
        with self.assertRaises(Invalid):quick_source('=')
    def test_compile(self):
        for s in ('=1/2','=sqrt(x)',r'=\frac{x}{y}','$x^2$'):
            with self.subTest(s=s):self.assertTrue(compile_input(s)['payload']['blocks'])
    def test_commands(self):
        self.assertEqual(command('/math@LTXMATHBOT =1/2','ltxmathbot'),('math','=1/2',True));self.assertIsNone(command('/math@OtherBot =1/2','ltxmathbot'));self.assertEqual(command('/startled text','ltxmathbot'),('startled','text',False))
    def test_widget_limits(self):
        import zlib
        self.assertLessEqual(len(WIDGET.encode()),32768);self.assertLessEqual(len(zlib.compress(WIDGET.encode(),9)),4096);self.assertNotIn('fetch(',WIDGET)

# Reuse fixture helpers, not inherited tests: those run separately.
class TelegramTest(unittest.IsolatedAsyncioTestCase):
    asyncSetUp=test_cloud.CloudTest.asyncSetUp;asyncTearDown=test_cloud.CloudTest.asyncTearDown;call=test_cloud.CloudTest.call
    async def push(self,kind,obj,update_id=1):return await self.call('/telegram/webhook',{'update_id':update_id,kind:obj},self.hook)
    def msg(self,text,uid=42,chat_type='private',chat_id=None,**extra):return {'from':{'id':uid,'language_code':'fa'},'chat':{'id':uid if chat_id is None else chat_id,'type':chat_type},'message_id':10,'text':text,**extra}
    def signed(self,uid=42,age=0,**extra):
        d={'auth_date':str(int(time.time())-age),'user':json.dumps({'id':uid}),**extra};secret=hmac.new(b'WebAppData',self.worker.env.BOT_TOKEN.encode(),hashlib.sha256).digest();d['hash']=hmac.new(secret,'\n'.join(f'{k}={v}' for k,v in sorted(d.items())).encode(),hashlib.sha256).hexdigest();return urlencode(d)
    async def test_home(self):
        await self.push('message',self.msg('/start'));method,p=self.calls[-1];self.assertEqual(method,'sendMessage');self.assertIn('web_app',p['reply_markup']['inline_keyboard'][0][0]);self.assertEqual(p['chat_id'],42)
    async def test_commands(self):
        for i,c in enumerate(('/math','/latex','/help','/examples','/settings','/language','/privacy','/feedback','/cancel','/start example','/start fraction'),1):
            with self.subTest(c=c):r=await self.push('message',self.msg(c),i);self.assertTrue(r.data['ok']);self.assertEqual(self.calls[-1][0],'sendMessage')
    async def test_callback(self):
        q={'id':'x','from':{'id':42},'message':{'message_id':11,'chat':{'type':'private','id':42}},'data':'ltx:help'};await self.push('callback_query',q);self.assertEqual([x[0] for x in self.calls],['answerCallbackQuery','editMessageText']);self.assertEqual(self.calls[-1][1]['message_id'],11)
    async def test_cross_user_callback(self):
        q={'id':'x','from':{'id':42},'message':{'message_id':11,'chat':{'type':'private','id':99}},'data':'ltx:help'};await self.push('callback_query',q);self.assertEqual([x[0] for x in self.calls],['answerCallbackQuery'])
    async def test_guest(self):
        await self.push('guest_message',self.msg('@ltxmathbot =1/2',chat_type='supergroup',chat_id=-100,guest_query_id='guest'));method,p=self.calls[-1];self.assertEqual(method,'answerGuestQuery');self.assertEqual(p['guest_query_id'],'guest');self.assertNotIn('chat_id',p);self.assertIn('rich_message',p['result']['input_message_content'])
    async def test_guest_reply(self):
        await self.push('guest_message',self.msg('@ltxmathbot',guest_query_id='g',reply_to_message={'text':'$x^2$'}));self.assertIn('rich_message',self.calls[-1][1]['result']['input_message_content'])
    async def test_unauthorized_guest(self):
        await self.push('guest_message',self.msg('@ltxmathbot =1/2',uid=99,guest_query_id='g'));self.assertEqual(self.calls[-1][0],'answerGuestQuery')
    async def test_group_topic(self):
        await self.push('message',self.msg('/math@ltxmathbot =1/2',chat_type='supergroup',chat_id=-100,is_topic_message=True,message_thread_id=7));method,p=self.calls[-1];self.assertEqual(method,'sendRichMessage');self.assertEqual(p['message_thread_id'],7);self.assertEqual(p['reply_parameters']['message_id'],10)
    async def test_group_ignored(self):
        for i,s in enumerate(('hello','/math =1/2','/math@otherbot =1/2','/help@ltxmathbot'),1):await self.push('message',self.msg(s,chat_type='supergroup',chat_id=-100),i)
        self.assertFalse(self.calls)
    async def test_private_widget(self):
        await self.push('message',self.msg('/widget'));method,p=self.calls[-1];self.assertEqual(method,'sendRichMessage');self.assertIn('reply_markup',p);self.assertTrue(p['rich_message']['blocks'])
    async def test_group_widget_ignored(self):
        await self.push('message',self.msg('/widget@ltxmathbot',chat_type='group',chat_id=-100));self.assertFalse(self.calls)
    async def test_bootstrap(self):
        r=await self.call('/api/bootstrap',{'initData':self.signed(start_param='fraction')});self.assertEqual(r.status,200,r.data);v=await self.store.get('ticket',r.data['ticket']);self.assertEqual(v[0],'42');self.assertIn('frac',v[1])
    async def test_bad_bootstrap(self):
        for raw in ('',self.signed(age=2000),self.signed(uid=0),self.signed()+'x'):
            r=await self.call('/api/bootstrap',{'initData':raw});self.assertNotEqual(r.status,200)
    async def test_prepared(self):
        import entry
        async def fake(token,method,**payload):self.calls.append((method,payload));return {'id':'prepared','expiration_date':int(time.time())+60}
        entry.api=fake
        ticket=await self.store.put('ticket',42,'');message={'source':'$x^2$'}
        r=await self.call('/api/prepared',{'ticket':ticket,'message':message,'initData':self.signed()});self.assertEqual(r.status,200,r.data);self.assertEqual(r.data['id'],'prepared');method,p=self.calls[-1];self.assertEqual(method,'savePreparedInlineMessage');self.assertEqual(p['user_id'],42);self.assertIn('rich_message',p['result']['input_message_content']);self.assertNotIn('allow_paid_broadcast',p)
    async def test_prepared_cross_user(self):
        ticket=await self.store.put('ticket',42,'');r=await self.call('/api/prepared',{'ticket':ticket,'message':{'source':'$x$'},'initData':self.signed(uid=99)});self.assertEqual(r.status,403);self.assertFalse(self.calls)
    async def test_prepared_rejection(self):
        ticket=await self.store.put('ticket',42,'');r=await self.call('/api/prepared',{'ticket':ticket,'message':{'source':''},'initData':self.signed()});self.assertNotEqual(r.status,200);self.assertFalse(self.calls)
    async def test_webhook_updates(self):
        r=await self.call('/operator/setup','key='+'x'*40,{'origin':self.worker.env.BASE_URL,'content-type':'application/x-www-form-urlencoded'});self.assertEqual(r.status,200);self.assertEqual(self.calls[1][1]['allowed_updates'],UPDATES)

    async def test_inline_starters(self):
        await self.push('inline_query',{'id':'q','from':{'id':42,'language_code':'en'},'query':''});method,p=self.calls[-1];self.assertEqual(method,'answerInlineQuery');self.assertEqual(len(p['results']),3);self.assertEqual(p['cache_time'],0);self.assertTrue(p['is_personal']);self.assertTrue(all('rich_message' in x['input_message_content'] for x in p['results']))
    async def test_inline_bad_query_not_postable(self):
        for i,q in enumerate(('=','~expired','x'*257),1):
            await self.push('inline_query',{'id':'q','from':{'id':42},'query':q},i);p=self.calls[-1][1];self.assertEqual(p['results'],[]);self.assertIn('button',p)
    async def test_inline_seed_matches_quick(self):
        await self.push('inline_query',{'id':'q','from':{'id':42},'query':'=1/2'});p=self.calls[-1][1];ticket=p['button']['web_app']['url'].split('=')[-1];v=await self.store.get('ticket',ticket);self.assertEqual(v[1],r'=\frac{1}{2}')
    async def test_inline_wrong_owner(self):
        k=await self.store.put('draft',99,{'blocks':[]});await self.push('inline_query',{'id':'q','from':{'id':42},'query':'~'+k});self.assertEqual(self.calls[-1][1]['results'],[])

    async def test_public_signed_identity(self):
        r=await self.call('/api/bootstrap',{'initData':self.signed(uid=99)});self.assertEqual(r.status,200);k=r.data['ticket'];self.assertEqual((await self.store.get('ticket',k))[0],'99');n=len(self.calls);r=await self.call('/api/prepared',{'ticket':k,'message':{'source':'x'},'initData':self.signed(uid=42)});self.assertEqual(r.status,403);self.assertEqual(len(self.calls),n)
