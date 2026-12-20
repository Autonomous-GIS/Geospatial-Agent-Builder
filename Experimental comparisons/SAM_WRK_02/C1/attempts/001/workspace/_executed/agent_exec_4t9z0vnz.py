import rasterio, os, json, geopandas as gpd, numpy as np
root=os.environ['AGENT_DATA_DIR']
for f in ['elevation_wa.tif','landcover_wa.tif']:
 p=os.path.join(root,f)
 with rasterio.open(p) as s:
  print(f, 'crs',s.crs,'shape',s.shape,'bounds',s.bounds,'res',s.res,'nodata',s.nodata,'dtype',s.dtypes,'transform',s.transform,'tags',s.tags())
  print('overviews',s.overviews(1))
  print('block',s.block_shapes)
  a=s.read(1,masked=True,out_shape=(min(s.height,500),min(s.width,500)))
  print('sample vals',np.unique(a.compressed())[:50], 'minmax',a.min(),a.max())
g=gpd.read_file(os.path.join(root,'counties.geojson')); print(g.crs,g.columns,len(g)); print(g[['NAME']].head() if 'NAME' in g else g.head()); print(g.total_bounds)