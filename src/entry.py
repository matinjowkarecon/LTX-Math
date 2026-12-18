"""Cloud transport for LTX Math; no permanent message history."""
import json, hmac, hashlib, re, time, secrets
from urllib.parse import urlsplit, parse_qs
from workers import WorkerEntrypoint, Response, fetch
from scientific_core import Invalid
from message import raw_message, TEMPLATES, LABELS, SYMBOLS
from scientific_rich import compile_message as compose
from security import configured_users, validated_uid
from telegram_ux import UPDATES, SEEDS, compile_input, route_extra, starter_articles, locale, tr, seed_for, completion_articles, describe_payload
from telegram_delivery import checked, metrics

from message_lifecycle import remember

TTL = 3600
PREF_CHOICES = {'method': ('visual','latex'), 'management': ('on','off'), 'seen': ('yes',)}
METRICS = ('handled','invalid','telegram_rejected','rate_limited','unconfirmed','other','feedback_keyboard','feedback_delivery','feedback_other')

class TelegramRejected(RuntimeError):
    def __init__(self, rate_limited=False):
        self.rate_limited=rate_limited
        super().__init__('Telegram rate limit' if rate_limited else 'Telegram API rejected request')
HEADERS = {'Cache-Control':'no-store','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff', 'Content-Security-Policy':"default-src 'none'; script-src 'self' https://telegram.org; style-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"}
SETUP = '''<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>LTX Math — setup</title><h1>راه‌اندازی خصوصی LTX Math</h1><p>تنها پس از بررسی نسخه و انتخاب بات آزمایشی، کلید راه‌اندازی را وارد کنید. این کار webhook بات آزمایشی را به این Worker منتقل می‌کند.</p><form method="post" action="/operator/setup"><label>کلید راه‌اندازی <input type="password" name="key" required autocomplete="off"></label><button type="submit">فعال‌سازی بات آزمایشی</button></form></html>'''

STATUS_FORM='<!doctype html><html lang="en"><meta charset="utf-8"><title>LTX Math status</title><h1>Private service status</h1><p>UTC-day aggregate outcome counts only; no message content or user IDs.</p><form method="post" action="/operator/status"><label>Operator key <input type="password" name="key" required autocomplete="off"></label><button>Read status</button></form></html>'

def reply(data,status=200):return Response.json(data,status=status,headers=HEADERS)
def envstr(env,name):
    try: v=getattr(env,name)
    except (AttributeError,KeyError):return ''
    return v if isinstance(v,str) else ''

class PublicUsers:
    def __contains__(self, uid):
        return type(uid) is int and uid > 0

def config(env):
    token=envstr(env,'BOT_TOKEN');key=envstr(env,'OPERATOR_KEY');base=envstr(env,'BASE_URL')
    allowed=configured_users(envstr(env,'ALLOWED_USERS'))
    username=envstr(env,'BOT_USERNAME')
    parsed=urlsplit(base)
    if (not re.fullmatch(r'\d+:[A-Za-z0-9_-]+',token) or len(key)<32 or not allowed
        or not re.fullmatch(r'[A-Za-z0-9_]{5,32}',username)
        or parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password
        or parsed.path or parsed.query or parsed.fragment or base!=f'https://{parsed.netloc}'):
        raise ValueError('Configuration missing')
    return token,key,base,PublicUsers()

def unique(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs):raise ValueError('Duplicate JSON field')
    return d

async def body(request,limit=400000):
    n=request.headers.get('content-length')
    if n and (not n.isdigit() or int(n)>limit):raise ValueError('Body limit')
    data=await request.text()
    if not 0<len(data.encode())<=limit:raise ValueError('Body limit')
    return data

