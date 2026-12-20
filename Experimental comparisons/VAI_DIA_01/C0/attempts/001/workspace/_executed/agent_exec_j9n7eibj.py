import rasterio, os, json, geopandas as gpd, numpy as np
base=os.environ['AGENT_DATA_DIR']
r=rasterio.open(base+'/landcover_wa.tif'); print(r.profile); print('bounds',r.bounds,'crs',r.crs,'nodata',r.nodata,'dtypes',r.dtypes)
print('tags',r.tags()); print('band tags',r.tags(1))
for p in [base+'/counties.geojson']:
 g=gpd.read_file(p);print(g.shape,g.crs,g.columns);print(g.head(3).to_string())
