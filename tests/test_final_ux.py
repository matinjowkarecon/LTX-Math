import sys, asyncio, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import telegram_ux as ux
class Store:
 def __init__(self):self.p={};self.lang='auto';self.tickets=[]
 async def username(self):return 'ltxmathbot'
 async def preference(self,u,k,d):return self.p.get(k,d)
 async def set_preference(self,u,k,v):self.p[k]=v
 async def language(self,u,d):return d if self.lang=='auto' else self.lang
 async def set_language(self,u,v):self.lang=v
 async def put(self,k,u,v):self.tickets.append(v);return 'ticket'
class Test(unittest.IsolatedAsyncioTestCase):
 async def asyncSetUp(self):self.s=Store();self.calls=[]
 async def api(self,token,method,**kw):self.calls.append((method,kw))
 async def menu(self,page,lang='fa'):
  await ux.menu(self.s,self.api,'','https://example.invalid',42,lang,page)
  return self.calls[-1][1]['reply_markup']['inline_keyboard']
 async def cb(self,action,uid=42,chat=42):
  await ux.route_extra({'callback_query':{'id':'q','data':'ltx:'+action,'from':{'id':uid,'language_code':'fa'},'message':{'message_id':1,'chat':{'type':'private','id':chat}}}},self.s,self.api,'','https://example.invalid',{42})
 async def test_pages(self):
  for lang in ('fa','en'):
   rows=await self.menu('home',lang);self.assertEqual(list(map(len,rows)),[1,1,2]);self.assertIn('web_app',rows[0][0]);self.assertIn('switch_inline_query',rows[1][0]);self.assertIn('LTX Math',self.calls[-1][1]['text'])
   for page in ('help','tutorial','examples','privacy','settings','feedback','management_confirm'):
    rows=await self.menu(page,lang);self.assertTrue(rows)
    for row in rows:
     for b in row:
      if 'callback_data' in b:self.assertLessEqual(len(b['callback_data'].encode()),64)
   rows=await self.menu('help',lang);self.assertTrue(rows[2][0]['url'].endswith('Guide-'+lang.upper()+'.pdf'))
 async def test_credit(self):
  for lang,credit,author in [('fa','توسعه‌یافته توسط متین جوکار','متین جوکار'),('en','Developed by Matin Jowkar','Matin Jowkar')]:
   for page in ('home','help'):
    await self.menu(page,lang);payload=self.calls[-1][1];self.assertTrue(payload['text'].endswith(credit));raw=payload['text'].encode('utf-16-le')
    for entity,expected in zip(payload['entities'],(credit,author)):
     start=entity['offset']*2;end=start+entity['length']*2;self.assertEqual(raw[start:end].decode('utf-16-le'),expected)
    self.assertEqual(payload['entities'][1]['url'],'https://matinjowkar.econ.work/')
    self.assertTrue(payload['link_preview_options']['is_disabled'])
   await self.menu('settings',lang);self.assertNotIn('entities',self.calls[-1][1])
 async def test_actions(self):
  await self.cb('language_en');self.assertEqual(self.s.lang,'en');self.assertIn('Settings',self.calls[-1][1]['text'])
  await self.cb('method_latex');self.assertEqual(self.s.p['method'],'latex');await self.menu('home');self.assertEqual(self.s.tickets[-1],'=')
  await self.cb('management_confirm');self.assertNotIn('management',self.s.p)
  await self.cb('management_off');self.assertEqual(self.s.p['management'],'off')
  await self.cb('management_on');self.assertEqual(self.s.p['management'],'on')
  await self.cb('language_auto');self.assertEqual(self.s.lang,'auto')
  await self.cb('language_en',99,99);self.assertEqual(self.s.lang,'auto');self.assertEqual(self.calls[-1][1]['text'],'Unavailable')
  await self.cb('sample');self.assertEqual(self.calls[-1][0],'sendRichMessage')
if __name__=='__main__':unittest.main()
