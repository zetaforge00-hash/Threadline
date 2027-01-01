"""Score a new CT crop and build an offline review desk without labels."""
from pathlib import Path
import argparse,sys,csv
import numpy as np
from contour import contour
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Span'))
from span import rank
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'Relay'/'source'))
from desk import build
from cards import groups
from ranking import order
def make(tab,sc,pred,strip,budget,html,short=None):
    if not 1<=budget<=len(tab):raise ValueError('Invalid budget')
    s,p,r,x=sc.T
    bounded=r+.5*np.clip(x-r,-.1,.1)
    methods=dict(Saddle=s,Passage=p,Relay=r,Span=x,Bounded=bounded,Contour=contour(tab,np.zeros(len(tab),int),r,pred,x))
    rankings={name:order(value) for name,value in methods.items()}
    cards={name:groups(tab,np.zeros(len(tab)),v,budget) for name,v in rankings.items()}
    for name,queue in cards.items():
        assert sorted(i for _,ix in queue for i in ix)==list(np.flatnonzero(rankings[name]<=budget))
        print(name,len(queue),flush=True)
    if short is not None:
        if not 1<=short<budget:raise ValueError('Short queue must be smaller than the primary queue')
        cards[f'Contour ({short:,} links)']=groups(tab,np.zeros(len(tab)),rankings['Contour'],short)
    build(tab,cards,strip,html)
    return rankings
if __name__=='__main__':
    from components import components
    from native import image
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input');parser.add_argument('new_html');parser.add_argument('new_csv')
    parser.add_argument('budget',type=int)
    parser.add_argument('--short',type=int,help='Add a smaller Contour queue using this many links')
    args=parser.parse_args()
    if Path(args.new_csv).exists():raise FileExistsError(args.new_csv)
    with np.load(args.input,allow_pickle=False) as a:ct,tab=a['ct'],a['tab']
    f=components(ct,tab)
    scores=rank(tab,f)
    positions=make(tab,scores,f['pred'],lambda i:image(ct,tab[i:i+1,:3],tab[i:i+1,3:6])[0],args.budget,args.new_html,args.short)
    import os,html
    target=Path(args.new_html)
    try:link=Path(os.path.relpath(D.parent/'Relay'/'DATA.md',target.parent)).as_posix()
    except ValueError:link='https://github.com/zetaforge00-hash/Threadline/blob/main/Review-tools/Relay/DATA.md'
    target.write_bytes(target.read_bytes().replace(b'href="DATA.md"',('href="'+html.escape(link)+'"').encode()))
    with open(args.new_csv,'x',newline='') as f:
        w=csv.writer(f)
        w.writerow(['index','row','column','horizontal',*positions])
        for i in np.argsort(positions['Contour']):w.writerow([i,*tab[i,6:].astype(int),*[r[i] for r in positions.values()]])
