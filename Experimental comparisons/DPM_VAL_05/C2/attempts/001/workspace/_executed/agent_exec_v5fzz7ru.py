from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text().replace('gpd.read_file(DATA / "counties.geojson", dtype={"GEOID": str})','gpd.read_file(DATA / "counties.geojson")')
s=s.replace('tracts.to_crs(crs_area).geometry.unary_union','tracts.to_crs(crs_area).geometry.union_all()')
p.write_text(s)
