import json
from pathlib import Path
import os
x=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
print(x.get('crs'))
try:
 import scipy; print('scipy',scipy.__version__)
except Exception as e: print(e)
