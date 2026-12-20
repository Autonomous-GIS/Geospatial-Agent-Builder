import json, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['web_service_features.geojson','web_map_features.geojson','web_map_config.json']:
 p=D/fn; x=json.load(open(p))
 print('\n',fn, 'top keys',x.keys())
 if 'features' in x:
  print('count',len(x['features']),'crs',x.get('crs'))
  for f in x['features'][:2]: print(f)
 else: print(x)
