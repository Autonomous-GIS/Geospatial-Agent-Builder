import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py'); s=open(p).read().replace('from rasterio.features import geometry_mask','from rasterio.features import geometry_mask, geometry_window').replace('from rasterio.windows import geometry_window, transform as window_transform','from rasterio.windows import transform as window_transform'); open(p,'w').write(s)
import subprocess,sys
r=subprocess.run([sys.executable,p],capture_output=True,text=True,timeout=180); print('exit',r.returncode,'stderr',r.stderr[:3000]); print(r.stdout[:10000])