import os,json,csv,math
from pathlib import Path
from PIL import Image
base=Path(os.environ['AGENT_WORKSPACE']); src=Path(os.environ['AGENT_DATA_DIR'])
gj=json.loads((src/'areas.geojson').read_text()); readme=(src/'README.txt').read_text()
with (base/'coverage.csv').open(newline='') as f:
 r=csv.DictReader(f); rows=list(r); cols=r.fieldnames
ids=[ft['properties']['area_id'] for ft in gj['features']]
expected={}
for ft in gj['features']:
 p=ft['properties']; n=p['connected_households']; d=p['eligible_households']
 expected[p['area_id']]=None if n is None or d in (None,0) else 100*n/d
actual={row['area_id']:(None if row['coverage_pct']=='' else float(row['coverage_pct'])) for row in rows}
assert len(ids)==6 and len(set(ids))==6
assert cols==['area_id','coverage_pct'] and [r['area_id'] for r in rows]==ids
assert actual=={k:(None if v is None else round(v,1)) for k,v in expected.items()}
assert actual['C']==0 and actual['D'] is None and actual['E'] is None
for fn in ['coverage_map.png','coverage.csv','brief.md']:
 p=base/fn; assert p.is_file() and p.stat().st_size>0
im=Image.open(base/'coverage_map.png'); im.verify()
brief=(base/'brief.md').read_text()
print({'source_features':len(ids),'source_ids':ids,'source_metadata_notes':readme.strip(),'source_crs':gj.get('crs'),'expected_pct':expected,'csv_columns':cols,'csv_rows':rows,'image_size_pixels':Image.open(base/'coverage_map.png').size,'brief_has_missing_distinction':('D has 0 eligible households' in brief and 'E has 100 eligible households' in brief),'artifact_sizes':{n:(base/n).stat().st_size for n in ['coverage_map.png','coverage.csv','brief.md']}})
