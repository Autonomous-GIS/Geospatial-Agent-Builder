import geopandas as gpd, os, pandas as pd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(p/'tracts_fl.gpkg',layer='tracts')
mdg=g[(g.STATEFP.astype(str)=='12')&(g.COUNTYFP.astype(str)=='086')]
csv=pd.read_csv(p/'acs_fl.csv',dtype=str)
md=csv[(csv.state=='12')&(csv.county=='086')]
a=set(md.GEOID); b=set(mdg.GEOID.astype(str))
print('geo rows',len(g),'dupe',g.GEOID.duplicated().sum(),'MD geometry rows',len(mdg),'valid',mdg.geometry.is_valid.sum(),'empty',mdg.geometry.is_empty.sum())
print('CSV versus gpkg exact IDs',len(a&b),'CSV only',len(a-b),'geometry only',len(b-a))
print('CRS',g.crs)
