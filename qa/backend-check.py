import pathlib,sys,json
sys.path.insert(0,str(pathlib.Path(sys.argv[1])/'src'))
from message import compose
checks=0
for expr in (r'\frac{3}{5}',r'\frac{2x+1}{5}',r'{x+1}^{12}',r'\sqrt{x+1}',r'2\times \pi =6',r'x\le 2',r'\frac{1/2}{3}',r'\frac{x}{y}',r'\int_0^1 x\,dx',r'\begin{pmatrix}1&0\\0&1\end{pmatrix}'):
    for display in (False,True):
        p={'type':'math','kind':'raw','fields':{'expr':expr},'display':display}
        msg={'parts':[{'type':'text','text':'پاسخ: ','style':'plain','url':'','new_line':False},p,{'type':'text','text':' done','style':'plain','url':'','new_line':False}]}
        r=compose(msg)
        assert len(r['local_preview'])==1
        assert expr in json.dumps(r['payload'],ensure_ascii=False).replace('\\\\','\\') or r['payload']['blocks'],expr
        # Verify the exact compiler expression; a server rejection is a failure.
        m=r['payload']['blocks'][1] if display else r['payload']['blocks'][0]['text'][1]
        assert m['type']=='mathematical_expression' and m['expression']==expr,(expr,m)
        checks+=1
print(f'{checks} exact mixed-message compiler cases passed')
