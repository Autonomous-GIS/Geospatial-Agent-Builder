import geopandas as gpd, pandas as pd, os
base=os.environ['AGENT_DATA_DIR']
print('roads layers',gpd.list_layers(base+'/roads_pa.gpkg'))
print('counties')
c=gpd.read_file(base+'/counties.geojson');print(c.shape,c.crs,c.columns.tolist(),c.head(2).to_string(),c.geom_type.value_counts().to_dict())
h=pd.read_csv(base+'/hospitals.csv',nrows=5);print('hosp cols',h.columns.tolist());print(h.to_string(index=False))
