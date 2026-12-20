from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text(); s=s.replace('_, _, geodesic_m = geod.inv(lon[:, None], lat[:, None], hlon[None, :], hlat[None, :])','lon_grid, hlon_grid = np.broadcast_arrays(lon[:, None], hlon[None, :])\n    lat_grid, hlat_grid = np.broadcast_arrays(lat[:, None], hlat[None, :])\n    _, _, geodesic_m = geod.inv(lon_grid, lat_grid, hlon_grid, hlat_grid)'); p.write_text(s)
import subprocess
r=subprocess.run(['python',str(p)],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr[:1000])