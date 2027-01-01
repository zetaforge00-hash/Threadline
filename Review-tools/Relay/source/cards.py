"""Minimum vertex cover for a 4-neighbor rectangular grid via bipartite matching."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from collections import defaultdict

def groups(tab,mesh,rank,budget):
    if not 1<=budget<=len(tab) or len(mesh)!=len(tab):raise ValueError('Invalid budget or mesh')
    if not np.array_equal(np.sort(rank),np.arange(1,len(rank)+1)):raise ValueError('Ranks must be unique')
    selected=np.argsort(rank)[:budget]
    links=[];freq=defaultdict(int)
    for i in selected:
        row,col,axis=map(int,tab[i,6:9]);m=int(mesh[i])
        if axis not in [0,1] or not np.array_equal(tab[i,6:9],[row,col,axis]):raise ValueError('Invalid grid link')
        a=(m,row,col);b=(m,row+1-axis,col+axis)
        if (row+col)%2:a,b=b,a
        links.append((a,b))
        freq[a]+=1;freq[b]+=1
    left=sorted(set(a for a,b in links));right=sorted(set(b for a,b in links))
    li={v:k for k,v in enumerate(left)};ri={v:k for k,v in enumerate(right)}
    graph=csr_matrix((np.ones(len(links)),([li[a] for a,b in links],[ri[b] for a,b in links])),shape=(len(left),len(right)))
    pair=maximum_bipartite_matching(graph,perm_type='column')
    back={v:i for i,v in enumerate(pair) if v>=0}
    waiting=list(np.flatnonzero(pair<0));L=set(waiting);R=set()
    while waiting:
        u=waiting.pop()
        for v in graph.indices[graph.indptr[u]:graph.indptr[u+1]]:
            if v==pair[u] or v in R:continue
            R.add(v)
            if back[v] not in L:
                L.add(back[v]);waiting.append(back[v])
    cover={a for i,a in enumerate(left) if i not in L}|{right[i] for i in R}
    answer=defaultdict(list)
    for i,(a,b) in zip(selected,links):
        v=min(cover.intersection((a,b)),key=lambda k:(-freq[k],k))
        answer[v].append(int(i))
    if len(answer)!=len(back) or sum(map(len,answer.values()))!=budget:raise RuntimeError('Invalid cover')
    return list(answer.items())
