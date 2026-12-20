import fiona,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
with fiona.open(p) as s:
 print(len(s),s.schema,s.crs,s.bounds)
 for i,x in enumerate(s):
  if x['properties'].get('GEOID')=='53033' or 'King' in str(x['properties']): print(dict(x['properties']))