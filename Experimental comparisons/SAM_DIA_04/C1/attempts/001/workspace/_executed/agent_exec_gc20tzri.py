import geopandas as gpd, rasterio, os
base=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(base,'tracts_az.gpkg'))
print('counties',g.groupby(['STATEFP','COUNTYFP']).size().to_dict())
with rasterio.open(os.path.join(base,'landcover_az.tif')) as r:
 print('crs',r.crs,'shape',(r.height,r.width),'bounds',tuple(round(x,4) for x in r.bounds),'res',r.res,'dtype',r.dtypes,'nodata',r.nodata)
 print('tags',r.tags());print('band',r.tags(1)); print('descriptions',r.descriptions)
 print('sample stats',r.statistics(1, approx=True) if hasattr(r,'statistics') else '')
