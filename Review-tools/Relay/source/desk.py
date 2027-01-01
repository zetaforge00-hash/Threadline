from pathlib import Path
from cards import groups
import numpy as np,base64,json

def build(tab,sets,strip,output):
    pack={};images={}
    for name,blocks in sets.items():
        pack[name]=[]
        for (_,r,c),keys in blocks:
            item=[]
            for k in keys:
                row,col,a=map(int,tab[k,6:])
                item.append([int(k),row,col,a])
                if str(k) not in images:
                    x=strip(k)
                    if x.shape!=(5,21,25) or x.dtype!=np.uint8:raise ValueError('Expected five CT strips')
                    images[str(k)]=base64.b64encode(x.tobytes()).decode()
            pack[name].append([r,c,item])
    template=Path(__file__).with_name('desk.in').read_text('utf-8-sig')
    data=json.dumps([pack,images],separators=(',',':')).replace('<',r'\u003c')
    with Path(output).open('x',encoding='utf8') as f:f.write(template.replace('@@DESK@@',data))

if __name__=='__main__':
    import argparse
    from components import components
    from relay import rank_mesh,order
    from native import image
    cli=argparse.ArgumentParser()
    cli.add_argument('input');cli.add_argument('new_html');cli.add_argument('budget',type=int)
    args=cli.parse_args()
    with np.load(args.input,allow_pickle=False) as a:ct=a['ct'];tab=a['tab']
    scores=rank_mesh(tab,**components(ct,tab))
    sets={name:groups(tab,np.zeros(len(tab)),order(s),args.budget) for name,s in zip(['Saddle','Passage','Relay'],scores)}
    build(tab,sets,lambda i:image(ct,tab[i:i+1,:3],tab[i:i+1,3:6])[0],args.new_html)
