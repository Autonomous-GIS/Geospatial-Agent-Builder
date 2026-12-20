import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(D+'/acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str}); geo=gpd.read_file(D+'/tracts_pa.gpkg'); c=geo[(geo.STATEFP.astype(str).str.zfill(2)=='42') & (geo.COUNTYFP.astype(str).str.zfill(3)=='027')]
a=acs[(acs.state==42)&(acs.county==27)]
print('Centre shapes',len(c),'acs',len(a)); print('ids missing geo', set(a.GEOID)-set(c.GEOID));print('missing acs',set(c.GEOID)-set(a.GEOID)); print(a[['NAME','poverty_universe_est','below_poverty_est']].to_string(index=False));