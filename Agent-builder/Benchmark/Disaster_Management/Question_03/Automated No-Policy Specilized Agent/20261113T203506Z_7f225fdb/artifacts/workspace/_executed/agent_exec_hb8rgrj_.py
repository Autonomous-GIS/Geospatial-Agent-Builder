import os,json,geopandas as gpd,pandas as pd
W=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR']
for f in ['ida_2021_lancaster_incident_map.png','ida_2021_lancaster_situation_report.md','ida_2021_lancaster_summary.json','skill_task_state.json']:
 p=os.path.join(W,f); print(f,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else None)
print('\nReport first/last:')
t=open(os.path.join(W,'ida_2021_lancaster_situation_report.md')).read();print(t[:450]); print(t[-350:])
# geometry validation in source and projected layers
for f in ['ida_2021_lancaster_footprint.gpkg','lancaster_2020_population_tracts.gpkg','schools_lancaster_2021.gpkg']:
 g=gpd.read_file(os.path.join(D,f));print(f,'invalid',int((~g.geometry.is_valid).sum()),'empty',int(g.geometry.is_empty.sum()),'rows',len(g))
# independently reproduce area and overlays
fp=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918); tr=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918); sc=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg')).to_crs(26918);u=fp.geometry.union_all();print('area_km2',u.area/1e6,'sum_feature_area_km2',fp.geometry.area.sum()/1e6,'tracts',sum(tr.intersects(u)),'schools',sum(sc.intersects(u)))