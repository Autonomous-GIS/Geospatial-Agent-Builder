import geopandas as gpd, pandas as pd, rasterio, os
root=os.environ['AGENT_DATA_DIR']
print(pd.read_csv(root+'/county_population.csv').head(), pd.read_csv(root+'/county_population.csv').columns)
print(gpd.read_file(root+'/counties.geojson').head(), gpd.read_file(root+'/counties.geojson').crs)
import fiona
print(fiona.listlayers(root+'/roads_az.gpkg'))
