import os,pandas as pd, geopandas as gpd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv'); df=pd.read_csv(p)
print('rows',len(df),'cols',df.columns.tolist()); print(df.dtypes.to_dict()); print('centre rows',sum(df.county==27)); print(df[df.county==27].head(10).to_string(index=False)); print(df[df.county==27].tail(3).to_string(index=False));
print('state/county uniques',df[['state','county']].drop_duplicates().shape,'geo dup',df.GEOID.duplicated().sum()); print('missing',df.isna().sum().to_dict())
print('Centre sums',df[df.county==27][['total_population_est','poverty_universe_est','below_poverty_est']].sum().to_dict())