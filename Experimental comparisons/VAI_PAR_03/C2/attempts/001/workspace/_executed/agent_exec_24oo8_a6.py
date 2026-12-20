import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('_, _, meters = geod.inv(lon[:, None], lat[:, None], hlon[None, :], hlat[None, :])','shape = (len(lon), len(hlon))\n_, _, meters = geod.inv(np.broadcast_to(lon[:, None], shape), np.broadcast_to(lat[:, None], shape),\n                        np.broadcast_to(hlon[None, :], shape), np.broadcast_to(hlat[None, :], shape))')
p.write_text(s)
