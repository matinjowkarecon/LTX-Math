"""Telegram-facing UI, deterministic scientific input and scoped routing.
No AI, group surveillance, permanent source storage or paid APIs.
"""
import re, secrets, zlib
from message import compose, raw_message
from scientific_core import Invalid
from message_lifecycle import route_private
from telegram_delivery import checked, metrics
from telegram_widgets import widget_for, WIDGET_KINDS
from native_demo import INITIAL, send_demo, callback_demo
from scientific_rich import structured, EXAMPLE

UPDATES=['message','inline_query','callback_query','guest_message']
SEEDS={'math':'','latex':'=','fraction':r'$\frac{a}{b}$','example':r'$x^2+1$','document':EXAMPLE}
# Explicit quick mode '=' is deliberately distinct from mixed prose.
def quick_source(text):
    s=text.strip()
    if not s.startswith('='): return None
    x=s[1:].strip().translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩','01234567890123456789'))
    if not x or len(x)>4096:raise Invalid('فرمول را کامل بنویس.')
    # Only exact, unambiguous patterns. Never reinterpret a/b/c or x+1/2.
    atom=r'(?:[A-Za-z]|\d+(?:\.\d+)?)'
    m=re.fullmatch(r'('+atom+r')\s*/\s*('+atom+r')',x)
    if m:return r'\frac{'+m[1]+'}{'+m[2]+'}'
    m=re.fullmatch(r'sqrt\(('+atom+r')\)',x)
    if m:return r'\sqrt{'+m[1]+'}'
    if '\\' in x or '$' in x or '{' in x or '}' in x:return None
    return x.replace('>=','≥').replace('<=','≤').replace('!=','≠')

def compile_input(s):
    if s.startswith('='):
        x=quick_source(s)
        if x is None:
            return checked(compose({'parts':[{'type':'math','kind':'raw','fields':{'expr':s[1:].strip()},'display':False}]}))
        kind='raw' if x.startswith('\\') else 'expression'
        return checked(compose({'parts':[{'type':'math','kind':kind,'fields':{'expr':x},'display':False}]}))
    return checked(structured(s))

def seed_for(text):
    if not text.startswith('='):return text
    if text=='=':return text
    try:
        payload=compile_input(text)['payload'];blocks=payload.get('blocks',[])
        if len(blocks)==1 and blocks[0].get('type')=='paragraph':
            atom=blocks[0].get('text')
            if isinstance(atom,dict) and atom.get('type')=='mathematical_expression':
                expr=atom['expression']
                if raw_message('$'+expr+'$')['payload']==payload:return '='+expr
        return text
    except Invalid:return text

# Starter results are explicitly labelled examples, never implicit replacements.
def starter_articles(lang):
    return [article(compile_input(s)['payload'],tr(lang,fa,en),s) for s,fa,en in (
        ('=x^2','نمونه: توان','Example: power'),('=1/2','نمونه: کسر','Example: fraction'),('=sqrt(x)','نمونه: ریشه','Example: square root'))]

def describe_payload(payload,lang):
    # Preview is a bounded label derived from the actual result, not a renderer.
    m=metrics(payload);b=payload['blocks'][0]
    atom=b.get('text') if b.get('type')=='paragraph' else b
    if isinstance(atom,dict) and atom.get('type')=='mathematical_expression':
        value=' '.join(atom['expression'].split());return value[:75]+('…' if len(value)>75 else '')
    return tr(lang,f"{m['blocks']} بلوک · {m['characters']} کاراکتر",f"{m['blocks']} blocks · {m['characters']} characters")

def completion_articles(text,lang):
    # Only explicit, labelled examples for exact incomplete shortcuts.
    examples={'=sqrt(':'=sqrt(x)',r'=\frac{':r'=\frac{a}{b}','=':None}
    sample=examples.get(text.strip())
    if not sample:return []
    return [article(compile_input(sample)['payload'],tr(lang,'نمونهٔ تکمیل (اختیاری)','Completion example (optional)'),sample)]

