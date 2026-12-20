import os, subprocess, sys, json, csv
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run([sys.executable,'-m','unittest','-v','test_terrain_cover_pipeline.py'],cwd=ws,text=True,capture_output=True)
print('TEST',r.returncode,r.stderr[-1000:])
r2=subprocess.run([sys.executable,str(ws/'terrain_cover_pipeline.py'),'--data-dir',os.environ['AGENT_DATA_DIR'],'--output-dir',str(ws)],cwd=ws,text=True,capture_output=True,timeout=300)
print('RUN',r2.returncode,r2.stdout,r2.stderr[-1000:])
# Reload and assert core outputs
with open(ws/'travis_terrain_cover.csv') as f: rows=list(csv.DictReader(f))
m=json.load(open(ws/'grid_metadata.json'))
print('VALID',len(rows),[r['cover_group'] for r in rows],sum(int(r['pixel_count']) for r in rows),m['pixels_with_slope_and_cover'],m['target_crs'],m['resolution_map_units'],m['pixel_area_m2'])
print('FILES',[(n,(ws/n).stat().st_size) for n in ['terrain_cover_pipeline.py','travis_terrain_cover.csv','grid_metadata.json','test_terrain_cover_pipeline.py']])