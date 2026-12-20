import json, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
g=json.load(open(p)); print(g.keys(),len(g['features'])); print(g['features'][0]['properties']); print([f['properties'] for f in g['features'] if str(f['properties'].get('STATEFP',''))=='42'][:3])