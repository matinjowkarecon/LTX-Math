"""Pure configuration and Mini App identity checks; never log raw data."""
import hashlib,hmac,json,re,time
from urllib.parse import parse_qsl

class AuthError(ValueError): pass

def configured_users(raw,public=False):
    if raw is None or not raw.strip(): return None if public else set()
    if not re.fullmatch(r'\s*[1-9][0-9]*(?:\s*,\s*[1-9][0-9]*)*\s*',raw): raise ValueError('Invalid allowlist configuration')
    return {int(x) for x in raw.split(',')}

def validated_uid(raw,token,*,now=None,max_age=1800):
    """Telegram first-party HMAC. Duplicate fields, stale and future data denied."""
    try:
        if not isinstance(raw,str) or not 0<len(raw)<=16384: raise ValueError()
        pairs=parse_qsl(raw,strict_parsing=True,max_num_fields=32,encoding='utf-8',errors='strict')
        fields=dict(pairs)
        if len(fields)!=len(pairs): raise ValueError()
        supplied=fields.pop('hash')
        if not re.fullmatch(r'[0-9a-f]{64}',supplied): raise ValueError()
        secret=hmac.new(b'WebAppData',token.encode(),hashlib.sha256).digest()
        check='\n'.join(f'{k}={v}' for k,v in sorted(fields.items()))
        if not hmac.compare_digest(hmac.new(secret,check.encode(),hashlib.sha256).hexdigest(),supplied): raise ValueError()
        now=time.time() if now is None else now
        if not re.fullmatch(r'[0-9]{1,16}',fields['auth_date']): raise ValueError()
        def unique(pairs):
            result=dict(pairs)
            if len(result)!=len(pairs): raise ValueError()
            return result
        stamp=int(fields['auth_date']); uid=json.loads(fields['user'],object_pairs_hook=unique)['id']
        if stamp>now+30 or now-stamp>max_age or type(uid)!=int or uid<=0: raise ValueError()
        return uid
    except (ValueError,KeyError,TypeError,UnicodeError,AttributeError,RecursionError): raise AuthError('هویت تلگرام معتبر نیست؛ دوباره باز کن.') from None
