import os, pandas as pd, geopandas as gpd
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(ws/'results.csv',dtype={'GEOID':str}); t=gpd.read_file(data/'tracts_wa.gpkg',layer='tracts'); k=t[t.GEOID.str.startswith('53033')]
print('csv sample',r.GEOID.iloc[0],type(r.GEOID.iloc[0]),'tract sample',k.GEOID.iloc[0])
print('same set',set(r.GEOID)==set(k.GEOID),'missing',len(set(k.GEOID)-set(r.GEOID)),'extra',len(set(r.GEOID)-set(k.GEOID)))