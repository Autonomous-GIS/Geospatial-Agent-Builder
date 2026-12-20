import os,json,pathlib
b=pathlib.Path(os.environ['AGENT_DATA_DIR']); g=json.load(open(b/'counties.geojson'))
az=[f for f in g['features'] if f['properties'].get('STATEFP')=='04']
print('Arizona boundary features',len(az)); print([(f['properties']['GEOID'],f['properties']['NAME']) for f in az])
