import os,pandas as pd,json
from shapely.geometry import shape,Point
root=os.environ['AGENT_DATA_DIR'];h=pd.read_csv(root+'/hospitals.csv');g=json.load(open(root+'/counties.geojson')); fs=[f for f in g['features'] if f['properties']['STATEFP']=='42'];
pa=h[h.state=='PA']; out=[]
for _,r in pa.iterrows():
 pt=Point(r.longitude,r.latitude); x=[f['properties'] for f in fs if shape(f['geometry']).covers(pt)][0]
 if str(r.county).strip().casefold()!=x['NAME'].casefold(): out.append((r.hospital_id,r.county,int(r.county_fips),x['NAME'],x['GEOID']))
print(len(out),out[:20])