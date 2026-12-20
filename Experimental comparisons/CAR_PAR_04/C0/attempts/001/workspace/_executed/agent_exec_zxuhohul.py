import json,os
f=next(x for x in json.load(open(os.environ['AGENT_DATA_DIR']+'/counties.geojson'))['features'] if x['properties']['GEOID']=='04019')
print(f['geometry']['type'], len(f['geometry']['coordinates']))
import importlib.util; print('adjustText',bool(importlib.util.find_spec('adjustText')))