def command(text,username):
    m=re.match(r'^/([a-z][a-z0-9_]{0,31})(?:@([A-Za-z0-9_]+))?(?:\s+([\s\S]*))?$',text.strip(),re.I)
    if not m or (m[2] and m[2].lower()!=username.lower()):return None
    return m[1].lower(),(m[3] or '').strip(),bool(m[2])

def locale(user):return 'fa' if str(user.get('language_code','')).lower().startswith('fa') else 'en'
def tr(lang,fa,en):return fa if lang=='fa' else en

def article(payload,title,description='LTX Math'):
    return {'type':'article','id':secrets.token_hex(12),'title':title,'description':description,'input_message_content':{'rich_message':payload}}

def text_article(text,title):return {'type':'article','id':secrets.token_hex(12),'title':title,'input_message_content':{'message_text':text}}

WIDGET='''<!doctype html><html><meta charset="utf-8"><style>body{font:inherit}svg{width:100%;max-height:150px}button{margin:4px}path{stroke:currentColor;fill:none}</style><p>y = ax² · a = <span id="a">1</span></p><svg viewBox="0 0 200 110"><path d="M0 55H200 M100 0V110"/><path id="curve"/></svg><button id="minus">−</button><button id="plus">+</button><script>var a=1;function draw(){document.getElementById('a').textContent=String(a);var d='';for(var x=-10;x<=10;x++){var y=a*x*x/3;d+=(x===-10?'M':'L')+(100+x*9)+' '+(55-y)+' ';}document.getElementById('curve').setAttribute('d',d);}document.getElementById('minus').onclick=function(){a=Math.max(-3,a-1);draw();};document.getElementById('plus').onclick=function(){a=Math.min(3,a+1);draw();};draw();</script></html>'''
assert len(WIDGET.encode())<=32768 and len(zlib.compress(WIDGET.encode(),9))<=4096

