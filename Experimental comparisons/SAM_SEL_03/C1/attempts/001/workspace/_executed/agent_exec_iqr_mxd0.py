import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text();s=s.replace('tracts["_internal_point"] = gpd.points_from_xy(\n    pd.to_numeric(tracts["INTPTLON"].astype(str).str.replace("+", "", regex=False)),\n    pd.to_numeric(tracts["INTPTLAT"].astype(str).str.replace("+", "", regex=False)),\n    crs="EPSG:4326").to_crs(METRIC_CRS).values','tracts["_internal_point"] = gpd.GeoSeries(gpd.points_from_xy(\n    pd.to_numeric(tracts["INTPTLON"].astype(str).str.replace("+", "", regex=False)),\n    pd.to_numeric(tracts["INTPTLAT"].astype(str).str.replace("+", "", regex=False))),\n    index=tracts.index, crs="EPSG:4326").to_crs(METRIC_CRS)')
p.write_text(s)
import runpy
runpy.run_path(str(p),run_name='__main__')