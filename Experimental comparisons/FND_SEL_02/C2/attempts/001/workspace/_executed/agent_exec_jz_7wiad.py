from pathlib import Path
import os,csv,json,math
W=Path(os.environ['AGENT_WORKSPACE'])
for fn in ['county_developed_share.csv','methods.md','skill_task_state.json']:
 p=W/fn
 print('\n---',fn, 'exists',p.exists(),'bytes',p.stat().st_size)
 if fn.endswith('.csv'): print(p.read_text())
 elif fn.endswith('.md'): print(p.read_text())
 else:
  s=json.loads(p.read_text()); print('objective:',s['objective']); print('gates:',s['validation_gates'])
# independent recomputation from output integer counts
with open(W/'county_developed_share.csv',newline='') as f:
 for r in csv.DictReader(f):
  dev=int(r['developed_cells']); land=int(r['land_cells']); water=int(r['open_water_cells'])
  d=float(r['developed_area_km2']); la=float(r['mapped_land_area_km2']); sh=float(r['developed_share'])
  assert dev <= land and land>0 and abs(d-dev*.0009)<1e-8 and abs(la-land*.0009)<1e-8
  assert abs(sh-dev/land)<1e-9 and abs(float(r['developed_share_pct'])-100*sh)<1e-7
  assert water>=0
  print(r['county'],'checks pass; census delta %',r['raster_vs_census_land_pct'])
