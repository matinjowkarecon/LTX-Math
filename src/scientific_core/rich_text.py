"""Explicit, bounded Rich Text syntax; never interprets legacy plain text.
Only native RichText objects, no HTML, external fetches or arbitrary schemes.
"""
import re
import unicodedata
from urllib.parse import urlsplit
from .model import Invalid

HEADER='!rich\n'
STYLES={'b':'bold','i':'italic','u':'underline','s':'strikethrough','mark':'marked','spoiler':'spoiler','code':'code','sub':'subscript','sup':'superscript'}
TAG=re.compile(r'\[\[([^\[\]\r\n]{1,2048})\]\]')

def fail():
    raise Invalid('قالب Rich Text نامعتبر یا ناقص است. لینک فقط http/https و قالب‌ها در یک پاراگراف مجازند.',code='rich_text_syntax')

def valid_url(value):
    if not value or len(value)>2000 or any(ord(c)<=32 or ord(c)==127 or c in '\\<>"\'[]$' or unicodedata.category(c) in ('Cc','Cf','Cs') for c in value):return False
    try:
        u=urlsplit(value)
        return u.scheme in ('http','https') and bool(u.hostname) and u.username is None and u.password is None and (u.port is None or 1<=u.port<=65535)
    except ValueError:return False

def parse_parts(parts):
    root=[];stack=[(None,None,root)];count=0
    def put(x):
        nonlocal count
        if isinstance(x,str) and not x:return
        dst=stack[-1][2]
        if isinstance(x,str) and dst and isinstance(dst[-1],str):dst[-1]+=x
        else:dst.append(x);count+=1
        if count>4096:fail()
    for part in parts:
        if not isinstance(part,str):
            if any(name in ('code','url') for name,_,_ in stack):fail()
            put(part);continue
        i=0
        while i<len(part):
            j=part.find('[[',i)
            if j<0:put(part[i:]);break
            put(part[i:j]);m=TAG.match(part,j)
            if not m:fail()
            tag=m.group(1);i=m.end()
            if tag.startswith('/'):
                name=tag[1:]
                if len(stack)==1 or stack[-1][0]!=name:fail()
                _,url,children=stack.pop()
                if not children or all(isinstance(x,str) and not x.strip() for x in children):fail()
                text=children[0] if len(children)==1 else children
                obj={'type':'url' if name=='url' else STYLES[name],'text':text}
                if url is not None:obj['url']=url
                put(obj)
            else:
                name,sep,url=tag.partition('=')
                if len(stack)>=7 or any(n in ('code','url') for n,_,_ in stack):fail()
                if name=='url':
                    if not sep or not valid_url(url):fail()
                elif name not in STYLES or sep:fail()
                stack.append((name,url if sep else None,[]))
    if len(stack)!=1:fail()
    return root

def direction(blocks):
    def texts(x):
        if isinstance(x,str):yield x
        elif isinstance(x,list):
            for child in x:yield from texts(child)
        elif isinstance(x,dict) and 'text' in x:yield from texts(x['text'])
    for b in blocks:
        for t in texts(b):
            for c in t:
                d=unicodedata.bidirectional(c)
                if d in ('L','R','AL'):return d!='L'
    return False
