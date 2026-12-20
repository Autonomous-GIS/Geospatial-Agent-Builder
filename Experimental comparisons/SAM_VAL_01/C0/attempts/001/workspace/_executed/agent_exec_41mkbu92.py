import pandas as pd, geopandas as gpd, os
from scipy.stats import spearmanr
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); a=pd.read_csv(p/'acs_wa.csv',dtype={'GEOID':str}); g=gpd.read_file(p/'tracts_wa.gpkg',columns=['GEOID','INTPTLAT'])
k=a[a.GEOID.str.startswith('53033')].merge(g,on='GEOID')
k['lat']=pd.to_numeric(k.INTPTLAT.str.replace('+','',regex=False))
k['poverty_rate']=k.below_poverty_est/k.poverty_universe_est
med=k.lat.median(); k['region']=k.lat.gt(med).map({True:'North',False:'South_or_equal'})
print('median',med,'ties',sum(k.lat==med),'north',sum(k.region=='North'),'south',sum(k.region=='South_or_equal'))
for label,d in [('Countywide',k),('North',k[k.lat>med]),('South',k[k.lat<=med])]:
 d=d.dropna(subset=['median_household_income_usd_est','poverty_rate'])
 r=spearmanr(d.median_household_income_usd_est,d.poverty_rate)
 print(label,len(d),r)
print('bad denominator', (k.poverty_universe_est<=0).sum(), 'income null by group',k.groupby('region').median_household_income_usd_est.apply(lambda x:x.isna().sum()).to_dict())