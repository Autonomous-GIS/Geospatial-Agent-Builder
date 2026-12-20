import pandas as pd, geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(os.path.join(base,'acs_fl.csv'),dtype={'GEOID':str,'state':str,'county':str,'tract':str})
d=df[(df.state=='12')&(df.county=='086')].copy()
print('Miami rows',len(d), 'unique ids',d.GEOID.nunique())
print(d[['NAME','GEOID','median_household_income_usd_est']].head(5).to_string(index=False))
print('missing income',d.median_household_income_usd_est.isna().sum(), 'distinct',d.median_household_income_usd_est.nunique(dropna=True))
print('income min max',d.median_household_income_usd_est.min(),d.median_household_income_usd_est.max())
print('non numeric:',pd.to_numeric(d.median_household_income_usd_est,errors='coerce').isna().sum())
g=gpd.read_file(os.path.join(base,'tracts_fl.gpkg'))
g=g[g.STATEFP.eq('12') & g.COUNTYFP.eq('086')]
print('geom rows',len(g),'unique',g.GEOID.nunique())
print('data not geom',set(d.GEOID)-set(g.GEOID),'geom not data',len(set(g.GEOID)-set(d.GEOID)))
print('income exact duplicates')
print(d.median_household_income_usd_est.value_counts().head(15).to_string())
