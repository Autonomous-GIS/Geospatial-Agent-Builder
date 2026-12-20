from pathlib import Path
import os,csv, json, geopandas as gpd, rasterio, numpy as np
from rasterio.features import geometry_window, geometry_mask
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']);
# Verify saved CSV basic arithmetic
rows=list(csv.DictReader((ws/'king_landcover_areas.csv').open()))
cat=rows[:-1]; totalrow=rows[-1]
print('CSV row count',len(rows),'total',totalrow)
print('pct sum',sum(float(r['percent_of_valid_raster_area']) for r in cat))
print('top classes',[(r['category'],r['pixel_count'],r['area_sq_km'],r['percent_of_valid_raster_area']) for r in sorted(cat,key=lambda r:int(r['pixel_count']),reverse=True)[:4]])
# versions and geometry diagnostics
import geopandas, rasterio, shapely, matplotlib
print('versions',geopandas.__version__,rasterio.__version__,shapely.__version__,matplotlib.__version__)
c=gpd.read_file(root/'counties.geojson'); k=c[(c.GEOID.astype(str).str.zfill(5)=='53033')&(c.NAME=='King')]
print('King count',len(k),'invalid',int((~k.geometry.is_valid).sum()),'empty',int(k.geometry.is_empty.sum()),'duplicate GEOID',int(c.GEOID.duplicated().sum()),'CRS',c.crs)
