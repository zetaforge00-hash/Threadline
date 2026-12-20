"""Exploratory test. Rotate the CT array in XY while holding coordinates fixed."""
from evaluate import *
if __name__=='__main__':
    rows=[]
    for row in json.loads(Path('sites.json').read_text()):
        if row[0] in 'AB':continue
        t,g,h,ct,org=region(row)
        wrong=bridge(g,h,Tensor(np.rot90(ct,axes=(1,2)),org))
        err=np.abs(((wrong[h]-t[h])*normals(t)[h]).sum(1))
        rows.append([*row[:3],float(err.mean()),int((err>4).sum())])
    with open('control.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','row','col','rotated','rotated_over4']);w.writerows(rows)
    print('Rotated',len(rows),np.mean([r[3] for r in rows]),sum(r[4] for r in rows))
