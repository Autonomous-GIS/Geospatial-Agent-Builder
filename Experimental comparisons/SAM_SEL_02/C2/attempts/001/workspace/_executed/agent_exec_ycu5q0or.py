import geopandas as gpd,pandas as pd,os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(base/'tracts_pa.gpkg',where="COUNTYFP = '027'")
print('tracts',len(t),'county',t[['STATEFP','COUNTYFP']].drop_duplicates().values.tolist(),'bounds',t.total_bounds)
a=pd.read_csv(base/'acs_pa.csv',dtype={'GEOID':str})
a=a[a.GEOID.str.startswith('42027')]
print('acs rows',len(a),'unique',a.GEOID.nunique(), 'null pops',a.total_population_est.isna().sum())
print(a[['GEOID','NAME','total_population_est']].head(20).to_string(index=False))
# spatially targeted road source county records
r=gpd.read_file(base/'roads_pa.gpkg',where="county_geoid = '42027'")
print('roads county tag',len(r),'null',r.geometry.isna().sum(),'empty',r.geometry.is_empty.sum(),'types',r.geom_type.value_counts().to_dict())
print('r bounds',r.total_bounds,'unique IDs',r.LINEARID.nunique())
import importlib.util
for m in ['libpysal','esda','scipy','shapely','statsmodels']:
 print(m, bool(importlib.util.find_spec(m)))