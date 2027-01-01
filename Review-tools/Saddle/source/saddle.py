"""Saddle score. Computation uses only edge profile, coordinates and CT model outputs."""
import numpy as np
from ranking import priority
from scipy.special import log_expit
from gradient import gradient
def scores(tab,prior,support,features):
    loc=tab[:,6:9].astype(int)
    if not np.array_equal(loc,tab[:,6:9]) or (loc<0).any() or loc[:,2].max()>1:raise ValueError('Invalid grid')
    old=priority(loc,prior,support)
    deform=gradient(loc,tab[:,:6])[:,6]
    lo,hi,avg,mn,mx,std,spread=features[:,:7].T
    profile=(lo-avg-spread)/20+4*log_expit(support)-1.35
    regular=old+.06*deform+.01*std
    return old,np.maximum(regular,profile)
