import pandas as pd,json,os
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/hospitals.csv'); p=d[(d.county=='Pima')&(d.status=='OPEN')].copy(); print(p.shape); print(p[['hospital_id','name','latitude','longitude','beds','type','status']].to_string(index=False)); print('\nBed values',p.beds.value_counts(dropna=False).sort_index().to_dict())
g=json.load(open(D+'/counties.geojson'))
for f in g['features']:
 if f['properties'].get('GEOID') in ['04019','04000'] or f['properties'].get('NAME')=='Pima': print(f['properties'])
import importlib.util
for x in ['geopandas','shapely','matplotlib','contextily','pyproj']:
 print(x, bool(importlib.util.find_spec(x)))