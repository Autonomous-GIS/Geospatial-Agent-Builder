from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'developed_area.py'; s=p.read_text(); s=s.replace('import rasterio\n','import rasterio\nfrom pyproj import CRS as PyprojCRS\n'); s=s.replace('axes = raster.crs.axis_info','axes = PyprojCRS.from_user_input(raster.crs).axis_info'); p.write_text(s)
print('patched')