import os, pandas as pd, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(p+'/hospitals.csv')
print('hosp',h.shape,h.columns.tolist());print(h.head().to_string())
c=gpd.read_file(p+'/counties.geojson');print('counties',c.shape,c.crs,c.columns.tolist());print(c.head(2).to_string())
t=gpd.read_file(p+'/tracts_pa.gpkg');print('tracts',t.shape,t.crs,t.columns.tolist()); print(t.head(2).drop(columns='geometry').to_string());print(t.geometry.geom_type.value_counts())