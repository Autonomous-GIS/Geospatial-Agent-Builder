import os,pandas as pd,geopandas as gpd,numpy as np
from scipy.stats import spearmanr
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'),dtype={'GEOID':str}); G=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg'))
a=D[(D.state==53)&(D.county==33)].merge(G[G.STATEFP.eq('53')&G.COUNTYFP.eq('033')][['GEOID','INTPTLAT']],on='GEOID',validate='one_to_one')
a['INTPTLAT']=pd.to_numeric(a.INTPTLAT); cut=a.INTPTLAT.median()
a['poverty_rate']=a.below_poverty_est/a.poverty_universe_est.replace({0:np.nan})
valid=np.isfinite(a.median_household_income_usd_est)&np.isfinite(a.poverty_rate)&np.isfinite(a.INTPTLAT)&(a.poverty_universe_est>0)&(a.below_poverty_est>=0)&(a.below_poverty_est<=a.poverty_universe_est)
for lab,mask in [('countywide',np.ones(len(a),bool)),('north (>=)',a.INTPTLAT>=cut),('south (<)',a.INTPTLAT<cut)]:
 s=a.loc[mask&valid]
 print(lab,len(s),spearmanr(s.median_household_income_usd_est,s.poverty_rate))
print('excluded by region',a.loc[~valid].groupby(a.loc[~valid,'INTPTLAT']>=cut).size().to_dict(), 'median',cut)
print(a.loc[~valid,['GEOID','median_household_income_usd_est','poverty_universe_est','INTPTLAT']].to_string(index=False))