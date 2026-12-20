import os, sys, csv
from pathlib import Path
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
from analysis import report_landcover_counts
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
rows=report_landcover_counts(base/'landcover_pa.tif',base/'counties.geojson',out/'results.csv')
print('classes',len(rows),'sum pixels',sum(r['pixel_count'] for r in rows),'sum pct',sum(r['percentage'] for r in rows))
print('max',max(rows,key=lambda r:r['pixel_count']))
print((out/'results.csv').read_text())