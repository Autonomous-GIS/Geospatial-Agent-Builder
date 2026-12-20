import os, pandas as pd, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(base+'/hospitals.csv')
print(h.shape, h.columns.tolist()); print(h.head(3).to_string(index=False)); print(h.dtypes)
c=gpd.read_file(base+'/counties.geojson'); print('counties',c.shape,c.crs,c.columns.tolist()); print(c.head(2).to_string(index=False))
t=gpd.read_file(base+'/tracts_pa.gpkg'); print('tracts',t.shape,t.crs,t.columns.tolist()); print(t.head(2).to_string(index=False)); print(t.geom_type.value_counts().to_dict())