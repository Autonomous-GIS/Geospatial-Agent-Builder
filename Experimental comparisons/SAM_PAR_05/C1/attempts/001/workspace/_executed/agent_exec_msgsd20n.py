import os,geopandas as gpd,pandas as pd,numpy as np
from scipy.stats import pearsonr,spearmanr
D=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'));t=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')].to_crs('EPSG:32610');t['GEOID']=t.GEOID.astype(str)
m=pd.read_csv(os.path.join(ws,'tract_measures.csv'),dtype={'GEOID':'string'}); q=t.merge(m,on='GEOID');q['area_km2']=q.area/1e6
print('area km2 quantiles',q.area_km2.quantile([0,.01,.05,.1,.5,.9,1]).to_dict())
print('smallest',q[['GEOID','area_km2','poverty_rate','poverty_universe_est']].nsmallest(8,'area_km2').to_string(index=False))
for p in [.01,.05,.1]:
 cutoff=q.area_km2.quantile(p);s=q[q.area_km2>cutoff]
 print('remove smallest',p,'cut',cutoff,'n',len(s),'within r',pearsonr(s.poverty_rate,s.within_roads_km_per_km2).statistic,'rho',spearmanr(s.poverty_rate,s.within_roads_km_per_km2).statistic)
