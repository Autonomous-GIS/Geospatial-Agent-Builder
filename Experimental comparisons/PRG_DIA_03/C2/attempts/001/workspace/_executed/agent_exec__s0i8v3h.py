import os, json, csv
from pathlib import Path
from rasterio.features import geometry_window
from rasterio.warp import transform_geom
import rasterio
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
# validate csv invariants and inspect crop size / geometry validity
rows=list(csv.DictReader(open(w/'results.csv')))
with rasterio.open(d/'landcover_pa.tif') as ds:
 ns=__import__('runpy').run_path(str(w/'analysis.py'))
 g,src=ns['load_county'](d/'counties.geojson'); g=transform_geom(src,ds.crs,g)
 win=geometry_window(ds,[g])
 import shapely.geometry
 sg=shapely.geometry.shape(g)
 print('county_bbox_window',int(win.height),int(win.width),'geom_valid',sg.is_valid,'geom_area_crs2',round(sg.area))
print('class rows',len(rows),'total direct',sum(int(x['direct_pixel_count']) for x in rows),'diffs',set(x['count_difference'] for x in rows),'pct_sum',sum(float(x['percent_of_valid_pixels']) for x in rows))
print('area total km2',sum(float(x['area_km2']) for x in rows))
