import os, csv, json, runpy, hashlib
from pathlib import Path
import numpy as np, rasterio
from rasterio.mask import mask
from rasterio.warp import transform_geom
from rasterio.features import geometry_mask
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
script=w/'analysis.py'; ns=runpy.run_path(str(script))
# regenerate output and capture fresh diagnostics
D=ns['run'](d/'landcover_pa.tif',d/'counties.geojson',w/'results.csv')
rows=list(csv.DictReader((w/'results.csv').open()))
assert sum(int(x['direct_pixel_count']) for x in rows)==D['valid_pixels']
assert all(int(x['count_difference'])==0 and x['direct_pixel_count']==x['window_pixel_count'] for x in rows)
assert abs(sum(float(x['percent_of_valid_pixels']) for x in rows)-100)<1e-6
assert sum(float(x['area_km2']) for x in rows)==round(D['valid_pixels']*.0009,6)
note=(w/'decision_note.md').read_text(); assert len(note.split()) <=400
# The table codes/counts directly match a fresh independent extraction of masked county crop.
g, crs=ns['load_county'](d/'counties.geojson')
with rasterio.open(d/'landcover_pa.tif') as ds:
    gg=transform_geom(crs,ds.crs,g)
    a,_=mask(ds,[gg],crop=True,all_touched=False,filled=False,indexes=1)
    vals=a.compressed()
    u,c=np.unique(vals,return_counts=True)
    observed={int(k):int(v) for k,v in zip(u,c)}
    from_csv={int(x['class_code']):int(x['direct_pixel_count']) for x in rows}
    assert observed==from_csv
print(json.dumps({'diagnostics':D,'csv_class_rows':len(rows),'sum_counts':sum(int(x['direct_pixel_count']) for x in rows),'percent_total':sum(float(x['percent_of_valid_pixels']) for x in rows),'note_words':len(note.split()),'independent_crop_histogram_matches':True,'artifacts':{n:(w/n).stat().st_size for n in ['analysis.py','results.csv','decision_note.md']}},indent=2))