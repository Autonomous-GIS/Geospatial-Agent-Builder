import os, subprocess, sys
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
cmd=[sys.executable,str(ws/'align_study_rasters.py'),'--elevation',str(data/'elevation_pa.tif'),'--landcover',str(data/'landcover_pa.tif'),'--counties',str(data/'counties.geojson'),'--out-dir',str(ws)]
r=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
print('return',r.returncode,'stdout',r.stdout,'stderr',r.stderr[-3000:])
for p in ws.glob('centre*'):
 print(p.name,p.stat().st_size)
