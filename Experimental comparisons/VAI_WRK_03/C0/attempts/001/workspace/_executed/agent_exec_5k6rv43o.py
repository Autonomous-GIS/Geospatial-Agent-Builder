# no-op stats by point-matching previous
import pandas as pd,os,json
from shapely.geometry import shape,Point
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); g=json.load(open(D+'/counties.geojson'))
polys={f['properties']['GEOID']:shape(f['geometry']) for f in g['features']}
mis=[]
for _,r in h[h.state=='PA'].iterrows():
 p=Point(r.longitude,r.latitude)
 loc=next((k for k,v in polys.items() if v.covers(p)),None)
 if loc and str(int(r.county_fips)).zfill(5)!=loc: mis.append(r)
print(len(mis)); print('missing beds mismatch',sum(m.beds.isna() for _,m in pd.DataFrame(mis).iterrows()) if False else sum(pd.isna(x.beds) for x in mis))
print('centre counts',len(h[(h.state=='PA')&(h.county_fips==42027)]), 'staff missing',h[(h.state=='PA')&(h.county_fips==42027)].staff.isna().sum())