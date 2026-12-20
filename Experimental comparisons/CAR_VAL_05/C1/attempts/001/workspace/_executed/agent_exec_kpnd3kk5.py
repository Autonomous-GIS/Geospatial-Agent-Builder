import json, pathlib, os, pandas as pd
from shapely.geometry import shape, Point
j=json.load(open(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
pa=[f for f in j['features'] if f['properties']['STATEFP']=='42']
print('nPA counties',len(pa),'unique geoids',len(set(f['properties']['GEOID'] for f in pa)))
x=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); x=x[(x.state_fips==42)&(pd.to_datetime(x.date_local).dt.year==2024)]
loc=x[['state_fips','county_fips','site_num','latitude','longitude']].drop_duplicates()
polys=[(f['properties']['GEOID'],shape(f['geometry'])) for f in pa]
checks=[]
for r in loc.itertuples(index=False):
 pt=Point(r.longitude,r.latitude)
 cand=[fid for fid,poly in polys if poly.covers(pt)]
 checks.append((str(int(r.county_fips)).zfill(3),cand))
print('locations',len(loc),'boundary covered count',sum(bool(c) for _,c in checks),'ambiguous',sum(len(c)>1 for _,c in checks),'coded!=geo',sum(not any(fid.endswith(cc) for fid in c) for cc,c in checks))
print('mismatches',[(cc,c) for cc,c in checks if not any(fid.endswith(cc) for fid in c)][:15])