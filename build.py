from pathlib import Path
import csv,json
data=json.loads(Path('evidence.json').read_text())
with open("geometry.csv") as f, open('disk.csv') as g:
    rows=list(csv.DictReader(f));main=list(csv.DictReader(g))
assert len(rows)==len(main)==len(data)==83
for r,d,m in zip(data,rows,main):
    assert (r['id'],r['y'],r['x'])==(d['id'],int(d['row']),int(d['col']))
    assert r['name']==m['scan']
    r['over']={k:int(m[k+'_over4']) for k in ('harmonic','plate','threadline')}
    r['over']['geometry']=int(d['geometry_over4'])
with open('native.csv') as f:
    native=[r for r in csv.DictReader(f) if r['mask']=='disk']
assert len(native)==len(data)
for r,b in zip(data,native):
    assert (r['id'],r['y'],r['x'])==(b['id'],int(b['row']),int(b['col']))
    r['native']=float(b['native'])
    r['over']['native']=int(b['native_over4'])
val=[r for r in data if r['split']=='validation']
assert len(val)==59
assert sum(r['methods']['plate']['norm']>r['methods']['threadline']['norm'] for r in val)==50
for k,avg,total in [('threadline',.969,56),('plate',1.219,83)]:
    assert round(sum(r['methods'][k]['norm'] for r in val)/len(val),3)==avg
    assert sum(r['over'][k] for r in val)==total
page=Path('review-template.html').read_text(encoding='utf-8-sig')
Path('Review.html').write_text(page.replace('__RECORDS__',json.dumps(data,separators=(',',':'))),encoding='utf-8')
print('Built offline evidence review')