async def menu(store,api,token,base,uid,lang,page='home',message_id=None):
    name=await store.username();t=lambda fa,en:tr(lang,fa,en)
    labels={'home':t('درود! ریاضی را در خود تلگرام بنویس؛ بدون نیاز به LaTeX یا Premium.','Write mathematics in Telegram without needing LaTeX or Premium.'), 'help':t('در هر چت @'+name+' را بنویس. برای فرمول سریع =x^2 یا =1/2 را امتحان کن. برای پیام بلند ویرایشگر را باز کن. برای پیام علمی بات در همین چت خصوصی، در Reply از /source، /reuse، /duplicate ، /edit ، /versions ، /formula ، /block یا /replymath استفاده کن.','Type @'+name+' in a chat. Try =x^2 or =1/2 for quick math. Open the composer for longer messages. Reply to a scientific bot message in this private chat with /source, /reuse, /duplicate, /edit, /versions, /formula, /block or /replymath.'), 'privacy':t('بات فقط درخواست‌های ارسال‌شده به خودش را پردازش می‌کند. پیش‌نویس موقت پس از یک ساعت منقضی می‌شود. سورس و حداکثر چهار نسخهٔ پیشین پیام‌های علمی چت خصوصی نیز موقت‌اند. فقط انتخاب زبان به‌صورت پایدار نگهداری می‌شود. تاریخچهٔ گروه خوانده نمی‌شود.','The bot processes requests addressed to it. Temporary drafts expire after one hour. Private scientific message source and up to four prior revisions are also temporary. Only the explicit language preference persists. Group history is not read.'), 'settings':t('زبان: /language fa ، /language en یا /language auto. تنظیمات محیط ریاضی در خود ویرایشگر است. برای حذف پیش‌نویس موقت سرور: /cleardrafts.','Language: /language fa, /language en or /language auto. Composer preferences are in the editor. To remove temporary server drafts: /cleardrafts.'),'feedback':t('برای گزارش مشکل، نسخهٔ تلگرام و مراحل بازتولید را برای مالک بات بفرست؛ اطلاعات خصوصی را حذف کن.','Send the owner your Telegram version and reproduction steps; remove private content.'),'examples':t('نمونه: =x^2 ، =1/2 ، =sqrt(x) یا $x^2$ در متن. برای نمونهٔ واقعی /sample را بفرست.','Examples: =x^2, =1/2, =sqrt(x), or $x^2$ within prose. /sample displays a native example.')}
    default=await store.preference(uid,'method','visual')
    management=await store.preference(uid,'management','on')
    if page=='home' and await store.preference(uid,'seen','')=='yes':labels['home']=t('آمادهٔ نوشتن ریاضی هستی؟ مسیر دلخواهت را انتخاب کن.','Ready to write mathematics? Choose a route.')
    if page=='settings':labels['settings']+=t(f'\nروش پیش‌فرض: {default} · مدیریت پیام: {management}\n/method visual یا /method latex\n/management on یا /management off (حذف سورس‌های موقت)',f'\nDefault: {default} · Management: {management}\n/method visual or /method latex\n/management on or /management off (clears tracked sources)')
    if page=='privacy':labels['privacy']=t('بات فقط درخواست‌های خودش را پردازش می‌کند. پیش‌نویس و سورس پیام‌های ثبت‌شده حداکثر یک ساعت نگهداری می‌شود. زبان، روش پیش‌فرض، تنظیم مدیریت پیام و نشانگر اولین استفاده پایدارند. شمارندهٔ روزانهٔ نتیجهٔ درخواست‌ها بدون متن یا شناسهٔ کاربر ثبت می‌شود. /management off سورس‌های ثبت‌شده را حذف می‌کند. /cleardrafts confirm پیش‌نویس‌های موقت را حذف می‌کند.','Only addressed requests are processed. Drafts and tracked source expire after one hour. Language, default method, management setting and a first-use marker persist. Daily aggregate outcome counts contain no text or user ID. /management off clears tracked sources. /cleardrafts confirm clears temporary server drafts.')
    url=base+'/?ticket='+await store.put('ticket',uid,'=' if default=='latex' else '')
    rows=[[{'text':t('ریاضی بنویس','Write math'),'web_app':{'url':url}}],[{'text':t('استفاده در گفتگو','Use in chat'),'switch_inline_query':''}]]
    if page=='home':rows += [[{'text':t('راهنما','Help'),'callback_data':'ltx:help'},{'text':t('نمونه‌ها','Examples'),'callback_data':'ltx:examples'}],[{'text':t('تنظیمات','Settings'),'callback_data':'ltx:settings'},{'text':t('حریم خصوصی','Privacy'),'callback_data':'ltx:privacy'}]]
    else:rows += [[{'text':t('صفحه اصلی','Home'),'callback_data':'ltx:home'}]]
    if page=='examples':rows.append([{'text':t('سند علمی نمونه','Scientific document example'),'web_app':{'url':base+'/?ticket='+await store.put('ticket',uid,EXAMPLE)}}])
    if page in ('home','examples'):rows.append([{'text':t('نمونهٔ واقعی ریاضی','Native math example'),'callback_data':'ltx:sample'}])
    if page=='settings':rows.extend([[{'text':t('تصویری','Visual'),'callback_data':'ltx:method_visual'},{'text':'LaTeX','callback_data':'ltx:method_latex'}],[{'text':t('مدیریت روشن','Management on'),'callback_data':'ltx:management_on'}]])
    if page=='feedback':labels['feedback']+=t('\nبرای ثبت شمارش خطای فنی بدون محتوا: /feedback keyboard ، /feedback delivery یا /feedback other.','\nTo count a technical issue without content: /feedback keyboard, /feedback delivery or /feedback other.')
    payload={'chat_id':uid,'text':labels[page],'reply_markup':{'inline_keyboard':rows}}
    if message_id is not None:await api(token,'editMessageText',message_id=message_id,**payload)
    else:await api(token,'sendMessage',**payload)
    if page=='home':await store.set_preference(uid,'seen','yes')

