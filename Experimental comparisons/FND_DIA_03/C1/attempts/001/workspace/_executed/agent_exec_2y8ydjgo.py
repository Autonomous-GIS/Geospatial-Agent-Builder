import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'state':str,'county':str,'tract':str,'GEOID':str})
print(df.shape, df.dtypes.to_dict()); print(df[['state','county']].drop_duplicates().shape); print(df['state'].value_counts(dropna=False).to_dict()); print(df['county'].value_counts().head())
mi=df[(df.state=='12')&(df.county=='086')].copy()
print('Miami rows',len(mi)); print(mi[['GEOID','NAME','total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']].head(10).to_string(index=False)); print('missing',mi.isna().sum().to_dict()); print('tract dupe',mi.GEOID.duplicated().sum())
g=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'),layer='tracts')
print(g.shape,g.crs,g.columns.tolist(), g.head(2).to_string())
print(g.dtypes.to_dict())