async def api(token,method,**payload):
    r=await fetch(f'https://api.telegram.org/bot{token}/{method}',method='POST',headers={'Content-Type':'application/json'},body=json.dumps(payload,ensure_ascii=False))
    if not r.ok:raise TelegramRejected(getattr(r,'status',None)==429)
    obj=await r.json()
    if not isinstance(obj,dict) or obj.get('ok') is not True or 'result' not in obj:raise TelegramRejected(isinstance(obj,dict) and obj.get('error_code')==429)
    return obj['result']

def hook_secret(token,key):return hmac.new(key.encode(),('LTX webhook '+token).encode(),hashlib.sha256).hexdigest()

async def schema(db):
    for sql in ('CREATE TABLE IF NOT EXISTS ltx_temp (kind TEXT NOT NULL, k TEXT NOT NULL, uid TEXT NOT NULL, data TEXT NOT NULL, expires INTEGER NOT NULL, PRIMARY KEY(kind,k))','CREATE INDEX IF NOT EXISTS ltx_expiry ON ltx_temp(expires)','CREATE INDEX IF NOT EXISTS ltx_owner ON ltx_temp(kind,uid,expires)'):
        await db.prepare(sql).run()

async def cleanup(db):await db.prepare('DELETE FROM ltx_temp WHERE expires <= ?').bind(int(time.time())).run()

