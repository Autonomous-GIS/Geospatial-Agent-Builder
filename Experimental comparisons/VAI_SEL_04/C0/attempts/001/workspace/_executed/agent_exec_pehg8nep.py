import json,os
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print([(f['properties']['GEOID'],f['properties']['NAME']) for f in j['features'] if f['properties']['STATEFP']=='42' and f['properties']['NAME']=='Allegheny'])