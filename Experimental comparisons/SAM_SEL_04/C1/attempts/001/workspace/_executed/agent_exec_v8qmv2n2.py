import geopandas as gpd, pandas as pd, numpy as np, os
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(p+'/tracts_pa.gpkg'); c=pd.read_csv(p+'/acs_pa.csv',dtype={'GEOID':str})
g=g[g.COUNTYFP=='027'].copy(); c=c[c.GEOID.str.startswith('42027')].copy(); m=g.merge(c,on='GEOID',suffixes=('_geom','_acs'),validate='one_to_one')
m['rate']=m.below_poverty_est/m.poverty_universe_est.replace(0,np.nan)
med=m.rate.median(); print('median',med,'valid',m.rate.notna().sum(),'high',int((m.rate>=med).sum()))
print(m.loc[m.rate>=med,['GEOID','NAME_acs','rate']].sort_values('rate').to_string(index=False))
print('valid geom',m.geometry.is_valid.all(),m.geometry.is_empty.sum(),m.crs)
