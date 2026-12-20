from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('("county_boundary_source", COUNTIES_IN.name),','("county_boundary_source", COUNTIES_IN.name),\n        ("county_boundary_sha256", sha256(COUNTIES_IN)),')
s=s.replace('("selected_source_nodata_cells", str(nodata_inside)),','("selected_source_nodata_cells", str(nodata_inside)),\n        ("crop_cells_outside_county", str(h*w-county_cells)),')
p.write_text(s)
import subprocess,sys
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True)
print('run',r.returncode,r.stdout,r.stderr)
