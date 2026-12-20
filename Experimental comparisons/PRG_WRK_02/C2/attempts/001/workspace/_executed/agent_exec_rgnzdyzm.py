import os,pathlib,json,csv
import rasterio
from rasterio.warp import transform_geom
from shapely.geometry import shape
from pyproj import Transformer
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print(open(w/'travis_terrain_cover.csv').read())
m=json.load(open(w/'grid_metadata.json'))
print('target',m['target_grid'],'coverage',m['coverage'])
f=next(x for x in json.load(open(root/'counties.geojson'))['features'] if x['properties'].get('GEOID')=='48453')
t=Transformer.from_crs('OGC:CRS84','EPSG:5070',always_xy=True)
g=shape(f['geometry']); from shapely.ops import transform
pg=transform(t.transform,g)
print('county geom km2',pg.area/1e6,'raster center-cell area km2',m['coverage']['county_cells_in_window']*900/1e6)
with rasterio.open(root/'landcover_tx.tif') as d: print('linear units',d.crs.linear_units,'epsg',d.crs.to_epsg(),'transform',d.transform)
