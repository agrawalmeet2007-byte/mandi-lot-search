import base64
import hashlib
import hmac
import json
import re
from datetime import datetime,timedelta,timezone

IST = timezone(timedelta(hours=5,minutes=30))
SORTS = {'price_asc':('price_paise','ASC'),'price_desc':('price_paise','DESC'),
         'newest':('arrived','DESC'),'oldest':('arrived','ASC')}

def indian(n):
    digits = str(n)
    tail = digits[-3:]
    head = digits[:-3]
    while head:
        tail = head[-2:]+','+tail
        head = head[:-2]
    return tail

def present(row):
    result = dict(row)
    paise = result['price_paise']
    result['display'] = dict(price_per_quintal=f'₹{indian(paise//100)}.{paise%100:02}',
                             quantity=indian(result['kg'])+' kg',
                             arrival=datetime.fromtimestamp(result['arrived'],IST).strftime('%d/%m/%Y %H:%M IST'))
    return result

def token(data, secret):
    raw = json.dumps(data,separators=(',',':')).encode()
    signature = hmac.digest(secret,raw,'sha256')
    return base64.urlsafe_b64encode(signature+raw).decode().rstrip('=')

def unpack(value, secret, fingerprint):
    try:
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,512}',value):
            raise ValueError
        blob = base64.urlsafe_b64decode(value+'='*(-len(value)%4))
        sig, raw = blob[:32],blob[32:]
        if not hmac.compare_digest(sig,hmac.digest(secret,raw,'sha256')):
            raise ValueError
        saved, ceiling, key, lot = json.loads(raw)
        if saved != fingerprint:
            raise ValueError
        return ceiling,key,lot
    except (ValueError,TypeError):
        raise ValueError('Invalid cursor for this search') from None

def query(db, params, secret):
    if set(params)-{'q','crop','state','sort','limit','cursor'}:
        raise ValueError('Unknown search parameter')
    sort = params.get('sort','newest')
    if sort not in SORTS:
        raise ValueError('Unknown sort order')
    raw_limit = params.get('limit','20')
    if not re.fullmatch(r'[1-9][0-9]{0,2}',raw_limit) or int(raw_limit)>100:
        raise ValueError('limit must be between 1 and 100')
    limit = int(raw_limit)
    filters = {}
    for name in ('q','crop','state'):
        if name in params:
            value = ' '.join(params[name].split()).lower()
            if not re.fullmatch('[a-z0-9]+(?: [a-z0-9]+)*',value) or len(value)>80:
                raise ValueError(f'{name} expects 1 to 80 English letters, digits or spaces')
            filters[name] = value
    fingerprint = hashlib.sha256(json.dumps([filters,sort],sort_keys=True).encode()).hexdigest()
    column,direction = SORTS[sort]
    where = ['id <= ?']
    if 'cursor' in params:
        ceiling,key,lot = unpack(params['cursor'],secret,fingerprint)
        op = '>' if direction=='ASC' else '<'
        where.append(f'({column},id) {op} (?,?)')
        args = [ceiling,key,lot]
    else:
        ceiling = db.execute('SELECT coalesce(max(id),0) FROM lots').fetchone()[0]
        args = [ceiling]
    if 'q' in filters:
        where.append('id IN (SELECT rowid FROM lot_words WHERE lot_words MATCH ?)')
        args.append(' AND '.join('"'+word+'"' for word in filters['q'].split()))
    for name in ('crop','state'):
        if name in filters:
            where.append(name+' = ?')
            args.append(filters[name].title())
    sql = 'SELECT * FROM lots WHERE '+' AND '.join(where)+f' ORDER BY {column} {direction},id {direction} LIMIT ?'
    return sql,[*args,limit+1],(fingerprint,ceiling,column,limit)

def page(db, params, secret):
    sql,args,(fingerprint,ceiling,column,limit) = query(db,params,secret)
    rows = db.execute(sql,args).fetchall()
    following = None
    if len(rows)>limit:
        last = rows[limit-1]
        following = token([fingerprint,ceiling,last[column],last['id']],secret)
    return dict(items=[present(row) for row in rows[:limit]],next_cursor=following)
