"""CT path reranker. Uses physical coordinates, topology and predictions, never outcomes."""
import numpy as np
from gap import contextual
from scipy.special import log_expit
def revise(tab,score,support,raw,path,crossing):
    loc=tab[:,6:9].astype(int)
    h=loc[:,2];edge=np.c_[loc[:,:2],loc[:,:2]+np.c_[1-h,h]]
    weakest=path[:,[5,52,99]].min(1)+20*log_expit(support)
    adj=contextual(edge,weakest)
    x=adj[:,1];y=adj[:,2]
    surround=(x-30)/10+.65+.1*np.clip(y-10,-30,10)+.15*crossing
    lo,hi,avg,mn,mx,std,spread=raw[:,:7].T
    deep=(lo-avg-spread)/20+4*log_expit(support)-1.35
    direct=score+.025*np.clip(crossing+2,-3,3)
    return np.maximum.reduce([deep,direct,surround])
