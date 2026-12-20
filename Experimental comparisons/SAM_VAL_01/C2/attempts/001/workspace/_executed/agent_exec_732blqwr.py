import os,pandas as pd,geopandas as gpd,numpy as np
from scipy.stats import spearmanr
p=os.environ['AGENT_DATA_DIR']
d=pd.read_csv(p+'/acs_wa.csv',dtype={'GEOID':str})
g=gpd.read_file(p+'/tracts_wa.gpkg')
king=d[(d.state==53)&(d.county==33)].copy()
geo=g[(g.STATEFP=='53')&(g.COUNTYFP=='033')].copy()
print('join King',len(king),len(geo),'missing ids',len(set(king.GEOID)-set(geo.GEOID)),len(set(geo.GEOID)-set(king.GEOID)))
print('missing vals',king[['median_household_income_usd_est','poverty_universe_est','below_poverty_est']].isna().sum().to_dict())
print('denom stats',king.poverty_universe_est.min(), 'zero',sum(king.poverty_universe_est<=0),'bad counts',sum(king.below_poverty_est>king.poverty_universe_est))
print('income stats',king.median_household_income_usd_est.min(),king.median_household_income_usd_est.max(),'missing',king.median_household_income_usd_est.isna().sum())
print('lat dtype/ex',geo.INTPTLAT.dtype,geo.INTPTLAT.head().tolist())
geo.INTPTLAT=pd.to_numeric(geo.INTPTLAT,errors='coerce')
print('lat nan',geo.INTPTLAT.isna().sum(),'median',geo.INTPTLAT.median(),'ties',sum(geo.INTPTLAT==geo.INTPTLAT.median()),'range',geo.INTPTLAT.min(),geo.INTPTLAT.max())
joined=king.merge(geo[['GEOID','INTPTLAT']],on='GEOID',validate='one_to_one')
joined['poverty_rate']=joined.below_poverty_est/joined.poverty_universe_est
cut=joined.INTPTLAT.median()
for lab,sub in [('countywide',joined),('north',joined[joined.INTPTLAT>=cut]),('south',joined[joined.INTPTLAT<cut])]:
 print(lab,len(sub), spearmanr(sub.median_household_income_usd_est,sub.poverty_rate))
