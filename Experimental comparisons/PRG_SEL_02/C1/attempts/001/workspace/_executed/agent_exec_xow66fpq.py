import os,csv
from pathlib import Path
from collections import Counter
import fiona,rasterio
w=Path(os.environ['AGENT_WORKSPACE'])
with fiona.open(w/'maricopa_developed.gpkg',layer='tracts') as gp:
 feats=list(gp); assert len(feats)==1009; assert all(x['properties']['COUNTYFP']=='013' for x in feats)
 assert gp.crs and gp.schema['properties']['DEV_SHARE']=='float'
with (w/'validation.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==1009 and len({r['GEOID'] for r in rows})==1009
assert all(r['share_in_0_1']=='true' and r['developed_le_valid']=='true' and r['area_identity_ok']=='true' for r in rows)
assert sum(int(r['valid_landcover_pixels']) for r in rows)==26550250
assert sum(int(r['developed_pixels']) for r in rows)==3776777
print('PASS: 1009 records; validation flags all true; valid/developed pixels = 26,550,250 / 3,776,777')
print('Workspace deliverables:')
for f in ['developed_area.py','maricopa_developed.gpkg','validation.csv']:
 p=w/f; print(f,p.stat().st_size,'bytes')
