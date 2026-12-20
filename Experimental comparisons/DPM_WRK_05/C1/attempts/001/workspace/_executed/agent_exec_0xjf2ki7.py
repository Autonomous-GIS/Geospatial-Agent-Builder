import os,pathlib,hashlib,runpy,time,geopandas as gpd,pandas as pd,fiona,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for n in ['analysis.py','county_roads.csv','county_roads.gpkg','decision_note.md','skill_task_state.json']:
 p=W/n; print(n,p.exists(),p.stat().st_size if p.exists() else None)
print('note words',len((W/'decision_note.md').read_text().split()))
# Read outputs prior to re-run and validate contract
csv=pd.read_csv(W/'county_roads.csv'); gpkg=gpd.read_file(W/'county_roads.gpkg',layer='county_roads')
print('csv rows/cols',len(csv),csv.columns.tolist(),'gpkg rows/crs/geomvalid',len(gpkg),gpkg.crs,gpkg.geometry.is_valid.all())
print('keys same',set(csv.GEOID.astype(str))==set(gpkg.GEOID.astype(str)),'csv pop missing',csv.population_2024.isna().sum(),'gpkg null',gpkg.isna().sum().to_dict())
print('sum pop/length',csv.population_2024.sum(),csv.road_length_km.sum())
# Re-run artifact generator as reproducibility check.
t=time.time(); runpy.run_path(str(W/'analysis.py'),run_name='__main__'); print('rerun_seconds',round(time.time()-t,1))