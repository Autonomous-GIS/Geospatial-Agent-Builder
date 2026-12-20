import os,pandas as pd,geopandas as gpd,numpy as np
from scipy.stats import spearmanr
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'),dtype={'GEOID':str})
G=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg'))
a=D[(D.state==53)&(D.county==33)].merge(G[G.STATEFP.eq('53')&G.COUNTYFP.eq('033')][['GEOID','INTPTLAT']],on='GEOID',validate='one_to_one')
a['INTPTLAT']=pd.to_numeric(a.INTPTLAT)
a['poverty_rate']=a.below_poverty_est/a.poverty_universe_est.replace({0:np.nan})
valid=np.isfinite(a.median_household_income_usd_est)&np.isfinite(a.poverty_rate)&np.isfinite(a.INTPTLAT)&(a.poverty_universe_est>0)&(a.below_poverty_est>=0)&(a.below_poverty_est<=a.poverty_universe_est)
print('total',len(a),'valid',sum(valid),'bad income',sum(a.median_household_income_usd_est.isna()),'zero denom',sum(a.poverty_universe_est==0),'overlap missing',sum(~valid))
a=a[valid].copy(); cut=a.INTPTLAT.median()
for lab,sub in [('countywide',a),('north_at_above',a[a.INTPTLAT>=cut]),('south_below',a[a.INTPTLAT<cut])]:
 res=spearmanr(sub.median_household_income_usd_est,sub.poverty_rate)
 print(lab,len(sub),repr(res.statistic),repr(res.pvalue))
print('latitude median all county raw geo',G[G.STATEFP.eq('53')&G.COUNTYFP.eq('033')].INTPTLAT.astype(float).median(), 'valid rows median',cut)
print('subset count excluded lat cut issue',a.INTPTLAT.eq(cut).sum())