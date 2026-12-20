from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace('from shapely.ops import transform as transform_geometry','from shapely import transform as transform_geometry')
s=s.replace('geom = transform_geometry(tx.transform, geom)','geom = transform_geometry(geom, tx.transform, interleaved=False)')
p.write_text(s)
