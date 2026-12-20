import os, geopandas as gpd, rasterio
from rasterio.windows import from_bounds
p=os.environ['AGENT_DATA_DIR']
c=gpd.read_file(p+'/counties.geojson').query("GEOID in ['04013','04005']").to_crs('EPSG:5070')
with rasterio.open(p+'/landcover_az.tif') as s:
 for _,r in c.iterrows():
  b=r.geometry.bounds; w=from_bounds(b[0]-1200,b[1]-1200,b[2]+1200,b[3]+1200,s.transform).round_offsets().round_lengths()
  print(r['NAME'],b,w, 'pixels',w.width*w.height)
roads=gpd.read_file(p+'/roads_az.gpkg',columns=['MTFCC','county_geoid'])
print(roads.crs,roads.geometry.is_empty.sum(),roads.geometry.is_valid.sum())