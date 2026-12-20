# concise inspect of relevant tract data from local files
import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR'];g=gpd.read_file(D+'/tracts_pa.gpkg');a=pd.read_csv(D+'/acs_pa.csv',dtype={'GEOID':str});x=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')][['GEOID','NAMELSAD']].merge(a[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID');x['rate']=100*x.below_poverty_est/x.poverty_universe_est
print(x.sort_values('rate',ascending=False).head(10).to_string(index=False));print(x[x.rate.isna()].to_string(index=False))