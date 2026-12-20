import rasterio, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_wa.tif')
with rasterio.open(p) as s:
 print(s.profile); print('tags',s.tags()); print('bandtags',s.tags(1)); print('cmap',s.colormap(1) if s.count else None)
 print('block',s.block_shapes)
import geopandas as gpd
q=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(q)
print(g.shape,g.crs,g.columns.tolist(),g.geom_type.value_counts().to_dict())
print(g.head(2).to_string())