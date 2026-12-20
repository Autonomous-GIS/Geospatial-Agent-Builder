import os,pandas as pd,geopandas as gpd,numpy as np
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(D+'/acs_tx.csv',dtype={'GEOID':str}); t=gpd.read_file(D+'/tracts_tx.gpkg'); h=t[(t.STATEFP=='48')&(t.COUNTYFP=='201')].copy(); z=h.merge(a,on='GEOID',how='left',indicator=True)
cols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
print('pop0', (z.total_population_est==0).sum(), 'poverty denominator0',(z.poverty_universe_est==0).sum(), 'poverty denom less pop',(z.poverty_universe_est<z.total_population_est).sum())
print(z[(z.total_population_est==0)|(z.poverty_universe_est==0)][['GEOID','NAME_x','ALAND']+cols].to_string(index=False))
print('area total sqm',z.ALAND.sum(),'sqm; km2',z.ALAND.sum()/1e6,'mi2',z.ALAND.sum()/2589988.110336)
print('county area census sq mi approx 1703.478')
print('land income missing',z[z.median_household_income_usd_est.isna()].ALAND.sum(), 'population missing-income',z[z.median_household_income_usd_est.isna()].total_population_est.sum())