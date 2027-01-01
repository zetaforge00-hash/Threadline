import numpy as np,sys
from pathlib import Path
from sensitivity import weights
base=Path(__file__).resolve().parent
src=base.parent/'release/Review-tools/Span/pairs'
work=base.parent
sys.path.insert(0,str(work/'flux'))
from local_data import read
na=[]
for name in ['main','transfer','other','cal','locked','second','additional','diagonals']:
    path=src if name not in ['additional','diagonals'] else base
    a=np.load(path/(name+'.npz'))
    if 'dist' in a:
        mask=a['dist']>5
        y=np.load(path/({'locked':'answers.npy','second':'second-labels.npy'}.get(name,name+'-labels.npy')))[mask]
        g=a['cube']
    else:
        mask=a['use'];y=a['ref']
        if name=='transfer':g=np.load(work/'relay/unseen.npz')['cube']
        elif name=='other':g=np.load(work.parents[1]/'outputs/Threadline Saddle/other-meshes.npz')['cube']
        else:g=a['group']
    na.append((name,a['tab'][mask],g[mask],y))
tab=np.vstack([x[1] for x in na]);g=np.concatenate([x[2] for x in na]);y=np.concatenate([x[3] for x in na])
lab=np.zeros((len(y),2,8),np.int32)
bits=(np.arange(8)[:,None]>>np.arange(3))&1
for j in np.unique(g):
    ii=np.flatnonzero(g==j)
    v=read(int(j),'mask')
    pos=tab[ii,:6].reshape(-1,2,3)
    near=v[tuple(np.rint(pos).astype(int).transpose(2,0,1)[::-1])]
    assert np.array_equal(y[ii],np.where(near.min(1)>0,near[:,0]!=near[:,1],-1))
    ids=np.floor(pos).astype(int)[:,:,None,:]+bits
    lab[ii]=v[tuple(ids.transpose(3,0,1,2)[::-1])]
    if int(j)%10==0:print('loaded',int(j),flush=True)
offset=0
for k,t,c,gt in na:
    labs=lab[offset:offset+len(t)];offset+=len(t)
    # Retain equality and unknowns only, renumbered independently within each link.
    vals=labs.reshape(-1,16)
    codes=np.zeros_like(vals,dtype='u1')
    for i in range(16):codes[:,i]=np.where(vals[:,i]>0,np.argmax(vals==vals[:,i,None],axis=1)+1,0)
    codes=codes.reshape(labs.shape);w=weights(t,codes)
    np.savez_compressed(base/(k+'-corners.npz'),codes=codes)
    print(k,len(t),sum(gt==1),int(((gt==1)&(w[:,0,0]>0)).sum()),flush=True)
    if k=='main':
        for i in [17880,31451,74854]:print(i,w[i].round(4).tolist(),flush=True)
