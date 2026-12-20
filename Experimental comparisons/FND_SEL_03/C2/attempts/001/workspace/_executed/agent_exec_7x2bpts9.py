import os,pathlib,pandas as pd,geopandas as gpd,json, numpy as np
from shapely.ops import unary_union
from pyproj import Transformer, Geod
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
# Audit saved artifacts / source metadata.
print('files:')
for n in ['population_reach.csv','coverage.gpkg','decision_note.md','skill_task_state.json']:
 p=w/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
print('csv shape/headers',pd.read_csv(w/'population_reach.csv').shape, list(pd.read_csv(w/'population_reach.csv').columns))
print('state status',json.loads((w/'skill_task_state.json').read_text())['objective'])
tr=gpd.read_file(b/'tracts_pa.gpkg'); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11); ctr=tr[tr.GEOID.str.startswith('42027')].to_crs(32618); union=unary_union(list(ctr.geometry))
print('tract bounds projected',union.bounds,'geog',gpd.GeoSeries([union],crs=32618).to_crs(4326).total_bounds)
h=pd.read_csv(b/'hospitals.csv',dtype={'hospital_id':'string'}); print('hospital coord ranges', h.longitude.min(),h.longitude.max(),h.latitude.min(),h.latitude.max(),'status',h.status.value_counts().to_dict())
h=h[h.status.eq('OPEN') & h.latitude.notna() & h.longitude.notna()].copy()
# conservative geographic bbox expansion 0.2 degrees, then project just local candidates.
bounds=gpd.GeoSeries([union],crs=32618).to_crs(4326).total_bounds
pad=.2
cand=h[h.longitude.between(bounds[0]-pad,bounds[2]+pad)&h.latitude.between(bounds[1]-pad,bounds[3]+pad)].copy()
cg=gpd.GeoDataFrame(cand,geometry=gpd.points_from_xy(cand.longitude,cand.latitude),crs=4326).to_crs(32618); cg['d_km']=cg.geometry.distance(union)/1000
print('bbox open candidate count',len(cand),'within 10km',cg[cg.d_km<=10][['hospital_id','state','county','county_fips','d_km']].to_dict('records'))
# Compare saved selected IDs against local bbox and calculate nearest excluded within bbox.
saved=gpd.read_file(w/'coverage.gpkg',layer='open_hospitals_10km')
print('saved ids',saved.hospital_id.tolist(),'equal',set(saved.hospital_id)==set(cg[cg.d_km<=10].hospital_id.astype(str)))
print('nearest excluded',cg[cg.d_km>10].nsmallest(5,'d_km')[['hospital_id','state','county','d_km']].to_dict('records'))
