import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p); print('\n',f,df.shape,df.columns.tolist()); print(df.head(8).to_string(index=False)); print(df.dtypes)
for f in ['counties.geojson','roads_az.gpkg']:
 p=os.path.join(D,f)
 try:
  g=gpd.read_file(p); print('\n',f,g.shape,g.columns.tolist(),'crs',g.crs); print(g.head(3).to_string(index=False)); print(g.geom_type.value_counts().to_dict())
 except Exception as e: print(type(e),e)