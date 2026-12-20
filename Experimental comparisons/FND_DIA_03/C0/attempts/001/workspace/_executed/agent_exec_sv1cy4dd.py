import pandas as pd, numpy as np, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':str})
m=df[(df.state==12)&(df.county==86)].copy(); x=m.dropna(subset=['median_household_income_usd_est']).copy();
print('Miami rows',len(m),'income missing',m.median_household_income_usd_est.isna().sum(),'valid',len(x),'zero pop',sum(m.total_population_est==0),'zero pop w med',sum((m.total_population_est==0)&m.median_household_income_usd_est.notna()))
print('sum pop',m.total_population_est.sum(),'sum poverty universe',m.poverty_universe_est.sum(),'sum below',m.below_poverty_est.sum());print('n valid positive pop',sum((x.total_population_est>0)),'pop valid',x.total_population_est.sum())
vals=x.median_household_income_usd_est
print('mean',vals.mean(),'median',vals.median(),'popwmean',np.average(vals,weights=x.total_population_est),'popwmedian',x.sort_values('median_household_income_usd_est').loc[lambda z:z.total_population_est.cumsum()>=x.total_population_est.sum()/2,'median_household_income_usd_est'].iloc[0])
print('min/max',vals.min(), vals.max()); print(m[m.median_household_income_usd_est.isna()][['NAME','total_population_est','poverty_universe_est']].to_string(index=False))
# gpkg matching all rows
geo=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'), columns=['GEOID','STATEFP','COUNTYFP'])
geo['GEOID']=geo.GEOID.astype(str)
g=geo[(geo.STATEFP=='12')&(geo.COUNTYFP=='086')]
print('gpkg county',len(g),'csv geoid match',len(set(g.GEOID)&set(m.GEOID)),'gpkg missing csv',len(set(g.GEOID)-set(m.GEOID)),'csv missing gpkg',len(set(m.GEOID)-set(g.GEOID)))