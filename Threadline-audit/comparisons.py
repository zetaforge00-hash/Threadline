"""Produce a labeled visual comparison with no score-based exclusions."""
from packet import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
def draw(by_scroll=False):
 rows=list(csv.DictReader(open('real.csv')))
 ids=sorted(range(len(rows)),key=lambda k:float(rows[k]['plate'])-float(rows[k]['threadline']))
 chosen=[ids[-1],ids[len(rows)//2],ids[0]]
 if by_scroll:
  chosen=[]
  for scan in sorted(set(r['scroll'] for r in rows)):
   sub=[k for k in ids if rows[k]['scroll']==scan]
   chosen.append(sub[len(sub)//2])
 fig,axes=plt.subplots(3,4,figsize=(14,10),facecolor='#f9f8f3')
 fig.subplots_adjust(top=.823,bottom=.105,left=.035,right=.965,hspace=.32,wspace=.06)
 fig.text(.035,.942,'When does a CT-guided repair help?',fontsize=23,weight='bold',color='#162c31')
 fig.text(.035,.902,('One central-ranked case per scroll   /   Ranked by change against thin plate   /   Lower is better' if by_scroll else '81 existing mesh gaps   /   Largest gain, median change and largest loss against thin plate   /   Lower is better'),fontsize=13)
 for a,label in zip(axes[0],['Original CT + rim','VC3D Inpaint','Thin plate','Threadline']):
  a.set_title(label,fontsize=13,weight='bold',loc='left',pad=10,color='#14373a')
 with open('filled.bin','rb') as f:
  for k,r in enumerate(records()):
   if k not in chosen:
    g,h,p=get(r);read_native(f,g,h);continue
   g,h,p,v,t,ct,org=predict(r,f)
   j=chosen.index(k)
   pos=np.median(p[h,2])
   zidx=int(round((pos-org[2])/2));z=org[2]+2*zidx
   img=ct[zidx];lo,hi=np.percentile(ct,[1,99.6])
   center=np.vstack([line for line,m in cuts(p,h,z) if m]).mean(0)
   ref=reference(r[0],r[5]);n=normals(p)
   # Draw actual triangle-plane intersections of the reference near the gap.
   ind=ref.idx[ref.tree.query(p[h])[1]];lower=np.maximum(0,ind.min(0)-3);upper=ind.max(0)+4
   sl=ref.g[lower[0]:upper[0],lower[1]:upper[1]]
   lines=[]
   if sl.size<300000:
    for line,miss in cuts(sl,~(sl>0).all(2),z):
     if not miss and np.linalg.norm(line.mean(0)-center)<115:lines.append(line)
   for a,m,key in zip(axes[j],[p,v,p,t],[None,'native','plate','threadline']):
    a.imshow(img,cmap='gray',extent=[org[0]-1,org[0]+2*img.shape[1]-1,org[1]+2*img.shape[0]-1,org[1]-1],vmin=lo,vmax=hi,interpolation='bilinear')
    for line,miss in cuts(m,h,z):
     if miss and key is None:continue
     a.plot(*line.T,lw=1.9,color='#ffb629' if miss else '#5befef')
    if key:
     for line in lines:a.plot(*line.T,color='#fc76da',linestyle=(0,(2,2)),lw=1.1)
    a.set(xlim=(center[0]-75,center[0]+75),ylim=(center[1]+55,center[1]-55))
    a.set_axis_off()
    title=(rows[k]['scroll']+'   /   z '+str(z)) if not key else ('%.3f voxels'%float(rows[k][key]))
    a.text(0,-.105,title,transform=a.transAxes,fontsize=11,color='#173b40')
 fig.legend(handles=[Line2D([],[],lw=3,color=c,label=t) for c,t in zip(['#109d9d','#e49612','#cd399f'],['Intact triangles','Proposed triangles','Other trace, dashed'])],frameon=False,ncol=3,loc='lower left',bbox_to_anchor=(.027,.025))
 fig.text(.035,.012,'Gap-level mean discrepancy, not a single-slice score. Other traces may share errors. CT from Angelotti et al., Vesuvius Challenge, CC BY-NC 4.0.',fontsize=10)
 fig.savefig('three-scrolls.png' if by_scroll else 'comparison.png',dpi=145)
if __name__=='__main__':draw(); draw(True)
