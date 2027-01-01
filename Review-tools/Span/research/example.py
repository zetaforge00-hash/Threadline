from pathlib import Path
import sys,numpy as np
from span import rank
root=Path.cwd().parent
source=root/'release/Review-tools/Relay'
sys.path.insert(0,str(source/'source'))
from components import components
from ranking import order
with np.load(source/'seam.npz') as a:
    sc=rank(a['tab'],components(a['ct'],a['tab']))
    np.save('example.npy',sc)
    print('sample',sc.shape,flush=True)
    assert np.isfinite(sc).all()
with np.load(source/'example.npz') as a:
    np.testing.assert_allclose(sc[:,2],a['t'],atol=1.e-5,rtol=1.e-5)
print('baseline ok',flush=True)
