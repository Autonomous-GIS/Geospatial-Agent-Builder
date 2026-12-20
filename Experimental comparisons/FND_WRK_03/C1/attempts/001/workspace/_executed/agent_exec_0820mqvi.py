import geopandas as gpd,os
from rasterio.windows import from_bounds
import rasterio
D=os.environ['AGENT_DATA_DIR']
c=gpd.read_file(os.path.join(D,'counties.geojson')); print(c.STATEFP.dtype,c.STATEFP.unique()[:10]); p=c[c.STATEFP.astype(str).str.zfill(2)=='42']; print('selected',len(p),p[['GEOID','STATEFP','NAME']].head(10).to_string(index=False),p.total_bounds)
p=p.to_crs('EPSG:5070'); print('bounds5070',p.total_bounds)
with rasterio.open(os.path.join(D,'landcover_pa.tif')) as r: print('raster bounds',r.bounds,'trans',r.transform); print('window',from_bounds(*p.total_bounds,r.transform))