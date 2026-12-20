from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'king_elevation.py'
s=p.read_text().replace('from rasterio.features import geometry_mask\nfrom rasterio.windows import geometry_window','from rasterio.features import geometry_mask, geometry_window')
p.write_text(s)
import subprocess,sys
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,timeout=300)
print('rc',r.returncode,'out',r.stdout[-2000:],'err',r.stderr[-4000:])