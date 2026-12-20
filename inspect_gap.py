"""Visualize the proposed B repair in three XY slices. No invented reference."""
from pathlib import Path
import argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from propose import crop,locate
from sources import mesh
from threadline import read_grid,interpolate

def cuts(a,h,z):
    def triangles(ar):
        return [np.stack([ar[:-1,:-1],ar[1:,:-1],ar[1:,1:]],2),
                np.stack([ar[:-1,:-1],ar[:-1,1:],ar[1:,1:]],2)]
    for points,mask in zip(triangles(a),triangles(h)):
        for tri,missing in zip(points.reshape(-1,3,3),mask.reshape(-1,3)):
            pts=[]
            for p,q in zip(tri,tri[[1,2,0]]):
                if (p[2]<z)!=(q[2]<z):
                    pts.append((p+(q-p)*(z-p[2])/(q[2]-p[2]))[:2])
            if len(pts)==2:yield np.asarray(pts),missing.any()

def inspect(folder):
    g=mesh('B')
    box,h=locate(g,51,831)
    full=read_grid(folder)
    m=np.zeros(g.shape[:2],bool);m[box]=h
    assert np.array_equal(full[~m],g[~m]) and (full[m]>0).all()
    p=full[box]
    ct,org=crop('B',interpolate(g[box],h),h)
    fig,axes=plt.subplots(2,3,figsize=(12.3,8.7),facecolor='#F7F6EF')
    fig.subplots_adjust(top=.835,bottom=.125,left=.04,right=.96,wspace=.035,hspace=.15)
    fig.text(.04,.929,'Can this gap be bridged?',weight='bold',fontsize=23,color='#132e33')
    fig.text(.04,.885,'PHerc0814   /   39 proposed vertices   /   One enclosed gap, three cross sections   /   For review only',fontsize=12)
    for j,target in enumerate([1998,2030,2062]):
        index=int(round((target-org[2])/2))
        z=org[2]+2*index
        img=ct[index]
        lo,hi=np.percentile(img,[1,99])
        lines=list(cuts(p,h,z))
        center=np.vstack([line for line,miss in lines if miss]).mean(0)
        for i in range(2):
            ax=axes[i,j]
            ax.imshow(img,extent=[org[0]-1,org[0]+img.shape[1]*2-1,org[1]+img.shape[0]*2-1,org[1]-1],
                      cmap='gray',vmin=lo,vmax=hi,interpolation='bilinear')
            for line,miss in lines:
                if miss and not i:continue
                ax.plot(*line.T,lw=1.65,color='#ffba50' if miss else '#40fff2')
            ax.set(xlim=(center[0]-77,center[0]+77),ylim=(center[1]+77,center[1]-77))
            ax.set_axis_off()
            ax.set_title(('Original' if not i else 'Proposal')+'   /   z = '+str(z),fontsize=11,loc='left')
    fig.legend(handles=[Line2D([],[],lw=4,color='#088884',label='Published surface'),Line2D([],[],lw=4,color='#c27c11',label='Proposed region')],loc='lower left',bbox_to_anchor=(.033,.055),ncol=2,frameon=False)
    fig.text(.04,.035,'Source: Angelotti et al., Vesuvius Challenge CT scans (CC BY-NC 4.0). Level 1. Continuity across the gap remains unverified.',fontsize=10)
    fig.savefig('natural-gap.png',dpi=135)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);inspect(p.parse_args().folder)
