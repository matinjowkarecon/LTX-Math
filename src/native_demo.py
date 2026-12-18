"""Native rich-message fallback while Telegram HTML widgets are unavailable.
State is bounded and encoded in bot-issued callbacks, never arbitrary user source.
"""
import re

INITIAL={'graph':('g',(1,)), 'fraction':('f',(1,2)), 'matrix':('m',(1,0,0,1)), 'steps':('s',(0,))}

def valid(kind,v):
    if kind=='g':return len(v)==1 and -3<=v[0]<=3
    if kind=='f':return len(v)==2 and -9<=v[0]<=9 and 1<=v[1]<=9
    if kind=='m':return len(v)==4 and all(-9<=x<=9 for x in v)
    if kind=='s':return len(v)==1 and 0<=v[0]<=2
    return False

def encode(kind,v,open_editor=False):
    assert valid(kind,v)
    out='ltxw:'+('o:' if open_editor else 'u:')+kind+':'+','.join(map(str,v))
    assert len(out.encode())<=64
    return out

def decode(data):
    match=re.fullmatch(r'ltxw:([ou]):([gfms]):(-?[0-9](?:,-?[0-9]){0,3})',data) if isinstance(data,str) else None
    if not match:return None
    op,k,raw=match.groups();v=tuple(map(int,raw.split(',')))
    return (op,k,v) if valid(k,v) else None

def model(k,v,lang):
    assert valid(k,v)
    t=lambda fa,en:fa if lang=='fa' else en
    rows=[]
    def button(label,values,kind=k):return {'text':label,'callback_data':encode(kind,values)}
    def change(i,label):
        row=[]
        for delta in (-1,1):
            n=list(v);n[i]+=delta;n=tuple(n)
            if valid(k,n):row.append(button(label+(' −' if delta==-1 else ' +'),n))
        if row:rows.append(row)
    note=t('نمونهٔ تعاملی با دکمه‌های تلگرام؛ ویجت HTML فعلاً در دسترس نیست.','Interactive Telegram buttons; HTML widgets are currently unavailable.')
    if k=='g':
        a=v[0];expr=rf'y=({a})x^2';seed='$$'+expr+'$$'
        title=t('تابع درجه دوم — جدول نقاط','Quadratic function — value table')
        source='!ltxdoc\n::heading 2 '+title+'\n'+note+'\n'+seed+'\n::table\n$x$ | $y$\n'+'\n'.join(f'{x} | {a*x*x}' for x in range(-2,3))+'\n::end'
        change(0,'a')
    elif k=='f':
        n,d=v;seed='$$'+rf'\frac{{{n}}}{{{d}}}'+'$$';title=t('کسر','Fraction');source=title+'\n'+note+'\n'+seed
        change(0,t('صورت','Numerator'));change(1,t('مخرج','Denominator'))
    elif k=='m':
        a,b,c,d=v;seed='$$'+rf'A=\begin{{pmatrix}}{a}&{b}\\{c}&{d}\end{{pmatrix}}'+'$$';source=t('ماتریس و دترمینان','Matrix and determinant')+'\n'+note+'\n'+seed+'\n$$'+rf'\det A={a*d-b*c}'+'$$'
        for i in range(4):change(i,f'a{i//2+1}{i%2+1}')
    else:
        i=v[0];lines=('2x+3=7','2x=4','x=2');seed='$$'+lines[i]+'$$';source=t(f'حل معادله — مرحله {i+1}/3',f'Equation — step {i+1}/3')+'\n'+note+'\n'+seed
        change(0,t('مرحله','Step'))
    initial=next(x[1] for x in INITIAL.values() if x[0]==k)
    if v!=initial:rows.append([button(t('بازنشانی','Reset'),initial)])
    rows.append([{'text':t('ویرایش در کامپوزر','Edit in composer'),'callback_data':encode(k,v,True)}])
    return source,seed,{'inline_keyboard':rows}

async def send_demo(store,api,token,base,uid,lang,k,v,compile_input,message_id=None):
    source,seed,markup=model(k,v,lang)
    payload={'chat_id':uid,'rich_message':compile_input(source)['payload'],'reply_markup':markup}
    if message_id is None:await api(token,'sendRichMessage',**payload)
    else:await api(token,'editMessageText',message_id=message_id,**payload)

async def callback_demo(q,store,api,token,base,allowed,compile_input):
    u=q.get('from') or {};uid=u.get('id');m=q.get('message') or {};chat=m.get('chat') or {};qid=q.get('id');state=decode(q.get('data'))
    if not isinstance(qid,str):return
    permitted=uid in allowed and chat.get('type')=='private' and chat.get('id')==uid and type(m.get('message_id')) is int and state is not None
    await api(token,'answerCallbackQuery',callback_query_id=qid,**({} if permitted else {'text':'Unavailable'}))
    if not permitted:return
    lang=await store.language(uid,'fa' if str(u.get('language_code','')).lower().startswith('fa') else 'en')
    op,k,v=state
    if op=='o':
        _,seed,_=model(k,v,lang);url=base+'/?ticket='+await store.put('ticket',uid,seed)
        fa=lang=='fa';await api(token,'sendMessage',chat_id=uid,text='ویرایشگر آماده است.' if fa else 'Composer is ready.',reply_markup={'inline_keyboard':[[{'text':'بازکردن ویرایشگر' if fa else 'Open composer','web_app':{'url':url}}]]})
    else:await send_demo(store,api,token,base,uid,lang,k,v,compile_input,m['message_id'])
