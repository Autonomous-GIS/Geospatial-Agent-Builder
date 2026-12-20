import os, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(root/'tracts_az.gpkg')
d=pd.read_csv(root/'acs_az.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print('g',len(g),'csv',len(d),'unique',g.GEOID.nunique(),d.GEOID.nunique())
print('GEOID minlen',g.GEOID.str.len().value_counts().to_dict(),d.GEOID.str.len().value_counts().to_dict())
print('csv rows counties',d.county.value_counts().head(8).to_dict(),'state',d.state.unique())
print('county Pinal rows',d[d.county.str.zfill(3)=='021'].shape)
print('Pinal sample',d[d.county.str.zfill(3)=='021'][['NAME','GEOID','poverty_universe_est','below_poverty_est']].head(10).to_string(index=False))
print('missing CSV',d.isna().sum().to_dict())
print('geometry invalid/empty',g.geometry.is_empty.sum(), (~g.geometry.is_valid).sum(),'crs',g.crs)
print('csv GEOID duplicate examples',d[d.GEOID.duplicated(keep=False)].head().to_string(index=False))
print('Join coverage',g.GEOID.isin(d.GEOID).sum(),len(g));
