import geopandas as gpd, pandas as pd, pathlib, json, os, fiona, math, hashlib, numpy as np
from shapely.geometry import mapping
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
files={'parks':('park_property_footprints_nyc.gpkg','park_property_footprints_nyc'),'schools':('schools_brooklyn.gpkg','schools_brooklyn'),'neighborhoods':('nta_brooklyn.gpkg','nta_brooklyn')}
gs={k:gpd.read_file(D/f,layer=l) for k,(f,l) in files.items()}
for k,g in gs.items():
 out=W/f'{k}.geojson'
 # GeoPandas writes RFC 7946-style coordinates as-is, source is EPSG:4326.
 out.write_text(g.to_json(drop_id=True,na='null'),encoding='utf-8')
 print(k,'bytes',out.stat().st_size,'features',len(g),'fields',len(g.columns)-1)
# memberships
p,s,n=gs['parks'],gs['schools'],gs['neighborhoods']
pairs=gpd.sjoin(p[[':id','geometry']],n[['nta2020','geometry']],how='inner',predicate='intersects')
sj=gpd.sjoin(s[['ATS','geometry']],n[['nta2020','geometry']],how='left',predicate='within')
park_members={str(code): sorted(set(ids)) for code,ids in pairs.groupby('nta2020')[':id']}
school_members={str(code): sorted(set(ids)) for code,ids in sj.dropna(subset=['nta2020']).groupby('nta2020').ATS}
(W/'park_nta_membership.json').write_text(json.dumps(park_members,separators=(',',':')))
(W/'school_nta_membership.json').write_text(json.dumps(school_members,separators=(',',':')))
labels={str(r.nta2020):[r.geometry.representative_point().x,r.geometry.representative_point().y] for _,r in n.iterrows()}
(W/'nta_label_points.json').write_text(json.dumps(labels,separators=(',',':')))
print('memberships',sum(len(v) for v in park_members.values()),len(set(sum(park_members.values(),[]))),sum(len(v) for v in school_members.values()),len(set(sum(school_members.values(),[]))))
for k,g in gs.items():
 fc=json.loads((W/f'{k}.geojson').read_text())
 print('json',k,'features',len(fc['features']),'first attrs',list(fc['features'][0]['properties'])[:5])
