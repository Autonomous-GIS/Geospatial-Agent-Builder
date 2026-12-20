import os, pandas as pd, geopandas as gpd, numpy as np, json, sqlite3
D=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
g=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
print('ACS',a.shape, a.dtypes.astype(str).to_dict()); print('GEO',g.shape,g.columns.tolist()); print(g.dtypes.astype(str).to_dict()); print('tract sample',g[['STATEFP','COUNTYFP','TRACTCE','GEOID','NAME']].head().to_string(index=False))
print('ACS unique state/county',a.state.nunique(),a.state.value_counts().head().to_dict()); print('GEOIDs examples',a.GEOID.head().tolist(),g.GEOID.head().tolist())
