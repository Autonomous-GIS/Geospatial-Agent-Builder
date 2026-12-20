from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
s=p.read_text(); s=s.replace('import rasterio\nfrom rasterio.mask import mask','import rasterio\nfrom pyproj import CRS\nfrom rasterio.mask import mask')
s=s.replace('    axes = ds.crs.axis_info\n','    axes = CRS.from_user_input(ds.crs).axis_info\n')
p.write_text(s)
