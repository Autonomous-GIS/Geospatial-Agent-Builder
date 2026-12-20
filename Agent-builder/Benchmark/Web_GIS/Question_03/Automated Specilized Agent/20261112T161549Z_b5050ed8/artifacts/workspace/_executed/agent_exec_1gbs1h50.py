import os, pathlib, fiona, json, math, collections
from shapely.geometry import shape, Point
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
polys=[]
with fiona.open(D/'nta_brooklyn.gpkg') as s:
 for f in s: polys.append((dict(f['properties']),shape(f['geometry'])))
sch=[]
with fiona.open(D/'schools_brooklyn.gpkg') as s:
 for f in s: sch.append((dict(f['properties']),shape(f['geometry'])))
print('poly borough counts',collections.Counter(p.get('boroname') for p,g in polys),'unique nta',len({p.get('nta2020') for p,g in polys}), 'missing names',sum(not p.get('ntaname') for p,g in polys))
print('school nulls', {k:sum(p.get(k) in (None,'') for p,g in sch) for k in ['ATS','Name','Geographic','Latitude','Longitude']})
print('unique ATS',len({p['ATS'] for p,g in sch}), 'unique coords',len({(g.x,g.y) for p,g in sch}))
print('coordinate mismatch',sum(abs(g.x-p['Longitude'])>1e-8 or abs(g.y-p['Latitude'])>1e-8 for p,g in sch))
print('school district values', collections.Counter(p['Geographic'] for p,g in sch))
contains=[]
for p,g in sch:
 candidates=[(prop.get('ntaname'),poly.covers(g)) for prop,poly in polys]
 match=[n for n,ok in candidates if ok]
 contains.append(len(match))
print('school points covered by supplied NTA polygons',collections.Counter(contains))
print('invalid polygons',sum(not g.is_valid for p,g in polys),'invalid points',sum(not g.is_valid for p,g in sch))
print('data source dates fields', collections.Counter((p.get(':created_at'),p.get(':updated_at')) for p,g in polys).most_common(1))
print('NTA sample attrs',polys[0][0])
