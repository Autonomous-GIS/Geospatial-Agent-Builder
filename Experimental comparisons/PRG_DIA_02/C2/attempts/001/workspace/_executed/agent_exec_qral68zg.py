import os, subprocess, sys, json, hashlib
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
files=['king_elevation.py','king_elevation_summary.json','elevation_audit.md']
for name in files:
 p=w/name
 print(name,'exists',p.exists(),'bytes',p.stat().st_size if p.exists() else None)
# Re-run implementation to verify repeatability
r=subprocess.run([sys.executable,str(w/'king_elevation.py')],capture_output=True,text=True,timeout=300)
print('rerun_rc',r.returncode,'stderr_has_warning',bool(r.stderr.strip()))
s=json.loads((w/'king_elevation_summary.json').read_text())
print('mean',s['statistics']['area_weighted_mean'],'valid_count',s['statistics']['valid_center_cell_count'])
print('validation',s['validation'])
print('units',s['raster']['unit_metadata'],'scale_offset',s['raster']['scale'],s['raster']['offset'])
print('coverage',s['statistics']['raster_footprint_fraction_of_county'],'independent',s['geographic_validity']['independent_point_in_polygon_check'])
print('audit_has_limitation', 'unit' in (w/'elevation_audit.md').read_text().lower())