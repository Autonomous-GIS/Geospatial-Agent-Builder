import geopandas as gpd, rasterio, os
from pathlib import Path
from rasterio.warp import transform_bounds
p=Path(os.environ['AGENT_DATA_DIR']); v=gpd.read_file(p/'counties.geojson')
t=v[v.GEOID.astype(str)=='42027']
print('target count',len(t),'name',t[['GEOID','STATEFP','COUNTYFP','NAME','LSAD','CENSUSAREA']].to_dict('records'))
print('geom valid/empty/area',t.geometry.is_valid.tolist(),t.geometry.is_empty.tolist(),t.geometry.area.tolist())
with rasterio.open(p/'landcover_pa.tif') as s:
 q=t.to_crs(s.crs)
 print('county CRS bounds',q.total_bounds,'raster bounds',s.bounds,'overlap',q.total_bounds[0]<s.bounds.right and q.total_bounds[2]>s.bounds.left and q.total_bounds[1]<s.bounds.top and q.total_bounds[3]>s.bounds.bottom)
 print('features',len(q), q.geometry.iloc[0].geom_type)
