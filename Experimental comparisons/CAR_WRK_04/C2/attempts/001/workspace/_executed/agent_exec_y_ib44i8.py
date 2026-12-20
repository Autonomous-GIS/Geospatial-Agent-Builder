from pathlib import Path
import os, runpy
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text()
s=s.replace("gpd.GeoSeries(list(relevant.buffer_geom), crs=METRIC_CRS).boundary.plot(ax=ax", "gpd.GeoSeries(list(shown.buffer_geom), crs=METRIC_CRS).boundary.plot(ax=ax")
s=s.replace("xy=(0.965,0.93), xytext=(0.965,0.875)", "xy=(0.965,0.78), xytext=(0.965,0.72)")
p.write_text(s)
runpy.run_path(str(p),run_name='__main__')