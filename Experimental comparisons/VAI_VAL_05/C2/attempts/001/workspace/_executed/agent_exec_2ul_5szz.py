import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'; s=p.read_text()
s=s.replace("buffer_union = gpd.GeoSeries(site_geoms, crs=PROJECTED).buffer(radius*1000).unary_union.intersection(county_geom)", "buffer_union = gpd.GeoSeries(site_geoms, crs=PROJECTED).buffer(radius*1000).unary_union")
s=s.replace("bu_r = gpd.GeoSeries([buffer_union], crs=PROJECTED).to_crs(raster_crs).iloc[0]", "land_buffer = buffer_union.intersection(county_geom)\n    bu_r = gpd.GeoSeries([land_buffer], crs=PROJECTED).to_crs(raster_crs).iloc[0]")
p.write_text(s)
W=Path(os.environ['AGENT_WORKSPACE'])
