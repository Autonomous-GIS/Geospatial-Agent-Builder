import os, pandas as pd, geopandas as gpd, json
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
for f in ['acs_fl.csv','hospitals.csv']:
 d=pd.read_csv(r/f,nrows=5)
 print('\n',f, 'cols=',list(d.columns)); print(d.head(3).to_string(index=False))
print('\npackages')
import geopandas, shapely, pyproj
print(geopandas.__version__, shapely.__version__, pyproj.__version__)
g=gpd.read_file(r/'tracts_fl.gpkg')
print('\ntracts',len(g),g.crs,g.geom_type.value_counts().to_dict(),g.columns.tolist())
print(g.head(3).drop(columns='geometry').to_string(index=False)); print('bounds',g.total_bounds)