class Store:
    def __init__(self,db):self.db=db
    async def get(self,kind,k):
        row=await self.db.prepare('SELECT data,uid FROM ltx_temp WHERE kind=? AND k=? AND expires>?').bind(kind,k,int(time.time())).first()
        if row is None and kind=='ticket':return await self.get('inline_ticket',k)
        if row is None:return None
        # D1 returns a JavaScript object; attribute access is supported by FFI.
        data=row['data'] if isinstance(row,dict) else row.data
        uid=row['uid'] if isinstance(row,dict) else row.uid
        return str(uid),json.loads(str(data))
    async def put(self,kind,uid,data):
        now=int(time.time());encoded=json.dumps(data,ensure_ascii=False)
        if kind=='inline_ticket':
            old=await self.db.prepare("SELECT k FROM ltx_temp WHERE kind='inline_ticket' AND uid=? AND data=? AND expires>? ORDER BY expires DESC,rowid DESC LIMIT 1").bind(str(uid),encoded,now+60).first('k')
            if old is not None:return str(old)
        k=secrets.token_urlsafe(24 if kind in ('ticket','inline_ticket') else 18);limit=64 if kind=='inline_ticket' else 32 if kind=='ticket' else 20
        await self.db.prepare('INSERT INTO ltx_temp(kind,k,uid,data,expires) VALUES(?,?,?,?,?)').bind(kind,k,str(uid),json.dumps(data,ensure_ascii=False),now+TTL).run()
        await self.db.prepare('DELETE FROM ltx_temp WHERE kind=? AND uid=? AND k NOT IN (SELECT k FROM ltx_temp WHERE kind=? AND uid=? AND expires>? ORDER BY expires DESC, rowid DESC LIMIT ?)').bind(kind,str(uid),kind,str(uid),now,limit).run()
        return k
    async def activate_ticket(self,uid,k):
        v=await self.get('inline_ticket',k)
        if not v or v[0]!=str(uid):return
        now=int(time.time())
        await self.db.prepare("INSERT OR IGNORE INTO ltx_temp(kind,k,uid,data,expires) SELECT 'ticket',k,uid,data,expires FROM ltx_temp WHERE kind='inline_ticket' AND k=? AND uid=? AND expires>?").bind(k,str(uid),now).run()
        await self.db.prepare("DELETE FROM ltx_temp WHERE kind='inline_ticket' AND k=? AND uid=? AND EXISTS(SELECT 1 FROM ltx_temp WHERE kind='ticket' AND k=? AND uid=? AND expires>?)").bind(k,str(uid),k,str(uid),now).run()
        await self.db.prepare("DELETE FROM ltx_temp WHERE kind='ticket' AND uid=? AND k<>? AND k NOT IN (SELECT k FROM ltx_temp WHERE kind='ticket' AND uid=? AND k<>? AND expires>? ORDER BY expires DESC,rowid DESC LIMIT 31)").bind(str(uid),k,str(uid),k,now).run()
    async def remember_sent(self,uid,k,record):
        now=int(time.time())
        await self.db.prepare("INSERT OR REPLACE INTO ltx_temp(kind,k,uid,data,expires) SELECT 'sent',?,?,?,? WHERE NOT EXISTS(SELECT 1 FROM ltx_temp WHERE kind='setting' AND k=? AND uid=? AND data=?)").bind(k,str(uid),json.dumps(record,ensure_ascii=False),now+TTL,str(uid)+':management',str(uid),json.dumps('off')).run()
        await self.db.prepare("DELETE FROM ltx_temp WHERE kind='sent' AND uid=? AND k NOT IN (SELECT k FROM ltx_temp WHERE kind='sent' AND uid=? AND expires>? ORDER BY expires DESC,rowid DESC LIMIT 20)").bind(str(uid),str(uid),now).run()
    async def consume_sent(self,uid,k,record):
        row=await self.db.prepare("DELETE FROM ltx_temp WHERE kind='sent' AND k=? AND uid=? AND data=? AND expires>? RETURNING k").bind(k,str(uid),json.dumps(record,ensure_ascii=False),int(time.time())).first('k')
        return row is not None
    async def clear_drafts(self,uid):
        await self.db.prepare("DELETE FROM ltx_temp WHERE uid=? AND kind IN ('ticket','inline_ticket','guest_seed','draft','sent')").bind(str(uid)).run()
    async def language(self,uid,fallback):
        v=await self.get('pref',str(uid))
        return v[1] if v and v[0]==str(uid) and v[1] in ('fa','en') else fallback
    async def set_language(self,uid,lang):
        if lang=='auto':await self.db.prepare("DELETE FROM ltx_temp WHERE kind='pref' AND k=? AND uid=?").bind(str(uid),str(uid)).run();return
        if lang not in ('fa','en'):raise Invalid('Invalid language.')
        await self.db.prepare("INSERT OR REPLACE INTO ltx_temp(kind,k,uid,data,expires) VALUES('pref',?,?,?,?)").bind(str(uid),str(uid),json.dumps(lang),4102444800).run()
    async def preference(self,uid,key,default):
        if key not in PREF_CHOICES:raise ValueError('Unknown preference')
        v=await self.get('setting',str(uid)+':'+key)
        return v[1] if v and v[0]==str(uid) and v[1] in PREF_CHOICES[key] else default
    async def set_preference(self,uid,key,value):
        if key not in PREF_CHOICES or value not in PREF_CHOICES[key]:raise Invalid('Invalid preference.')
        await self.db.prepare("INSERT OR REPLACE INTO ltx_temp(kind,k,uid,data,expires) VALUES('setting',?,?,?,?)").bind(str(uid)+':'+key,str(uid),json.dumps(value),4102444800).run()
        if key=='management' and value=='off':
            await self.db.prepare("DELETE FROM ltx_temp WHERE kind='sent' AND uid=?").bind(str(uid)).run()
    async def count_metric(self,kind):
        # Fixed category and UTC day only, no message/source/user identifier.
        if kind not in METRICS:return
        day=int(time.time())//86400
        await self.db.prepare("INSERT INTO ltx_temp(kind,k,uid,data,expires) VALUES('metric',?,'0','1',?) ON CONFLICT(kind,k) DO UPDATE SET data=CAST(CAST(data AS INTEGER)+1 AS TEXT)").bind(str(day)+':'+kind,(day+8)*86400).run()
    async def metrics_today(self):
        day=int(time.time())//86400;result={}
        for kind in METRICS:
            row=await self.get('metric',str(day)+':'+kind)
            result[kind]=int(row[1]) if row else 0
        return result
    async def claim(self,update_id):
        # Atomic claim before outbound writes. Unknown outcome is not resent automatically.
        r=await self.db.prepare('INSERT OR IGNORE INTO ltx_temp(kind,k,uid,data,expires) VALUES(?,?,?,?,?) RETURNING k').bind('update',str(update_id),'0','null',int(time.time())+86400).first('k')
        return r is not None
    async def username(self):
        row=await self.db.prepare("SELECT data FROM ltx_temp WHERE kind='meta' AND k='username'").first('data')
        if not isinstance(row,str) or not re.fullmatch(r'[A-Za-z0-9_]{5,32}',row):raise RuntimeError('Setup required')
        return row
    async def set_username(self,username):
        await self.db.prepare("INSERT OR REPLACE INTO ltx_temp(kind,k,uid,data,expires) VALUES('meta','username','0',?,?)").bind(username,4102444800).run()

