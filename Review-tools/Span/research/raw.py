import sys,time,shutil
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent
work=base.parent;study=work.parents[1]/'outputs/Threadline Relay'
sys.path.insert(0,str(study/'source'))
import components
components.D=study
for f in ['network.npz','support.ubj','crossing.ubj']:shutil.copyfile(study/f,base/f)
sys.path.insert(0,str(work/'flux'))
from local_data import read
for _ in range(200):
    if (base/'unseen.npz').exists():break
    time.sleep(1)
with np.load(base/'unseen.npz') as a:tab=a['tab'];cube=a['cube']
for j in np.unique(cube):
    dest=base/f'u{j}.npz'
    if dest.exists():continue
    ct=read(j,'volume')
    sub=tab[cube==j]
    start=time.time()
    f=components.components(ct,sub)
    np.savez(dest,**f)
    print(int(j),len(sub),round(time.time()-start,1),flush=True)

