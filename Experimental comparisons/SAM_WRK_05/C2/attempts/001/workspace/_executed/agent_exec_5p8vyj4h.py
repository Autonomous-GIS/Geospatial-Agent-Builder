import geopandas as gpd,pandas as pd, json, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
g=gpd.read_file(base/'tracts_az.gpkg')
print('tract shape',g.shape,'crs',g.crs,'cols',list(g.columns))
print(g.head(3).drop(columns='geometry').to_string(index=False))
for f in ['acs_az.csv','hospitals.csv']:
 d=pd.read_csv(base/f)
 print('\n',f,d.shape,list(d.columns));print(d.head(4).to_string(index=False))
print('tract county vals',[(c, g[c].nunique(),g[c].head(3).tolist()) for c in g.columns if c!='geometry'])