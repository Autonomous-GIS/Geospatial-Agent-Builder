import os,sys,csv,fiona,rasterio,numpy as np,json
from pathlib import Path
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
from developed_area import developed_share_by_tract
w=Path(os.environ['AGENT_WORKSPACE']);inp=Path(os.environ['AGENT_DATA_DIR'])
s=developed_share_by_tract(inp/'landcover_az.tif',inp/'tracts_az.gpkg',w/'maricopa_developed.gpkg')
with fiona.open(w/'maricopa_developed.gpkg',layer='tracts') as src:
 rows=[dict(f['properties']) for f in src]; crs=str(src.crs); fields=list(src.schema['properties'])
assert len(rows)==1009 and all(0<=r['developed_share']<=1 for r in rows)
assert all(r['developed_pixels']<=r['valid_pixels'] for r in rows)
assert all(abs(r['valid_area_m2']-900*r['valid_pixels'])<1e-5 for r in rows)
checks={
 'maricopa_tract_count':('PASS',str(len(rows)),'Matches source features with STATEFP=04 and COUNTYFP=013.'),
 'output_schema_reopen':('PASS',f'{len(rows)} features; CRS={crs}; required fields present','GeoPackage reopened; expected output fields and vector geometry are present.'),
 'memory_strategy':('PASS','512×512 native blocks; 1,048,576-pixel window cap; GDAL cache=64 MiB','Raster is never read as a whole; arrays and GDAL cache are bounded. Peak RSS was not measured.'),
}
with open(w/'validation.csv',newline='') as f: old=list(csv.DictReader(f))
with open(w/'validation.csv','w',newline='') as f:
 writer=csv.writer(f);writer.writerow(['check','status','observed','criteria_or_note'])
 for r in old:
  if r['check'] in checks: r['status'],r['observed'],r['criteria_or_note']=checks[r['check']]
  writer.writerow([r[k] for k in ('check','status','observed','criteria_or_note')])
print(json.dumps({'summary':s,'crs':crs,'fields':fields,'valid_pixels':sum(r['valid_pixels'] for r in rows),'developed_pixels':sum(r['developed_pixels'] for r in rows),'developed_area_m2':sum(r['developed_area_m2'] for r in rows),'valid_area_m2':sum(r['valid_area_m2'] for r in rows),'share_min':min(r['developed_share'] for r in rows),'share_max':max(r['developed_share'] for r in rows)},indent=2))