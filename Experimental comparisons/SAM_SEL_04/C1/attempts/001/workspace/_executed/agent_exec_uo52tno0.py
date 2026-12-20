import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(p+'/tracts_pa.gpkg'); c=pd.read_csv(p+'/acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
print(c[c.county.str.zfill(3)=='027'].shape)
print(c[c.county.str.zfill(3)=='027'][['NAME','GEOID','poverty_universe_est','below_poverty_est']].to_string(index=False))
print('tract county geom',g[g.COUNTYFP=='027'].shape)
print('nulls relevant',c[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict())