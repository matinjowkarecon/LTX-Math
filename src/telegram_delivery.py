"""Bounded native-rich delivery helpers. No speculative transformations."""
from scientific_core import Invalid

MAX_TEXT=32768
MAX_BLOCKS=500
MAX_NESTING=16

def metrics(payload):
    """Bounded native Rich Message subset; count visible text and nested blocks."""
    count=0
    def depthcheck(depth):
        if depth>MAX_NESTING:raise Invalid('Rich message nesting exceeds 16 levels.')
    def atom(x,depth):
        depthcheck(depth)
        if isinstance(x,str):return len(x)
        if isinstance(x,list):return sum(atom(y,depth+1) for y in x)
        if not isinstance(x,dict):raise Invalid('Invalid rich text node.')
        if x.get('type')=='mathematical_expression' and isinstance(x.get('expression'),str):return len(x['expression'])
        if x.get('type') in ('bold','italic','underline','strikethrough','marked','spoiler','code','subscript','superscript','url') and 'text' in x:return atom(x['text'],depth+1)
        raise Invalid('Unsupported rich text node.')
    def group(values,depth):
        if not isinstance(values,list) or not values:raise Invalid('Empty rich message block group.')
        return sum(block(x,depth) for x in values)
    def block(x,depth):
        nonlocal count
        depthcheck(depth);count+=1
        if not isinstance(x,dict):raise Invalid('Invalid rich message block.')
        kind=x.get('type')
        if kind=='paragraph':return atom(x.get('text'),depth+1)
        if kind=='mathematical_expression':return atom(x,depth)
        if kind=='heading' and type(x.get('size')) is int and 1<=x['size']<=6:return atom(x.get('text'),depth+1)
        if kind=='divider':return 0
        if kind in ('blockquote','details'):
            return (atom(x.get('summary'),depth+1) if kind=='details' else 0)+group(x.get('blocks'),depth+1)
        if kind=='list':
            items=x.get('items')
            if not isinstance(items,list) or not items or len(items)>50:raise Invalid('Invalid list.')
            if any(not isinstance(y,dict) for y in items):raise Invalid('Invalid list item.')
            return sum(group(y.get('blocks'),depth+1) for y in items)
        if kind=='table':
            cells=x.get('cells')
            if not isinstance(cells,list) or not 1<=len(cells)<=30 or any(not isinstance(row,list) or not 1<=len(row)<=10 for row in cells) or len({len(row) for row in cells})!=1:raise Invalid('Invalid table.')
            if any(not isinstance(c,dict) or 'text' not in c for row in cells for c in row):raise Invalid('Invalid table cell.')
            return sum(atom(c['text'],depth+1) for row in cells for c in row)
        raise Invalid('Unsupported rich message block.')
    if not isinstance(payload,dict):raise Invalid('Invalid rich message.')
    characters=group(payload.get('blocks'),1)
    return {'characters':characters,'blocks':count}

def checked(obj):
    m=metrics(obj['payload'])
    if m['characters']>MAX_TEXT or m['blocks']>MAX_BLOCKS:raise Invalid('Rich message exceeds Telegram limits; shorten it or split at a paragraph boundary.')
    return obj

def split_payload(payload,characters=3500,blocks=80):
    """Explicit partition; do not change or bisect any scientific block."""
    checked({'payload':payload})
    out=[];group=[];used=0;count=0
    for b in payload['blocks']:
        m=metrics({**payload,'blocks':[b]});n=m['characters']
        if n>characters or m['blocks']>blocks:raise Invalid('A single block exceeds the split target; split that paragraph manually.')
        if group and (used+n>characters or count+m['blocks']>blocks):out.append({**payload,'blocks':group});group=[];used=0;count=0
        group.append(b);used+=n;count+=m['blocks']
    if group:out.append({**payload,'blocks':group})
    return out
