import fiona, json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
with fiona.open(p) as f:
 print('crs',f.crs,'schema',f.schema,'bounds',f.bounds,'len',len(f))
 for feat in f:
  props=feat['properties']
  if any('Centre' in str(v) for v in props.values()): print(props, feat['geometry']['type'])