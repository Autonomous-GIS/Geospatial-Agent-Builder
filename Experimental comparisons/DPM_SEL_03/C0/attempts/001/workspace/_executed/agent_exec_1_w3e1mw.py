import os, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']
print('gpd',gpd.__version__)
import fiona
print(fiona.listlayers(p+'/roads_pa.gpkg'))
r=gpd.read_file(p+'/roads_pa.gpkg',layer=fiona.listlayers(p+'/roads_pa.gpkg')[0])
c=gpd.read_file(p+'/counties.geojson')
print(r.shape,r.crs,r.dtypes);print(r.head(3).to_string()); print('county',c.shape,c.crs,c.columns.tolist());print(c.head().to_string())