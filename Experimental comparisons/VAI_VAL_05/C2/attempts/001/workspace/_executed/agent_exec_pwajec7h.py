from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'analysis.py'; s=p.read_text()
s=s.replace("buffer_union = gpd.GeoSeries(site_geoms, crs=PROJECTED).buffer(radius*1000).unary_union", "buffer_union = gpd.GeoSeries(site_geoms, crs=PROJECTED).buffer(radius*1000).unary_union.intersection(county_geom)")
s=s.replace("method='NLCD-style class codes 21-24 within union of site-centered buffers; pixel-center mask',", "method='class codes 21-24 within union of site-centered buffers clipped to King County; pixel-center mask',")
s=s.replace("caveat='Buffer is a sensitivity geography, not a scientifically established influence area; land cover is not exposure.'", "caveat='Buffer is a sensitivity geography, not a scientifically established influence area; buffer clipped to King County; land cover is not exposure.'")
p.write_text(s)
