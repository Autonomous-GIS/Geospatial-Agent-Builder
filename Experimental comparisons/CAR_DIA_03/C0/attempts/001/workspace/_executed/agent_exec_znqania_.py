import pandas as pd, json, os, importlib.util
p=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(p+'/hospitals.csv')
s=d[(d.state=='TX') & (d.county_fips==48201)]
print('harris rows',len(s),'statuses',s.status.value_counts(dropna=False).to_dict())
print(s.sort_values(['latitude','longitude'])[['hospital_id','name','county','latitude','longitude','status','type','beds']].to_string(index=False))
print('dupes coordinates all',s.duplicated(['latitude','longitude'],keep=False).sum())
print('open',len(s[s.status=='OPEN']))
print('open dupes')
o=s[s.status=='OPEN']; print(o[o.duplicated(['latitude','longitude'],keep=False)].sort_values(['latitude','longitude'])[['hospital_id','name','latitude','longitude','type','beds']].to_string(index=False))
for m in ['geopandas','shapely','matplotlib','contextily','plotly']:
 print(m, bool(importlib.util.find_spec(m)))
g=json.load(open(p+'/counties.geojson'))
for f in g['features']:
 if f['properties']['GEOID']=='48201': print('boundary',f['properties'])
