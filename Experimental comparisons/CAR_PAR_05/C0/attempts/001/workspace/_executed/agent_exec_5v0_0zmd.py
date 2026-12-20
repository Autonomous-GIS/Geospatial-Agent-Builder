import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; ac=pd.read_csv(D+'/acs_wa.csv',dtype={'GEOID':str}); g=gpd.read_file(D+'/tracts_wa.gpkg',dtype={'GEOID':str});
print(ac.dtypes); print('g county codes',g.COUNTYFP.value_counts().head(10)); print('King data',ac[ac.county==33].shape)
ac['GEOID']=ac.GEOID.astype(str).str.zfill(11);g['GEOID']=g.GEOID.astype(str).str.zfill(11)
k=g[g.COUNTYFP.astype(str).str.zfill(3)=='033'].merge(ac,on='GEOID',how='left',suffixes=('_geo','_acs'))
print('king geom',len(k),'joined',k.total_population_est.notna().sum()); print(k[['GEOID','NAME_geo','NAME_acs','poverty_universe_est','below_poverty_est']].head(10).to_string(index=False)); print('missing records',k.total_population_est.isna().sum());
k['rate']=k.below_poverty_est/k.poverty_universe_est*100
print(k.rate.describe(percentiles=[.1,.2,.25,.5,.75,.8,.9])); print('invalid',((k.poverty_universe_est<=0)|k.rate.isna()).sum()); print('data unmatched',ac[ac.county==33].GEOID.nunique(),ac[ac.county==33].head(2).GEOID.tolist())