async def launch(store,base,uid,seed='',kind='ticket'):
    if len(seed)>32768:raise Invalid('Source exceeds composer limit.')
    return base+'/?ticket='+await store.put(kind,uid,seed)
def result(payload,title='ارسال پیام',lang='fa'):
    return {'type':'article','id':secrets.token_hex(12),'title':title,'description':describe_payload(payload,lang),'input_message_content':{'rich_message':payload}}
def notice(text):return {'type':'article','id':secrets.token_hex(12),'title':text[:100],'input_message_content':{'message_text':text}}

async def handle_update(update,store,token,base,allowed):
    if await route_extra(update,store,api,token,base,allowed):return
    if 'inline_query' in update:
        q=update['inline_query'];uid=q['from']['id'];s=q.get('query','');res={'inline_query_id':q['id'],'results':[],'cache_time':0,'is_personal':True}
        if uid in allowed:
            saved=False;lang=await store.language(uid,locale(q['from']));hint=tr(lang,'نوشتن ریاضی','Write mathematics')
            try:
                if not isinstance(s,str) or len(s)>256:raise Invalid('Inline query exceeds 256 characters.')
                if s.startswith('~'):
                    k=s[1:];v=await store.get('draft',k) if re.fullmatch(r'[A-Za-z0-9_-]{24}',k) else None
                    if not v or v[0]!=str(uid):raise Invalid('پیام قدیمی شده؛ دوباره آن را آماده کن.')
                    res['results']=[result(v[1],tr(lang,'ارسال پیام آماده','Send prepared message'),lang)];saved=True
                elif s.strip():
                    examples=completion_articles(s,lang)
                    if examples:
                        res['results']=examples;hint=tr(lang,'تکمیل عبارت در ویرایشگر','Finish expression in composer')
                    else:
                        obj=compile_input(s)
                        res['results']=[result(obj['payload'],tr(lang,'ارسال پیام','Send message'),lang)]
                else:res['results']=starter_articles(lang)
            except Invalid:
                # Error results are not selectable messages, so users cannot accidentally publish an error.
                hint=tr(lang,'اصلاح یا تکمیل در ویرایشگر','Fix or finish in composer')
                if isinstance(s,str):res['results']=completion_articles(s,lang)
            if not saved:
                if isinstance(s,str) and 220<=len(s)<=256:hint=tr(lang,'نزدیک سقف Inline؛ ادامه در ویرایشگر','Near inline limit; open composer')
                res['button']={'text':hint,'web_app':{'url':await launch(store,base,uid,seed_for(s) if isinstance(s,str) and len(s)<=256 and not s.startswith('~') else '',kind='inline_ticket')}}
        await api(token,'answerInlineQuery',**res)
    elif 'message' in update:
        m=update['message'];uid=m.get('from',{}).get('id');chat=m.get('chat',{});text=m.get('text','')
        if chat.get('type')!='private' or chat.get('id')!=uid or uid not in allowed or not isinstance(text,str):return
        if text.split('@')[0]=='/id':await api(token,'sendMessage',chat_id=chat['id'],text=str(uid));return
        try:
            obj=compile_input(text);k=await store.put('draft',uid,obj['payload']);url=await launch(store,base,uid,seed_for(text))
            lang=await store.language(uid,locale(m['from']))
            sent=await api(token,'sendRichMessage',chat_id=chat['id'],rich_message=obj['payload'],reply_markup={'inline_keyboard':[[{'text':tr(lang,'ارسال به چت دلخواه','Send to chat'),'switch_inline_query':'~'+k},{'text':tr(lang,'ویرایش پیش‌نویس','Edit draft'),'web_app':{'url':url}}]]})
            await remember(store,uid,sent,text,obj['payload'])
        except Invalid as exc:await api(token,'sendMessage',chat_id=chat['id'],text=str(exc))

