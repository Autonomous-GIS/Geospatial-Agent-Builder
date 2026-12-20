import rasterio, os, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['elevation_wa.tif','landcover_wa.tif']:
 with rasterio.open(D/f) as ds:
  print(f, ds.driver, ds.crs, ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.res,ds.bounds,ds.transform,ds.units,ds.descriptions,ds.tags(), ds.tags(1))
  print('overviews', ds.overviews(1))
print('county sample')
import json
x=json.load(open(D/'counties.geojson')); print(x.keys(),len(x['features']), x['features'][0]['properties'])