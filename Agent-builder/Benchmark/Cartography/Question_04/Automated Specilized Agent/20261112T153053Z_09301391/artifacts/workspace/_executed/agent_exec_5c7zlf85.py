import geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'nta_population_brooklyn.gpkg')
print(g.loc[g.age65_share_pct.isna(),['nta2020','ntaname','total_population_estimate','age65_count_estimate','age65_share_pct','geography_support']].to_string(index=False))
print('lowest / distribution')
print(g.dropna(subset=['age65_share_pct']).age65_share_pct.describe(percentiles=[.1,.25,.5,.75,.9]).to_string())
print('count rows valid',len(g.dropna(subset=['age65_share_pct'])))
try:
 import pyproj
 print('pyproj',pyproj.__version__,pyproj.datadir.get_data_dir())
 print(pyproj.Transformer.from_crs(4326,2263,always_xy=True).transform(-73.9,40.65))
except Exception as e: print('projection error',repr(e))
