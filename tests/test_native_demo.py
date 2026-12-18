import unittest,itertools
import test_cloud
from native_demo import INITIAL,decode,encode,model
from telegram_ux import compile_input
class NativeDemoTest(unittest.TestCase):
    def test_bounds_and_payloads(self):
        cases=[('g',(a,)) for a in range(-3,4)]+[('f',(a,b)) for a in (-9,0,9) for b in (1,5,9)]+[('m',v) for v in itertools.product((-9,0,9),repeat=4)]+[('s',(i,)) for i in range(3)]
        for lang in ('fa','en'):
            for k,v in cases:
                with self.subTest(k=k,v=v,lang=lang):
                    source,seed,markup=model(k,v,lang)
                    self.assertTrue(compile_input(source)['payload']['blocks']);self.assertTrue(compile_input(seed)['payload']['blocks'])
                    for row in markup['inline_keyboard']:
                        for b in row:
                            self.assertLessEqual(len(b['callback_data'].encode()),64);self.assertIsNotNone(decode(b['callback_data']))
                    self.assertEqual(decode(encode(k,v)),('u',k,v))
    def test_malformed(self):
        for s in ('ltxw:u:f:1,0','ltxw:u:g:4','ltxw:u:s:-1','ltxw:u:m:1,2,3','ltxw:u:m:1,2,3,10','ltxw:o:x:0','ltxw:u:g:1;bad',None):self.assertIsNone(decode(s))
    def test_determinant_and_table(self):
        self.assertIn(r'\det A=-2',model('m',(1,2,3,4),'en')[0]);self.assertIn('-2 | -12',model('g',(-3,),'en')[0]);self.assertIn('x=2',model('s',(2,),'en')[0])
class RouteTest(unittest.IsolatedAsyncioTestCase):
    asyncSetUp=test_cloud.CloudTest.asyncSetUp;asyncTearDown=test_cloud.CloudTest.asyncTearDown;call=test_cloud.CloudTest.call
    async def callback(self,data,uid=42,chat=42,typ='private',n=1):
        return await self.call('/telegram/webhook',{'update_id':n,'callback_query':{'id':str(n),'data':data,'from':{'id':uid,'language_code':'en'},'message':{'message_id':123,'chat':{'id':chat,'type':typ}}}},self.hook)
    async def test_edit_all(self):
        for i,(k,v) in enumerate(INITIAL.values(),1):
            await self.callback(encode(k,v),n=i);self.assertEqual(self.calls[-2][0],'answerCallbackQuery');method,p=self.calls[-1];self.assertEqual(method,'editMessageText');self.assertEqual(p['message_id'],123);self.assertEqual(p['chat_id'],42);self.assertTrue(p['rich_message']['blocks'])
    async def test_open_current(self):
        await self.callback(encode('f',(7,9),True));method,p=self.calls[-1];self.assertEqual(method,'sendMessage');ticket=p['reply_markup']['inline_keyboard'][0][0]['web_app']['url'].split('=')[-1];self.assertEqual(await self.store.get('ticket',ticket),('42',r'$$\frac{7}{9}$$'))
    async def test_unauthorized(self):
        for i,(uid,chat,typ,data) in enumerate([(0,0,'private','ltxw:u:g:1'),(42,-100,'group','ltxw:u:g:1'),(42,99,'private','ltxw:u:g:1'),(42,42,'private','ltxw:u:f:1,0')],1):
            before=len(self.calls);await self.callback(data,uid,chat,typ,i);self.assertEqual(len(self.calls),before+1);self.assertEqual(self.calls[-1][0],'answerCallbackQuery');self.assertEqual(self.calls[-1][1]['text'],'Unavailable')
    async def test_duplicate(self):
        await self.callback('ltxw:u:g:2');await self.callback('ltxw:u:g:2');self.assertEqual(len(self.calls),2)
