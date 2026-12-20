import os,pandas as pd,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(D+'/acs_tx.csv',dtype={'GEOID':str}); t=gpd.read_file(D+'/tracts_tx.gpkg'); h=t[(t.STATEFP=='48')&(t.COUNTYFP=='201')].merge(a,on='GEOID',how='left')
usable=h.median_household_income_usd_est.notna()&(h.poverty_universe_est>0)&(h.below_poverty_est>=0)&(h.below_poverty_est<=h.poverty_universe_est)&(h.total_population_est>=0)
for lab,mask in [('all',pd.Series(True,index=h.index)),('usable',usable),('excluded',~usable)]:
 x=h[mask]; print(lab,len(x),x.total_population_est.sum(),x.ALAND.sum(),x.ALAND.sum()/h.ALAND.sum()*100, x.total_population_est.sum()/h.total_population_est.sum()*100)
print('total pop',h.total_population_est.sum(),'usable pop',h.loc[usable,'total_population_est'].sum())
print('land mi2 usable',h.loc[usable,'ALAND'].sum()/2589988.110336)
print('income null pop', h.loc[h.median_household_income_usd_est.isna(),'total_population_est'].sum())
print('all valid geom',h.geometry.is_valid.all())