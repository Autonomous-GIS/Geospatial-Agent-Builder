import pandas as pd,json,os
from shapely.geometry import shape,Point
D=os.environ['AGENT_DATA_DIR'];h=pd.read_csv(D+'/hospitals.csv');g=json.load(open(D+'/counties.geojson'))
polys={f['properties']['GEOID']:shape(f['geometry']) for f in g['features']}
mis=[]; outside=[]
for _,r in h.iterrows():
 if pd.isna(r.latitude) or pd.isna(r.longitude): continue
 claimed=str(int(r.county_fips)).zfill(5) if pd.notna(r.county_fips) else ''
 # state-based match all features
 pt=Point(r.longitude,r.latitude)
 loc=next((k for k,p in polys.items() if p.covers(pt)),None)
 if claimed and loc and claimed!=loc: mis.append((r.hospital_id,r.state,r.county,claimed,loc,r.beds,r.status,r.type,r.latitude,r.longitude))
 if claimed and not loc: outside.append((r.hospital_id,r.state,claimed))
print('mismatches',len(mis),'outside',len(outside)); print(*mis[:40],sep='\n');print('Centre exact', [x for x in mis if '42027' in x])