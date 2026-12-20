import os, rasterio, fiona, numpy as np, csv, math
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
print('files',[(p.name,p.stat().st_size) for p in W.iterdir() if p.name in {'analysis.py','denominator_check.csv','decision_note.md','skill_task_state.json'}])
with rasterio.open(D/'landcover_az.tif') as ds:
 print('raster',ds.crs,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.transform, ds.tags(),ds.tags(1))
 print('crs details',ds.crs.to_wkt()[:180])
with fiona.open(D/'counties.geojson') as src:
 fs=[f for f in src if f['properties'].get('GEOID')=='04005']
 print('county matching features',len(fs),'crs',src.crs, 'name',fs[0]['properties'] if fs else None)
rows=list(csv.DictReader(open(W/'denominator_check.csv')))
print('CSV',rows)
print('note words',len((W/'decision_note.md').read_text().split()))
print('km2 approximate county CENSUSAREA',18618.885*2.58999)