class Default(WorkerEntrypoint):
    async def scheduled(self,controller,env,ctx):await cleanup(self.env.DB)
    async def fetch(self,request):
        path=urlsplit(request.url).path
        if request.method=='GET' and path=='/health':return reply({'ok':True,'mode':'public-cloud'})
        if request.method=='GET' and path=='/operator/setup':return Response(SETUP,headers={**HEADERS,'Content-Type':'text/html; charset=utf-8'})
        if request.method=='GET' and path=='/operator/status':return Response(STATUS_FORM,headers={**HEADERS,'Content-Type':'text/html; charset=utf-8'})
        if request.method!='POST' or path not in ('/operator/setup','/operator/status','/telegram/webhook','/api/open','/api/preview','/api/draft','/api/bootstrap','/api/prepared'):return reply({'error':'Not found'},404)
        try:token,key,base,allowed=config(self.env)
        except (ValueError,TypeError):return reply({'error':'Service not configured'},503)
        store=Store(self.env.DB)
        try:
            if path in ('/operator/setup','/operator/status'):
                if request.headers.get('origin')!=base:return reply({'error':'Forbidden'},403)
                if (request.headers.get('content-type') or '').split(';')[0]!='application/x-www-form-urlencoded':return reply({'error':'Invalid request'},400)
                form=parse_qs(await body(request,2048),strict_parsing=True,max_num_fields=2)
                supplied=form.get('key',[])
                if len(supplied)!=1 or not hmac.compare_digest(supplied[0].encode(),key.encode()):return reply({'error':'Forbidden'},403)
                if path=='/operator/status':return reply({'ok':True,'utc_day':int(time.time())//86400,'counts':await store.metrics_today()})
                stage='telegram_getMe'
                try:
                    me=await api(token,'getMe');username=me['username']
                    if not isinstance(username,str) or username.lower()!=envstr(self.env,'BOT_USERNAME').lower():raise RuntimeError('Invalid bot identity')
                    stage='d1_schema'
                    await schema(self.env.DB)
                    stage='d1_username'
                    await store.set_username(username)
                    stage='telegram_setWebhook'
                    if await api(token,'setWebhook',url=base+'/telegram/webhook',secret_token=hook_secret(token,key),allowed_updates=UPDATES,max_connections=2,drop_pending_updates=False) is not True:raise RuntimeError('Webhook setup failed')
                    stage='telegram_getWebhookInfo'
                    info=await api(token,'getWebhookInfo')
                except Exception as exc:
                    # Only authenticated setup callers receive a fixed stage label and class, never raw exceptions.
                    return reply({'ok':False,'stage':stage,'exception':type(exc).__name__},503)
                return reply({'ok':info.get('url')==base+'/telegram/webhook','bot':'@'+username,'webhook_configured':info.get('url')==base+'/telegram/webhook'})
            if path=='/telegram/webhook':
                supplied=request.headers.get('x-telegram-bot-api-secret-token') or ''
                if not hmac.compare_digest(supplied.encode(),hook_secret(token,key).encode()):return reply({'error':'Forbidden'},403)
                update=json.loads(await body(request),object_pairs_hook=unique)
                if not isinstance(update,dict) or type(update.get('update_id')) is not int:return reply({'error':'Invalid update'},400)
                if await store.claim(update['update_id']):
                    category='handled'
                    try:await handle_update(update,store,token,base,allowed)
                    except TelegramRejected as exc:category='rate_limited' if exc.rate_limited else 'telegram_rejected'
                    except Invalid:category='invalid'
                    except Exception:category='unconfirmed'
                    # Metrics must not trigger a replay of a possibly successful send.
                    try:await store.count_metric(category)
                    except Exception:pass
                    if category!='handled':return reply({'ok':True,'handled':False})
                return reply({'ok':True})
            if request.headers.get('origin') not in (None,'',base):return reply({'error':'Forbidden'},403)
            if (request.headers.get('content-type') or '').split(';')[0]!='application/json':return reply({'error':'Invalid request'},400)
            data=json.loads(await body(request),object_pairs_hook=unique)
            if path=='/api/bootstrap':
                if not isinstance(data,dict) or set(data)!={'initData'}:raise Invalid('Invalid launch.')
                uid=validated_uid(data['initData'],token)
                if uid not in allowed:return reply({'error':'Forbidden'},403)
                # Only signed Telegram identity; no arbitrary client destination or source.
                params=parse_qs(data['initData'],strict_parsing=True,max_num_fields=32)
                param=params.get('start_param',[''])[0]
                seed=SEEDS.get(param,'') if param else ('=' if await store.preference(uid,'method','visual')=='latex' else '')
                return reply({'ticket':await store.put('ticket',uid,seed)})
            if not isinstance(data,dict) or not isinstance(data.get('ticket'),str) or not re.fullmatch(r'[A-Za-z0-9_-]{32}',data['ticket']):raise Invalid('صفحه نامعتبر است.')
            ticket=await store.get('ticket',data['ticket'])
            if not ticket or int(ticket[0]) not in allowed:raise Invalid('این صفحه قدیمی شده؛ دوباره بات را باز کن.')
            uid,seed=ticket
            if path=='/api/open':
                if set(data)!={'ticket'}:raise Invalid('درخواست نامعتبر است.')
                await store.activate_ticket(uid,data['ticket'])
                return reply({'seed':seed,'language':await store.language(uid,None),'username':await store.username(),'templates':TEMPLATES,'labels':LABELS,'symbols':list(SYMBOLS)})
            if path=='/api/prepared':
                if set(data)!={'ticket','message','initData'}:raise Invalid('Invalid request.')
                if validated_uid(data['initData'],token)!=int(uid):return reply({'error':'Forbidden'},403)
                obj=checked(compose(data['message']))
                prepared=await api(token,'savePreparedInlineMessage',user_id=int(uid),result=result(obj['payload']),allow_user_chats=True,allow_bot_chats=True,allow_group_chats=True,allow_channel_chats=True)
                if not isinstance(prepared,dict) or not isinstance(prepared.get('id'),str) or not prepared['id'] or type(prepared.get('expiration_date')) is not int:raise RuntimeError('Invalid prepared result')
                return reply({'id':prepared['id'],'expiration_date':prepared['expiration_date']})
            if set(data)!={'ticket','message'}:raise Invalid('درخواست نامعتبر است.')
            obj=checked(compose(data['message']))
            if path=='/api/preview':return reply(obj)
            return reply({'query':'~'+await store.put('draft',uid,obj['payload'])})
        except Invalid as exc:return reply({'error':str(exc)},400)
        except (ValueError,TypeError,KeyError,UnicodeError,RecursionError):return reply({'error':'متن یا فرمول را بررسی کن.'},400)
        except Exception:return reply({'error':'خطای موقت سرویس؛ نوشته‌ات را حفظ کن.'},503)
