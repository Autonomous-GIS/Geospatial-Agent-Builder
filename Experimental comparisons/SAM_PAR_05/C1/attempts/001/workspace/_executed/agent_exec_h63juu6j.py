import os,geopandas as gpd,pandas as pd
from scipy.stats import pearsonr,spearmanr
ws=os.environ['AGENT_WORKSPACE'];D=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'));t=t[(t.STATEFP=='53')&(t.COUNTYFP=='033')].to_crs('EPSG:32610');t['GEOID']=t.GEOID.astype(str)
m=pd.read_csv(os.path.join(ws,'tract_measures.csv'),dtype={'GEOID':'string'});q=t.merge(m,on='GEOID'); q['area_km2']=q.area/1e6
cut=q.area_km2.quantile(.05); s=q[q.area_km2>cut]
for col in ['within_roads_km_per_km2','ring_500m_roads_km_per_km2','ring_1000m_roads_km_per_km2','ring_2000m_roads_km_per_km2']:
 print(col, round(pearsonr(s.poverty_rate,s[col]).statistic,4),round(spearmanr(s.poverty_rate,s[col]).statistic,4))
print('largest tract',q.loc[q.area_km2.idxmax(),['GEOID','area_km2']].to_dict())