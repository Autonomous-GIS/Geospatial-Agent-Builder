import os, pathlib, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
print('DATA',root,'WORKSPACE',ws)
for p in root.rglob('*'):
 if p.is_file(): print(p.relative_to(root),p.stat().st_size)
import importlib.util
for x in ['rasterio','numpy','pandas','geopandas','shapely','pytest']:
 print(x, bool(importlib.util.find_spec(x)))