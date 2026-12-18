"""Temporary private message management, never arbitrary chat or inline editing."""
import json, difflib
from scientific_core import Invalid
from telegram_delivery import split_payload

# Telegram text is limited to 4096 characters. A conservative UTF-16 budget
# preserves astral symbols as whole code points and never truncates source.
def source_chunks(source, budget=3900):
    if not isinstance(source,str) or not source or type(budget) is not int or budget<2:raise Invalid('Source unavailable.')
    out=[];start=0;used=0
    for i,c in enumerate(source):
        width=2 if ord(c)>0xffff else 1
        if used+width>budget:
            out.append(source[start:i]);start=i;used=0
        used+=width
    out.append(source[start:]);return out

def sent_key(uid,mid):
    if type(uid) is not int or uid<=0 or type(mid) is not int or mid<=0:raise Invalid('Invalid message reference.')
    return f'{uid}:{mid}'

def sent_record(uid,response,source,payload):
    # The identifier must originate from Telegram's confirmed send response.
    if type(uid) is not int or uid<=0 or not isinstance(response,dict) or not isinstance(response.get('chat'),dict) or response['chat'].get('id')!=uid or response['chat'].get('type')!='private':return None
    mid=response.get('message_id')
    if type(mid) is not int or mid<=0:return None
    return sent_key(uid,mid),{'source':source,'payload':payload}

async def remember(store,uid,response,source,payload):
    if await store.preference(uid,'management','on')=='off':return
    pair=sent_record(uid,response,source,payload)
    if pair:await store.remember_sent(uid,*pair)

def revision(record,source,payload):
    # Bounded, temporary history. Never silently truncate a source or payload.
    past=[{k:record[k] for k in ('source','payload')},*record.get('previous',[])]
    out={'source':source,'payload':payload,'previous':[]}
    for item in past[:4]:
        candidate={**out,'previous':[*out['previous'],item]}
        if len(json.dumps(candidate,ensure_ascii=False).encode())>256000:break
        out=candidate
    return out

def math_atoms(value):
    if isinstance(value,list):
        for item in value:yield from math_atoms(item)
    elif isinstance(value,dict):
        if value.get('type')=='mathematical_expression' and isinstance(value.get('expression'),str):yield value['expression']
        else:
            for item in value.values():yield from math_atoms(item)

def select_index(arg,items):
    if not arg.isascii() or not arg.isdecimal() or len(arg)>3:return None
    n=int(arg)
    return items[n-1] if 1<=n<=len(items) else None

