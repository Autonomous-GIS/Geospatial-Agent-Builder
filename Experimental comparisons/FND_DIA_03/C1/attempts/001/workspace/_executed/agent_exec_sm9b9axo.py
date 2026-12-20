import os,pandas as pd, geopandas as gpd, numpy as np
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'state':str,'county':str,'tract':str,'GEOID':str})
mi=df[(df.state=='12')&(df.county=='086')].copy(); v=mi.dropna(subset=['median_household_income_usd_est'])
x=v['median_household_income_usd_est']; pop=v['total_population_est']; povuni=v['poverty_universe_est']
print('n',len(mi),'valid',len(v),'missing',len(mi)-len(v))
print('income summary',x.describe(percentiles=[.25,.5,.75]).to_dict())
print('mean',x.mean(),'median',x.median(),'popwt',np.average(x,weights=pop),'povwt',np.average(x,weights=povuni))
print('income data coverage pop',pop.sum(),mi.total_population_est.sum(),pop.sum()/mi.total_population_est.sum())
print('income data coverage poverty universe',povuni.sum(),mi.poverty_universe_est.sum(),povuni.sum()/mi.poverty_universe_est.sum())
print('total pop',mi.total_population_est.sum(),'poverty universe',mi.poverty_universe_est.sum(),'below',mi.below_poverty_est.sum(),'rate',mi.below_poverty_est.sum()/mi.poverty_universe_est.sum())
print('missing income rows pop',mi.loc[mi.median_household_income_usd_est.isna(),'total_population_est'].sum(),'poverty universe',mi.loc[mi.median_household_income_usd_est.isna(),'poverty_universe_est'].sum())
# geometric match
geo=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'),layer='tracts')
gmi=geo[(geo.STATEFP=='12')&(geo.COUNTYFP=='086')]
print('geom Miami',len(gmi),'geoid match',set(mi.GEOID)==set(gmi.GEOID),'dupes geom',gmi.GEOID.duplicated().sum())
