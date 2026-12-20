import os, geopandas as gpd, pandas as pd, json
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D): print(f,os.path.getsize(os.path.join(D,f)))
c=gpd.read_file(os.path.join(D,'counties.geojson')); r=gpd.read_file(os.path.join(D,'roads_wa.gpkg')); p=pd.read_csv(os.path.join(D,'county_population.csv'))
print('county',c.shape,c.crs,c.columns.tolist()); print(c.head(2).to_string()); print('roads',r.shape,r.crs,r.columns.tolist());print(r.head(3).to_string());print('pop',p.shape,p.columns.tolist(),p.head().to_string()); print('geom',r.geom_type.value_counts().to_dict(),c.geom_type.value_counts().to_dict())