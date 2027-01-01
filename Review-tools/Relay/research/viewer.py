from stage import *
import json,csv
sys.path.insert(0,str(src))
from relay import order,relay
q=dict(np.load(dest/'main.npz'));z=dict(np.load(prev/'audit.npz'))
r=order(relay(q['tab'],q['p'],q['pred']));p=order(q['p']);h=z['hard']
y=q['ref']
ids=np.r_[h[p[h]>1375],h[p[h]<=1375],np.flatnonzero((y==1)&(p<=1375)&(r>1375)),np.setdiff1d(np.flatnonzero((y==1)&(p>1375)&(r<=1375)),h)]
items=[]
cases={int(m['index']):m for m in csv.DictReader((prev/'case-review.csv').open())}
names=(base.parent/'sheet-test/cubes.txt').read_text().splitlines()
with (dest/'cases.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['case','index','region','row','column','horizontal','passage','relay','agree','differ','unscored','earlier_traces'])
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
assert len(set(ids))==len(ids)==22
html=(base.parent/'passage/layout.html').read_text('utf-8-sig')
html=html[:html.index('<header>')]+"""<header>THREADLINE · RELAY · SCROLL 1</header>
<h1>Which links changed priority?</h1>
<p>At a fixed budget of 1,375, Relay brought one of the nine missed disagreements into review. Eight remain outside. The labels shown here are used for evaluation only. The CT scorer keeps the original geometry.</p>
<nav><a href="README.md">Study notes</a><a href="cases.csv">All 22 cases</a><a href="metrics.csv">Benchmarks</a><a href="DATA.md">Credits</a></nav>
"""+html[html.index('<div id="bar">'):]
html=html[:html.index('<h2>What the extra')]+"""<h2>What the ranking trades away</h2>
<p>Of the 109 disagreements highlighted by Passage, Relay kept 106 and displaced three. It added four, including one difficult case. Matching-ID alerts dropped from 873 to 872. Both methods returned 393 unverified links. A different ID is a reason to investigate, never proof of a sheet jump.</p>
<p>Choose a case group to inspect the gains and losses. Each reference cell samples a pair of nearby voxels. Those 49 checks share data and cannot independently certify the correct sheet.</p>
"""+html[html.index('<script>'):]
html=html.replace('<title>Threadline Passage','<title>Threadline Relay').replace("['Nine remaining','New alerts','New losses','Earlier losses','Inside both']","['Recovered','Still outside','Retained','Displaced','Other gains']").replace("'Saddle '+fmt(d.prior)+' → Passage '","'Passage '+fmt(d.prior)+' → Relay '").replace("=d.traces+' earlier","=d.traces===null?'No archived trace comparison for this link.':d.traces+' earlier")
(dest/'index.html').write_text(html.replace('@@DATA@@',json.dumps(items,separators=(',',':'))),encoding='utf8')
print(len(ids))
