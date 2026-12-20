import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_wa.csv','county_population.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False))
for f in ['tracts_wa.gpkg','roads_wa.gpkg']:
 p=os.path.join(D,f); x=gpd.read_file(p); print('\n',f,x.shape,x.crs,x.columns.tolist()); print(x.head(2).to_string(index=False)); print(x.geom_type.value_counts().to_dict())
