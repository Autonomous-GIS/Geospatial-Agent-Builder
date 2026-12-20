import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text().replace('crs="EPSG:4326").to_crs(METRIC_CRS).geometry.values','crs="EPSG:4326").to_crs(METRIC_CRS).values');p.write_text(s)
import runpy
runpy.run_path(str(p),run_name='__main__')