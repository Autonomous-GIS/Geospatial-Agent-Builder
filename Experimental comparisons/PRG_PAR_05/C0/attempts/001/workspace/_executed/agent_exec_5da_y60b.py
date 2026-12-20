import os, geopandas as gpd, rasterio, numpy as np
D=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(os.path.join(D,'tracts_wa.gpkg'))
print(g.shape,g.crs,g.columns.tolist())
print(g.head(3).drop(columns='geometry').to_string(index=False))
print(g.geometry.geom_type.value_counts().to_dict())
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as r:
 print(r.crs,r.width,r.height,r.count,r.dtypes,r.nodata,r.transform,r.bounds)
 print('tags',r.tags())
 print('band tags',r.tags(1))
 a=r.read(1,masked=True);print('stats',a.min(),a.max(),np.unique(a.compressed(),return_counts=True))