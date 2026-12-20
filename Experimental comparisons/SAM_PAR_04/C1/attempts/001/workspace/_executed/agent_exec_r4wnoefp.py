import os, pandas as pd, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(root+'/hospitals.csv').head().to_string()); print(pd.read_csv(root+'/hospitals.csv').columns.tolist(), pd.read_csv(root+'/hospitals.csv').shape)
print(gpd.read_file(root+'/counties.geojson').head().to_string()); print(gpd.read_file(root+'/counties.geojson').crs, gpd.read_file(root+'/counties.geojson').columns)
print(gpd.list_layers(root+'/roads_pa.gpkg'))