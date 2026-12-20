import os,pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','acs_wa.csv']:
 df=pd.read_csv(os.path.join(D,f)); print('\n',f,df.shape,df.columns.tolist()); print(df.head(3).to_string(index=False))
for f in ['tracts_wa.gpkg','counties.geojson']:
 x=gpd.read_file(os.path.join(D,f)); print('\n',f,x.shape,x.crs,x.columns.tolist()); print(x.head(2).drop(columns='geometry').to_string(index=False)); print(x.geom_type.value_counts().to_dict())