from pathlib import Path
import numpy as np,sys
base=Path(__file__).resolve().parent
dest=base/'preview'
dest.mkdir(exist_ok=True)
prev=base.parents[2]/'outputs/Threadline Passage'
from verify import ordering as order
import csv,json
q=dict(np.load(base/'pairs/main.npz'));z=dict(np.load(prev/'audit.npz'))
r=order(q['score']);p=order(q['relay']);h=z['hard']
y=q['ref']
ids=np.r_[h[p[h]>1375],h[p[h]<=1375],np.flatnonzero((y==1)&(p<=1375)&(r>1375)),np.setdiff1d(np.flatnonzero((y==1)&(p>1375)&(r<=1375)),h)]
items=[]
cases={int(m['index']):m for m in csv.DictReader((prev/'case-review.csv').open())}
names=(base.parent/'sheet-test/cubes.txt').read_text().splitlines()
with (dest/'cases.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['case','index','region','row','column','horizontal','relay','span','agree','differ','unscored','earlier_traces'])
 for i in ids:
    j=int(z['cube'][i]);k=int(np.sum(z['cube'][:i]==j))
    ct=np.load(base.parent/'blind'/f'patch{j}.npy',mmap_mode='r')[k]
    subset=('Retained' if p[i]<=1375 else 'Recovered' if r[i]<=1375 else 'Still outside') if i in h else ('Displaced' if p[i]<=1375 else 'Other gains')
    m=cases.get(i)
    traces=int(m['supporting_traces_of_9_samples']) if m else None
    a,b=z['jitter'][i]
    known=(a[:,None]>0)&(b[None]>0)
    same=known&(a[:,None]==b[None])
    pairs=[int(same.sum()),int(known.sum()-same.sum()),int((~known).sum())]
    row,col,axis=map(int,q['tab'][i,6:9])
    w.writerow([subset,i,names[j],row,col,axis,p[i],r[i],*pairs,traces])
    items.append(dict(group=subset,region=names[j],row=row,col=col,axis=axis,rank=int(r[i]),prior=int(p[i]),views=ct[[1,2,3]].reshape(3,-1).tolist(),labels=z['jitter'][i].tolist(),traces=traces,pairs=pairs))
assert len(set(ids))==len(ids)==25
html=(base.parent/'passage/layout.html').read_text('utf-8-sig')
html=html[:html.index('<header>')]+"""<header>THREADLINE · SPAN · SCROLL 1</header>
<h1>Which links changed priority?</h1>
<p>At a fixed budget of 1,375, Span brought five of the eight missed disagreements into review. Three remain outside. The labels shown here are used for evaluation only. The CT scorer keeps the original geometry.</p>
<nav><a href="README.md">Study notes</a><a href="cases.csv">All 25 cases</a><a href="metrics.csv">Benchmarks</a><a href="../Relay/DATA.md">Credits</a></nav>
"""+html[html.index('<div id="bar">'):]
html=html[:html.index('<h2>What the extra')]+"""<h2>What the ranking trades away</h2>
<p>Of 110 disagreements flagged by Relay, Span kept 106 and displaced four. It added ten, including five difficult cases. Alerts on matching IDs went from 872 to 868 and those with unknown IDs from 393 to 391. These comparisons informed model selection. A different ID is a reason to investigate, never proof of a sheet jump.</p>
<p>Choose a case group to inspect the gains and losses. Each reference cell samples a pair of nearby voxels. Those 49 checks share data and cannot independently certify the correct sheet.</p>
"""+html[html.index('<script>'):]
html=html.replace('<title>Threadline Passage','<title>Threadline Relay').replace("['Nine remaining','New alerts','New losses','Earlier losses','Inside both']","['Recovered','Still outside','Retained','Displaced','Other gains']").replace("'Saddle '+fmt(d.prior)+' → Passage '","'Relay '+fmt(d.prior)+' → Span '").replace("=d.traces+' earlier","=d.traces===null?'No archived trace comparison for this link.':d.traces+' earlier")
(dest/'index.html').write_text(html.replace('@@DATA@@',json.dumps(items,separators=(',',':'))),encoding='utf8')
print(len(ids))
