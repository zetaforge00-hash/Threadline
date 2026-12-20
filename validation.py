"""Confirm comparable sites and reproduce the two validation tables offline."""
from pathlib import Path
import csv
import json
from statistics import mean

def read(name):
    with open(name+'.csv',newline='') as f: return list(csv.DictReader(f))

def validate():
    for group,sites,n,totals in [('disk','sites',59,(242,83,56)),('stress','stress-sites',45,(332,171,123))]:
        source=json.loads(Path(sites+'.json').read_text())
        native=[r for r in read('native') if r['mask']==group]
        results=read(group)
        assert len(native)==len(results)==len(source)
        rows=[]
        for (i,y,x,_),r,b in zip(source,results,native):
            assert (i,str(y),str(x))==(b['id'],b['row'],b['col'])
            assert (r['row'],r['col'])==(b['row'],b['col'])
            assert r.get('id',i)==i
            if i in 'AB':continue
            assert int(b['vertices'])==(29 if group=='disk' else 39)
            rows.append({**r,**b})
        assert len(rows)==n
        methods=['native','plate','threadline']
        assert tuple(sum(int(r[k+'_over4']) for r in rows) for k in methods)==totals
        print(group,n,'regions')
        for k in methods:
            values=[float(r[k]) for r in rows]
            wins=sum(float(r['threadline'])<float(r[k]) for r in rows)
            print(f'{k:12} MAE {mean(values):.4f}   >4: {sum(int(r[k+"_over4"]) for r in rows)}   Threadline wins: {wins}')
if __name__=='__main__':validate()
