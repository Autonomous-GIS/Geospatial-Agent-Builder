import pandas as pd, geopandas as gpd, pathlib, os
b=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(b/'acs_fl.csv',dtype={'state':str,'county':str,'tract':str,'GEOID':str})
print(df.shape, df.dtypes.to_dict())
print('nulls',df.isna().sum().to_dict(),'dups geoid',df.GEOID.duplicated().sum())
print('states',df.state.value_counts().head().to_dict(),'geo lens',df.GEOID.str.len().value_counts().to_dict())
print('county count',df.loc[df.state=='12','county'].nunique(), 'tractrows',sum(df.state=='12'))
print('county roll',df.loc[df.state=='12'].groupby('county').size().describe())
print('values',df[['total_population_est','poverty_universe_est','below_poverty_est']].describe().to_string())
c=gpd.read_file(b/'counties.geojson'); print('fl county records',sum(c.STATEFP=='12'), 'dups',c.GEOID.duplicated().sum()); print('geoid sample',c.GEOID.head().tolist());
print('CSV geo sample',df.GEOID.head().tolist());
print('nonfl examples',df[df.state!='12'].head(3).to_string(index=False))
