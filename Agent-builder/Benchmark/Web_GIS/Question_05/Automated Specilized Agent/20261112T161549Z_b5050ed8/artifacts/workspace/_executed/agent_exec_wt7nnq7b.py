import geopandas as gpd, pandas as pd, pathlib, json, os, fiona, math, hashlib, numpy as np
from shapely.geometry import mapping
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
files={'parks':('park_property_footprints_nyc.gpkg','park_property_footprints_nyc'),'schools':('schools_brooklyn.gpkg','schools_brooklyn'),'neighborhoods':('nta_brooklyn.gpkg','nta_brooklyn')}
gs={k:gpd.read_file(D/f,layer=l) for k,(f,l) in files.items()}
def cv(v):
 if v is None or v is pd.NaT: return None
 if isinstance(v,(pd.Timestamp,)): return v.isoformat()
 if isinstance(v,np.generic): v=v.item()
 if isinstance(v,float) and math.isnan(v): return None
 if isinstance(v,(str,int,float,bool)): return v
 return str(v)
for k,g in gs.items():
 feats=[]
 for _,r in g.iterrows():
  props={c:cv(r[c]) for c in g.columns if c!='geometry'}
  feats.append({'type':'Feature','geometry':mapping(r.geometry),'properties':props})
 out=W/f'{k}.geojson'; out.write_text(json.dumps({'type':'FeatureCollection','features':feats},separators=(',',':'),ensure_ascii=False),encoding='utf-8')
 print(k,'bytes',out.stat().st_size,'features',len(g),'fields',len(g.columns)-1)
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
for k in gs:
 fc=json.loads((W/f'{k}.geojson').read_text()); print('json',k,len(fc['features']),len(fc['features'][0]['properties']))