async def route_extra(update,store,api,token,base,allowed):
    if 'guest_message' in update:
        m=update['guest_message'];u=m.get('from',{});uid=u.get('id');qid=m.get('guest_query_id')
        if uid not in allowed or not isinstance(qid,str) or not qid:return True
        name=await store.username();s=m.get('text','')
        if not isinstance(s,str):return True
        # Remove only this explicit leading mention; never silently alter a formula.
        s=re.sub(r'^@'+re.escape(name)+r'(?=\s|$)\s*','',s.strip(),count=1,flags=re.I)
        if not s and isinstance(m.get('reply_to_message'),dict):s=m['reply_to_message'].get('text','')
        try:
            if not isinstance(s,str) or not s.strip():raise Invalid('Enter a formula after the mention.')
            obj=compile_input(s);res=article(obj['payload'],'LTX Math')
        except Invalid as exc:
            lang=await store.language(uid,locale(u));res=text_article(tr(lang,'فرمول را در ویرایشگر کامل کن.','Complete the formula in the composer.'),'LTX Math')
            if isinstance(s,str) and len(s)<=32768:
                k=await store.put('guest_seed',uid,s)
                res['reply_markup']={'inline_keyboard':[[{'text':tr(lang,'ادامه در ویرایشگر','Continue in composer'),'url':'https://t.me/'+name+'?start=g_'+k}]]}
        await api(token,'answerGuestQuery',guest_query_id=qid,result=res);return True
    if 'callback_query' in update:
        q=update['callback_query']
        if isinstance(q.get('data'),str) and q['data'].startswith('ltxw:'):
            await callback_demo(q,store,api,token,base,allowed,compile_input);return True
        u=q.get('from',{});uid=u.get('id');m=q.get('message') or {};chat=m.get('chat') or {};data=q.get('data','');qid=q.get('id')
        if not isinstance(qid,str):return True
        valid=uid in allowed and chat.get('type')=='private' and chat.get('id')==uid and type(m.get('message_id')) is int and data in {'ltx:'+x for x in ('home','help','examples','privacy','settings','sample','method_visual','method_latex','management_on')}
        await api(token,'answerCallbackQuery',callback_query_id=qid,**({} if valid else {'text':'Unavailable'}))
        if valid:
            lang=await store.language(uid,locale(u));action=data[4:]
            if action=='sample':await api(token,'sendRichMessage',chat_id=uid,rich_message=compile_input(r'$$\int_0^1 x^2\,dx=\frac{1}{3}$$')['payload'])
            elif action.startswith('method_') or action=='management_on':
                key,value=action.split('_',1);await store.set_preference(uid,key,value);await menu(store,api,token,base,uid,lang,'settings',m['message_id'])
            else:await menu(store,api,token,base,uid,lang,action,m['message_id'])
        return True
    if 'message' not in update:return False
    m=update['message'];u=m.get('from',{});uid=u.get('id');chat=m.get('chat',{});text=m.get('text','')
    if uid not in allowed or not isinstance(text,str):return True
    if not text.startswith('/'):return chat.get('type')!='private'
    cmd=command(text,await store.username())
    if not cmd:return True
    name,arg,addressed=cmd;lang=await store.language(uid,locale(u));t=lambda fa,en:tr(lang,fa,en)
    if chat.get('type')!='private':
        if chat.get('type') not in ('group','supergroup') or not addressed or name!='math' or not arg:return True
        # Explicit addressed command only. Reply in the original topic; never guess destination.
        dest={'chat_id':chat['id'],'reply_parameters':{'message_id':m['message_id']}}
        if m.get('is_topic_message') and type(m.get('message_thread_id')) is int:dest['message_thread_id']=m['message_thread_id']
        try:obj=compile_input(arg)
        except Invalid as exc:await api(token,'sendMessage',text=str(exc),**dest);return True
        await api(token,'sendRichMessage',rich_message=obj['payload'],**dest);return True
    if chat.get('id')!=uid:return True
    if name=='id':return False
    if name=='start' and re.fullmatch(r'g_[A-Za-z0-9_-]{24}',arg):
        v=await store.get('guest_seed',arg[2:])
        if not v or v[0]!=str(uid):
            await api(token,'sendMessage',chat_id=uid,text=t('لینک قدیمی یا نامعتبر است؛ /math','Link expired or unavailable; /math'));return True
        url=base+'/?ticket='+await store.put('ticket',uid,seed_for(v[1]))
        await api(token,'sendMessage',chat_id=uid,text=t('ادامهٔ ریاضی‌نویسی','Continue writing'),reply_markup={'inline_keyboard':[[{'text':t('بازکردن ویرایشگر','Open composer'),'web_app':{'url':url}}]]});return True
    if name=='sample':
        obj=compile_input(r'$$\int_0^1 x^2\,dx=\frac{1}{3}$$')
        await api(token,'sendRichMessage',chat_id=uid,rich_message=obj['payload']);return True
    if await route_private(name,arg,m,store,api,token,base,uid,lang,compile_input,seed_for):return True
    if name=='language' and arg:
        if arg not in ('fa','en','auto'):await api(token,'sendMessage',chat_id=uid,text=t('از /language fa ، /language en یا /language auto استفاده کن.','Use /language fa, /language en or /language auto.'));return True
        await store.set_language(uid,arg);lang=await store.language(uid,locale(u));await menu(store,api,token,base,uid,lang,'settings');return True

    if name in ('math','latex') or name=='start' and arg in SEEDS:
        mode=arg if name=='start' else name
        seed=seed_for(arg) if name=='math' else '='+arg if name=='latex' else SEEDS[mode]
        if len(seed)>32768:
            await api(token,'sendMessage',chat_id=uid,text=t('متن برای بازکردن در ویرایشگر بیش از حد طولانی است.','Source exceeds composer limit.'));return True
        url=base+'/?ticket='+await store.put('ticket',uid,seed);await api(token,'sendMessage',chat_id=uid,text=t('ویرایشگر آماده است.','Composer is ready.'),reply_markup={'inline_keyboard':[[{'text':t('بازکردن ویرایشگر','Open composer'),'web_app':{'url':url}}]]});return True
    if name=='widget':
        kind=arg or 'graph'
        if kind not in WIDGET_KINDS:
            await api(token,'sendMessage',chat_id=uid,text=t('از /widget graph ، /widget fraction ، /widget matrix یا /widget steps استفاده کن.','Use /widget graph, /widget fraction, /widget matrix or /widget steps.'));return True
        k,v=INITIAL[kind]
        await send_demo(store,api,token,base,uid,lang,k,v,compile_input);return True
    if name in ('method','management'):
        choices=('visual','latex') if name=='method' else ('on','off')
        if arg not in choices:
            await api(token,'sendMessage',chat_id=uid,text=' / '.join('/'+name+' '+v for v in choices));return True
        await store.set_preference(uid,name,arg);await menu(store,api,token,base,uid,lang,'settings');return True
    if name=='feedback' and arg:
        if arg not in ('keyboard','delivery','other'):
            await api(token,'sendMessage',chat_id=uid,text=t('فقط یکی از keyboard، delivery، other را وارد کن؛ هیچ متن خصوصی ثبت نمی‌شود.','Choose keyboard, delivery or other only; no private text is recorded.'));return True
        await store.count_metric('feedback_'+arg);await api(token,'sendMessage',chat_id=uid,text=t('دستهٔ خطا ثبت شد؛ متن پیام ذخیره نشد.','Issue category counted; no message text stored.'));return True
    if name=='cancel':await api(token,'sendMessage',chat_id=uid,text=t('عملیات جدیدی شروع نمی‌شود؛ پیش‌نویس ویرایشگر حفظ شده است.','No new operation started; the composer draft is preserved.'));return True
    page={'start':'home','help':'help','examples':'examples','settings':'settings','language':'settings','privacy':'privacy','feedback':'feedback'}.get(name)
    if page:await menu(store,api,token,base,uid,lang,page);return True
    await api(token,'sendMessage',chat_id=uid,text=t('دستور ناشناخته؛ /help','Unknown command; /help'));return True
