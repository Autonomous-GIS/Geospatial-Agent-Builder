import os, geopandas as gpd, pandas as pd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(r/'tracts_pa.gpkg')
print(g.GEOID.dtype, g.GEOID.head().tolist())
print(g[g.COUNTYFP.astype(str).str.zfill(3)=='027'][['GEOID','NAMELSAD']].shape)
h=pd.read_csv(r/'hospitals.csv')
print('status counts',h.status.value_counts(dropna=False).to_dict(),'PA',h.state.value_counts().get('PA'))
print('PA coords valid',h[(h.state=='PA') & h.latitude.between(39,43) & h.longitude.between(-81,-74)].shape)
