import os,json,math
from pathlib import Path
import numpy as np,pandas as pd
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
b=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(b/'hospitals.csv'); pop=pd.read_csv(b/'county_population.csv'); gj=json.loads((b/'counties.geojson').read_text())
csv=pd.read_csv(w/'county_service_accounts.csv',dtype={'county_fips':str}); rec=pd.read_csv(w/'statewide_reconciliation.csv')
# inputs and matching
assert h.hospital_id.is_unique and len(h)==1703
assert set(h.status.dropna())=={'OPEN','CLOSED'}
azpop=pop[pop.state_name.eq('Arizona')].copy(); assert len(azpop)==15 and azpop.county_fips.is_unique
assert azpop.population_2024.sum()==7582384
features={f['properties']['GEOID']:f for f in gj['features']}
tr=Transformer.from_crs(4326,32612,always_xy=True).transform
geoms=[]
for _,r in azpop.iterrows():
 g=transform(tr,shape(features[f'{int(r.GEOID):05d}']['geometry']))
 assert g.is_valid
 geoms.append(g)
# recompute independently from source rows and check county metrics against deliverable
openh=h[h.status.eq('OPEN')].copy(); assert len(openh)==1604
assert openh[['latitude','longitude']].notna().all().all()
assert openh.beds.isna().sum()==90 and (openh.beds.dropna()>=0).all()
pts=[Point(*tr(r.longitude,r.latitude)) for r in openh.itertuples()]
D=np.array([[g.distance(pt) for g in geoms] for pt in pts])
assert len(csv)==15 and set(csv.county_fips)==set(azpop.GEOID.astype(str).str.zfill(5))
for j,(_,r) in enumerate(azpop.iterrows()):
 row=csv[csv.county_fips.eq(str(int(r.GEOID)).zfill(5))].iloc[0]
 for km in (10,20):
  ids=np.where(D[:,j] <= km*1000+1e-7)[0]
  beds=openh.iloc[ids].beds.sum(skipna=True)
  assert row[f'open_facilities_{km}km']==len(ids), (r.GEOID,km,row[f'open_facilities_{km}km'],len(ids))
  assert row[f'recorded_beds_{km}km']==beds
  assert row.population_2024==r.population_2024
  assert row[f'facilities_missing_beds_{km}km']==openh.iloc[ids].beds.isna().sum()
# statewide dedup and account reconciliation
for km,apps,uniquebeds,accountbeds in [(20,179,15307,17934),(10,155,15307,16611)]:
 ids=np.where((D<=km*1000+1e-7).any(axis=1))[0]
 acc_i=np.where(D<=km*1000+1e-7)[0]
 assert len(ids)==135 and len(acc_i)==apps
 assert openh.iloc[ids].beds.sum()==uniquebeds
 assert openh.iloc[acc_i].beds.sum()==accountbeds
# verify original projections and in county AZ point match
azi=np.where(openh.state.eq('AZ').values)[0]
assert len(azi)==135 and np.all((D[azi,:] < 1e-4).any(axis=1))
# direct rate sum and denominator output consistency
for km,expected in [(20,30.8872),(10,25.310757)]:
 got=rec[(rec.distance_km==km)&(rec.metric=='Sum of county bed rates')].value.iloc[0]
 assert abs(got-expected)<1e-5,(km,got)
print('PASS: all source-to-CSV county counts, reported bed sums, missing-bed counts, populations; statewide 10/20km account and dedup totals; geometries and spatial assignment')
print('files',[(f,(w/f).stat().st_size) for f in ['county_service_accounts.csv','statewide_reconciliation.csv','validation.md']])