import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'build_brooklyn_facilities.py'
s=p.read_text()
old="""import numpy as np
import pandas as pd
import geopandas as gpd
from shapely import wkt, to_wkt
from pyproj import Transformer"""
new="""import numpy as np
import pandas as pd
from pyproj.datadir import get_data_dir
# Keep GDAL/OGR's PROJ data path aligned with pyproj when the environment does
# not provide a usable PROJ_LIB; avoids implicit/broken CRS database lookup.
proj_lib=os.environ.get('PROJ_LIB')
if not proj_lib or not (Path(proj_lib)/'proj.db').is_file():
    os.environ['PROJ_LIB']=get_data_dir()
import geopandas as gpd
from shapely import wkt, to_wkt
from pyproj import Transformer"""
if old not in s: raise SystemExit('import block missing')
s=s.replace(old,new)
p.write_text(s)
print('PROJ_LIB initialization added')