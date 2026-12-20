import os, pandas as pd, geopandas as gpd
b=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(b+'/hospitals.csv', nrows=5).to_string())
print('hospital cols',pd.read_csv(b+'/hospitals.csv',nrows=0).columns.tolist())
print('counties',gpd.read_file(b+'/counties.geojson').head().to_string(), '\n', gpd.read_file(b+'/counties.geojson').columns, gpd.read_file(b+'/counties.geojson').crs)
g=gpd.read_file(b+'/tracts_pa.gpkg');print('tract shape',g.shape, 'crs',g.crs, 'cols',g.columns.tolist());print(g.head().drop(columns='geometry').to_string());print(g.geom_type.value_counts())