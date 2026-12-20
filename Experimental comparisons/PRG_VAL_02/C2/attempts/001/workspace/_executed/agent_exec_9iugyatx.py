import json, pathlib, os, importlib.util
f=json.load(open(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
print(f.get('crs')); print(f['features'][2].keys())
for x in ['shapely','pyproj','rasterio','numpy','pytest'] : print(x, bool(importlib.util.find_spec(x)))
