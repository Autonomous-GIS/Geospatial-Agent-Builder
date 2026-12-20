import rasterio,os,geopandas as gpd
from rasterio.warp import transform_bounds
r=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_wa.tif'); q=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(q); k=g[(g.STATEFP=='53')&(g.NAME=='King')].to_crs(5070)
with rasterio.open(r) as s:
 print('bounds raster',s.bounds,'county',k.total_bounds)
 print('window',rasterio.windows.from_bounds(*k.total_bounds,transform=s.transform).round_offsets().round_lengths())
