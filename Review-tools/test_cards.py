from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/"Relay/source"))
from cards import groups
import numpy as np
edges=[(r,c,h) for r in range(3) for c in range(3) for h in range(2) if r+1-h<3 and c+h<3]
tab=np.c_[np.zeros((len(edges),6)),edges]
cover=np.array([sum(2**j for j,(r,c,h) in enumerate(edges) if (mask>>(3*r+c))&1 or (mask>>(3*(r+1-h)+c+h))&1) for mask in range(512)])
counts=np.array([i.bit_count() for i in range(512)])
for sub in range(1,4096):
 ix=[j for j in range(12) if sub>>j&1]
 n=len(ix)
 cards=groups(tab[ix],np.zeros(n),np.arange(1,n+1),n)
 assert len(cards)==counts[(cover&sub)==sub].min()
 assert sorted(i for key,ids in cards for i in ids)==list(range(n))
print('4095 grid subsets matched brute force')
