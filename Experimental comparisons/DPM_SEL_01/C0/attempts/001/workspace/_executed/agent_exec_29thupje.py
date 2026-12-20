import os,json,pandas as pd
from shapely.geometry import shape,Point
p=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(p+'/hospitals.csv'); az=df[df.state=='AZ'].copy(); feats=[x for x in json.load(open(p+'/counties.geojson'))['features'] if x['properties']['STATEFP']=='04']
byid={f['properties']['GEOID']:shape(f['geometry']) for f in feats}
byname={f['properties']['NAME']:f for f in feats}
for _,r in az.iterrows():
 fips=str(int(r.county_fips)).zfill(5); poly=byid.get(fips); within=poly.covers(Point(r.longitude,r.latitude)) if poly else False
 if not within: print('not within',r.hospital_id,r.county,fips,r.longitude,r.latitude,'reported poly name',byname.get(r.county,{}).get('properties',{}).get('GEOID'))
print('AZ feature names',[(f['properties']['GEOID'],f['properties']['NAME']) for f in feats]); print('csv AZ counties missing polygon',set(az.county)-set(byname))
print(az.status.value_counts(),az.beds.sum(),az.beds.isna().sum(),az.staff.isna().sum())
