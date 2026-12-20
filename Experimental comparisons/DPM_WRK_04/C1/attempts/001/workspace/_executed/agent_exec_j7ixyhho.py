import os, rasterio, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']
with rasterio.open(os.path.join(p,'landcover_pa.tif')) as s:
 print('raster',s.crs,s.bounds,s.width,s.height,s.count,s.dtypes,s.nodata,s.res,s.transform)
 print('descriptions',s.descriptions,'units',s.units,'scales',s.scales,'offsets',s.offsets,'block',s.block_shapes)
 print('tags',s.tags())
g=gpd.read_file(os.path.join(p,'counties.geojson'))
print('vector',len(g),g.crs,g.columns.tolist(),g.geom_type.value_counts().to_dict())
print(g.head(3).drop(columns='geometry').to_string())
print(g[g.astype(str).apply(lambda c:c.str.contains('Centre',case=False,na=False)).any(axis=1)].drop(columns='geometry').to_string(index=False))