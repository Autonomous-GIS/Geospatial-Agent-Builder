import os,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p))
print(len(d['features']))
for f in d['features']:
 pr=f['properties']
 if pr.get('NAME','').lower()=='king' or pr.get('GEOID')=='53033':
  import shapely.geometry as sg
  g=sg.shape(f['geometry'])
  print(pr, g.bounds, g.is_valid, g.geom_type, g.area, g.representative_point().x,g.representative_point().y)
print(sorted(set((f['properties'].get('STATEFP'), f['properties'].get('NAME')) for f in d['features'] if f['properties'].get('NAME')=='King')))