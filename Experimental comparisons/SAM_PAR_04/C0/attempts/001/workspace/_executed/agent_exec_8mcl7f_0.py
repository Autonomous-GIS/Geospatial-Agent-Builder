import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(D+'/hospitals.csv').head().to_string())
print(pd.read_csv(D+'/hospitals.csv').columns)
print(gpd.list_layers(D+'/roads_pa.gpkg'))
print(gpd.read_file(D+'/counties.geojson').head().to_string())