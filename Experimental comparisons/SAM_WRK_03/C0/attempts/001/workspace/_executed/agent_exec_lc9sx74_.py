import os,pandas as pd,geopandas as gpd,numpy as np
r=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(r+'/acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str}); g=gpd.read_file(r+'/tracts_pa.gpkg');
print(a[a.county.astype(str).str.zfill(3)=='027'].shape, a[a.county.astype(str).str.zfill(3)=='027'][['state','county','GEOID']].head());
print(a.GEOID.dtype, g.GEOID.dtype)
x=a[(a.state==42)&(a.county==27)].copy(); x['poverty_rate']=x.below_poverty_est/x.poverty_universe_est
print(len(x),x[['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est','poverty_rate']].sort_values('poverty_rate').to_string(index=False)); print('nulls',x.isna().sum().to_dict())