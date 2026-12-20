import os, pandas as pd, geopandas as gpd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(base/'acs_pa.csv', dtype={'GEOID':'string'})
cc=d[(d.state==42)&(d.county==27)]
print('Centre records',len(cc),'unique GEOID',cc.GEOID.nunique())
print(cc[['NAME','GEOID','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('missing relevant',cc[['GEOID','poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print('zeros denom',int((cc.poverty_universe_est==0).sum()),'negative',int((cc[['poverty_universe_est','below_poverty_est']]<0).any(axis=1).sum()))
print('below > universe', cc[cc.below_poverty_est>cc.poverty_universe_est][['GEOID','below_poverty_est','poverty_universe_est']].to_dict('records'))
g=gpd.read_file(base/'tracts_pa.gpkg', layer='tracts')
print('geo shape',g.shape,'cols',g.columns.tolist(),'crs',g.crs)
print(g.head(2).to_string(index=False))
print('geo Centre count',len(g[g['COUNTYFP'].astype(str).str.zfill(3)=='027']) if 'COUNTYFP' in g else 'no countyfp')