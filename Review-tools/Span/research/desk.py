from stage import *
cp(base/'review.py',dest/'review.py')
sys.path.insert(0,str(dest))
from review import make
a=dict(np.load(dest/'pairs/main.npz'))
q=dict(np.load(work/'relay/main.npz'))
assert np.array_equal(q['tab'],a['tab'])
g=q['group'];patches={};pos={}
for j in np.unique(g):
    patches[j]=np.load(work/f'blind/patch{int(j)}.npy',mmap_mode='r')
    pos[j]=np.flatnonzero(g==j)[0]
scores=np.column_stack([q['s'],q['p'],a['relay'],a['score']])
r=make(a['tab'],scores,lambda i:patches[g[i]][i-pos[g[i]]],1375,dest/'Desk.html')
f=dest/'Desk.html';f.write_text(f.read_text('utf8').replace('href="DATA.md"','href="../Relay/DATA.md"'),encoding='utf8')
assert (r['Span'][a['hard']]<=1375).sum()==13
