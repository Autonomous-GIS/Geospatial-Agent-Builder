import os, json, pandas as pd
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/hospitals.csv'); s=d[(d.state=='TX')&(d.county_fips==48201)&d.status.eq('OPEN')]
print(s.type.value_counts().to_string())
print(s.name.value_counts().to_dict())
g=json.load(open(D+'/counties.geojson'))
f=[x for x in g['features'] if x['properties'].get('GEOID')=='48201'][0]
print(f['properties'],f['geometry']['type'])