async def route_private(name,arg,m,store,api,token,base,uid,lang,compile_input,seed_for):
    if name not in ('source','reuse','duplicate','edit','cleardrafts','versions','restore','compare','formula','block','fork','replymath','split'):return False
    t=lambda fa,en:fa if lang=='fa' else en
    async def tell(text,**kw):return await api(token,'sendMessage',chat_id=uid,text=text,**kw)
    if name=='cleardrafts':
        if arg!='confirm':await tell(t('برای حذف پیش‌نویس‌ها و سورس‌های موقت سرور، /cleardrafts confirm را بفرست. پیام‌های ارسال‌شده و نسخهٔ محلی ویرایشگر حذف نمی‌شوند.','Send /cleardrafts confirm to remove temporary server drafts and sources. Sent messages and local editor drafts are not deleted.'));return True
        await store.clear_drafts(uid);await tell(t('پیش‌نویس‌ها و سورس‌های موقت سرور حذف شدند. پیام‌های تلگرام و حافظهٔ محلی ویرایشگر تغییری نکردند.','Temporary server drafts and sources cleared. Telegram messages and local editor storage are unchanged.'));return True
    if await store.preference(uid,'management','on')=='off':
        await tell(t('مدیریت پیام غیرفعال است. /management on برای فعال‌سازی.','Message management is disabled. Use /management on to enable.'));return True
    if name not in ('edit','source','restore','compare','formula','block','fork','replymath','split') and arg:
        await tell(t('دستور را بدون متن اضافی، در پاسخ به پیام علمی بات بفرست.','Reply to a scientific bot message with the command alone.'));return True
    r=m.get('reply_to_message')
    mid=r.get('message_id') if isinstance(r,dict) else None
    if type(mid) is not int or mid<=0 or (isinstance(r.get('chat'),dict) and r['chat'].get('id')!=uid):
        await tell(t('این دستور را در پاسخ به پیام علمی همین بات در چت خصوصی بفرست.','Reply to a scientific message from this bot in its private chat.'));return True
    k=sent_key(uid,mid);v=await store.get('sent',k)
    if not v or v[0]!=str(uid):
        await tell(t('سورس موقت این پیام در دسترس نیست یا منقضی شده است.','This message has no available temporary source, or it has expired.'));return True
    record=v[1];source=record['source'];payload=record['payload']
    versions=[{'source':source,'payload':payload},*record.get('previous',[])]
    if name=='split':
        try:parts=split_payload(payload)
        except Invalid:
            await tell(t('یک بلوک بیش از حد بلند است؛ آن را دستی در ویرایشگر تقسیم کن.','A block is too long; split it manually in the composer.'));return True
        if len(parts)==1:await tell(t('این پیام به تقسیم نیاز ندارد.','This message does not need splitting.'));return True
        if arg!='confirm':
            await tell(t(f'پیام به {len(parts)} بخش بدون تغییر محتوا تقسیم می‌شود. برای ارسال، در پاسخ به همین پیام علمی /split confirm را بفرست.',f'{len(parts)} exact parts; reply to the original scientific message with /split confirm to send.'));return True
        completed=0
        for part in parts:
            try:
                result=await api(token,'sendRichMessage',chat_id=uid,rich_message=part)
                if sent_record(uid,result,'',part) is None:raise RuntimeError('Unconfirmed part')
                completed+=1
            except Exception:
                await tell(t(f'{completed} از {len(parts)} بخش تأیید شد؛ نتیجهٔ بخش بعدی نامشخص است. ارسال خودکار تکرار نمی‌شود.',f'{completed} of {len(parts)} confirmed; next part unconfirmed. No automatic resend.'));return True
        await tell(t(f'هر {completed} بخش ارسال شد.','All '+str(completed)+' parts confirmed.'));return True
    if name=='versions':
        await tell(t(f'{len(versions)} نسخهٔ موقت موجود است؛ ۱ نسخهٔ جاری است. /source 2 برای سورس قبلی، /compare 2 برای مقایسه، /restore 2 برای بازگردانی.',f'{len(versions)} temporary versions available; 1 is current. /source 2 for previous source, /compare 2 to compare, /restore 2 to restore.'));return True
    if name in ('source','restore','compare','fork') and (arg or name!='source'):
        chosen=select_index(arg,versions)
        if chosen is None:
            await tell(t('شمارهٔ نسخه را بررسی کن؛ /versions','Invalid revision number; /versions'));return True
        if name in ('source','fork'):source=chosen['source']
        if name=='compare':
            diff=''.join(difflib.unified_diff(chosen['source'].splitlines(keepends=True),source.splitlines(keepends=True),fromfile='selected',tofile='current'))
            if not diff:await tell(t('سورس‌ها یکسان‌اند.','Sources are identical.'));return True
            if len(diff.encode('utf-16-le'))//2>3900:await tell(t('مقایسه طولانی است؛ دو سورس را با /source دریافت کن.','Diff exceeds message limit; retrieve both sources using /source.'));return True
            await tell(diff,link_preview_options={'is_disabled':True});return True
    if name in ('formula','block'):
        items=list(math_atoms(payload.get('blocks',[]))) if name=='formula' else payload.get('blocks',[])
        if not arg:
            await tell(t(f'{len(items)} مورد موجود است؛ شماره را بعد از دستور بنویس.',f'{len(items)} items available; append an item number.'));return True
        chosen=select_index(arg,items)
        if chosen is None:await tell(t('شمارهٔ مورد نامعتبر است.','Invalid item number.'));return True
        if name=='formula':
            extracted='$$'+chosen+'$$'
            try:compiled=compile_input(extracted)['payload']
            except Invalid:await tell(t('تبدیل دقیق ممکن نیست.','Lossless extraction unavailable.'));return True
            if compiled.get('blocks')!=[{'type':'mathematical_expression','expression':chosen}]:await tell(t('تبدیل دقیق ممکن نیست.','Lossless extraction unavailable.'));return True
            url=base+'/?ticket='+await store.put('ticket',uid,extracted)
            await tell(t('فرمول انتخاب‌شده آمادهٔ استفادهٔ مجدد است.','Selected formula ready to reuse.'),reply_markup={'inline_keyboard':[[{'text':t('ویرایش فرمول','Edit formula'),'web_app':{'url':url}}]]});return True
        # Exact block duplication, not a guessed reconstruction of its source.
        # A block may depend on surrounding formatting; current compiler emits
        # only self-contained paragraph/math blocks.
        if chosen.get('type') not in ('paragraph','mathematical_expression'):await tell(t('این نوع بلوک هنوز قابل استخراج نیست.','Block type not supported for extraction.'));return True
        await api(token,'sendRichMessage',chat_id=uid,rich_message={**payload,'blocks':[chosen]});return True
    if name=='source':
        chunks=source_chunks(source)
        if len(chunks)>1:await tell(t('سورس در چند پیام متوالی می‌آید؛ آن‌ها را بدون تغییر به هم وصل کن.','Source follows in consecutive messages; concatenate them without changes.'))
        for chunk in chunks:
            extra={}
            if len(chunk.encode('utf-16-le'))//2<=256:extra={'reply_markup':{'inline_keyboard':[[{'text':t('کپی سورس','Copy source'),'copy_text':{'text':chunk}}]]}}
            await tell(chunk,link_preview_options={'is_disabled':True},**extra)
        return True
    if name in ('reuse','fork'):
        seed=seed_for(source)
        if len(seed)>32768:
            await tell(t('سورس برای بازکردن در ویرایشگر بیش از حد طولانی است. از /source استفاده کن.','Source is too long to reopen. Use /source.'));return True
        url=base+'/?ticket='+await store.put('ticket',uid,seed)
        await tell(t('یک پیش‌نویس مستقل از سورس پیام باز کن.','Open an independent draft from the message source.'),reply_markup={'inline_keyboard':[[{'text':t('بازکردن ویرایشگر','Open composer'),'web_app':{'url':url}}]]});return True
    if name=='replymath':
        if not arg:await tell(t('بعد از /replymath متن یا فرمول پاسخ را بنویس.','Add your scientific reply after /replymath.'));return True
        try:new=compile_input(arg)['payload']
        except Invalid as exc:await tell(str(exc));return True
        response=await api(token,'sendRichMessage',chat_id=uid,rich_message=new,reply_parameters={'message_id':mid})
        await remember(store,uid,response,arg,new);return True
    if name=='duplicate':
        response=await api(token,'sendRichMessage',chat_id=uid,rich_message=payload)
        await remember(store,uid,response,source,payload);return True
    if name=='edit' and not arg:
        await tell(t('در پاسخ به پیام بنویس: /edit و سپس سورس کامل جایگزین.','Reply with /edit followed by the complete replacement source.'));return True
    if name=='restore':
        arg=chosen['source'];new=chosen['payload']
    else:
        try:new=compile_input(arg)['payload']
        except Invalid as exc:await tell(str(exc));return True
    if new==payload and arg==record['source']:
        await tell(t('این نسخه هم‌اکنون فعال است.','This version is already current.'));return True
    # Consume the exact current revision atomically. No automatic retries on
    # uncertain Telegram writes; if edit fails, require a new source rather
    # than making a stale record available for reuse or further edits.
    if not await store.consume_sent(uid,k,record):
        await tell(t('پیام تغییر کرده یا سورس آن منقضی شده است.','Message changed or its source expired.'));return True
    try:
        # Explicit empty keyboard invalidates any old draft action attached to
        # this message. The new revision can be reused via a reply command.
        response=await api(token,'editMessageText',chat_id=uid,message_id=mid,rich_message=new,reply_markup={'inline_keyboard':[]})
        if sent_record(uid,response,arg,new) is None or response['message_id']!=mid:raise RuntimeError('Unknown edit outcome')
        await store.remember_sent(uid,k,revision(record,arg,new))
    except Exception:
        await tell(t('نتیجهٔ ویرایش تأیید نشد؛ پیام اصلی را بررسی کن. سورس موقت قبلی دیگر برای ویرایش قابل استفاده نیست.','Edit was not confirmed; check the original message. The old temporary source is no longer available for editing.'));return True
    return True
