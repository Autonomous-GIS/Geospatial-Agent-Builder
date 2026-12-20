import geopandas, pandas as pd, json, os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); base=Path(os.environ['AGENT_DATA_DIR'])
print('versions', {'geopandas':geopandas.__version__})
for fname in ['analysis.md','tract_roads_population.csv','skill_task_state.json']:
 p=ws/fname; print(fname,'exists',p.exists(),'bytes',p.stat().st_size if p.exists() else None)
state=json.loads((ws/'skill_task_state.json').read_text())
print('task-state claims',state['verified_evidence'])
print('CSV header',pd.read_csv(ws/'tract_roads_population.csv',nrows=0).columns.tolist())
# schema / source counts and matching IDs independently
import geopandas as gpd
tr=gpd.read_file(base/'tracts_pa.gpkg',where="STATEFP = '42' AND COUNTYFP = '027'")
r=gpd.read_file(base/'roads_pa.gpkg',where="county_geoid = '42027'")
a=pd.read_csv(base/'acs_pa.csv',dtype={'GEOID':str}); a=a[a.GEOID.str.startswith('42027')]
d=pd.read_csv(ws/'tract_roads_population.csv',dtype={'GEOID':str})
print('independent input verification',{'tract_n':len(tr),'unique_tract_ids':tr.GEOID.nunique(),'acs_n':len(a),'acs_id_unique':a.GEOID.nunique(),'road_features':len(r),'line_ids_unique':r.LINEARID.nunique(),'rows':len(d),'ids_same':set(tr.GEOID.astype(str))==set(d.GEOID)==set(a.GEOID)})
print('areas and variables',{'pop_nulls':int(a.total_population_est.isna().sum()),'land_zero':int((d.ALAND<=0).sum()),'road_nulls':int(d.road_length_km.isna().sum()),'minroads':float(d.road_length_km.min()),'road_density_bounds':[float(d.road_concentration_km_per_km2.min()),float(d.road_concentration_km_per_km2.max())],'pop_density_bounds':[float(d.population_density_per_km2.min()),float(d.population_density_per_km2.max())]})