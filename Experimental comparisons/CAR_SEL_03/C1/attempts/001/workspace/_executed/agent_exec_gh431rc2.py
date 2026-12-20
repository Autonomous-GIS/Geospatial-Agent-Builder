import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(p+'/acs_az.csv'); g=gpd.read_file(p+'/tracts_az.gpkg')
print(a.shape,g.shape); print(a.dtypes); print(a[['state','county','GEOID']].drop_duplicates().groupby(['state','county']).size().to_string());
print('tract county ids',g[['STATEFP','COUNTYFP']].drop_duplicates().to_dict('records'))
print('Pima rows',a[(a.state==4)&(a.county==19)].shape); print(a[(a.state==4)&(a.county==19)].head(3).to_string(index=False)); print('dups geoid',a.GEOID.duplicated().sum(), 'nulls',a.isna().sum().to_dict()); print('Pima stats',a[(a.state==4)&(a.county==19)].below_poverty_est.describe().to_dict())