import os,json,pandas as pd,numpy as np
from pathlib import Path
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
b=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(b/'hospitals.csv'); p=pd.read_csv(b/'county_population.csv'); gj=json.loads((b/'counties.geojson').read_text())
tr=Transformer.from_crs(4326,32612,always_xy=True).transform
features={f['properties']['GEOID']:f for f in gj['features']}
az=p[p.state_name.eq('Arizona')].copy(); geoms={f'0{int(r.GEOID):04d}':transform(tr,shape(features[f'0{int(r.GEOID):04d}']['geometry'])) for _,r in az.iterrows()}
openh=h[h.status.eq('OPEN')].copy(); pts=[]
for r in openh.itertuples(): pts.append(Point(*tr(r.longitude,r.latitude)))
# distances across county polygons
D=np.array([[g.distance(pt) for g in geoms.values()] for pt in pts])
# clarify Arizona facility geography / state data relation
azmask=openh.state.eq('AZ').to_numpy(); inside= (D[azmask,:] < 1e-5).any(axis=1)
print('AZ open facilities in/near AZ county geometries: n',azmask.sum(),'inside any',inside.sum(),'within 20km any', (D[azmask,:].min(axis=1)<=20000).sum(),'outside all 20km',int((D[azmask,:].min(axis=1)>20000).sum()))
# Compare facility's stated county name to polygon containment for AZ records
azidx=np.where(azmask)[0]
lookup={str(x).strip().casefold():int(y) for x,y in zip(az.county_name,az.GEOID)}
wrong=[]; statecounty=[]
for i in azidx:
 r=openh.iloc[i]; stated=str(r.county).strip().casefold()
 if stated in lookup:
  ci=list(geoms).index(f'{lookup[stated]:05d}') if f'{lookup[stated]:05d}' in geoms else None
  # our geoid formatter for Arizona values like 4001 -> 04001
  if ci is not None and D[i,ci]>1: wrong.append((r.hospital_id,r.county,D[i,ci]/1000))
print('AZ state-county mismatch point to stated county poly >1m',len(wrong),wrong[:5])
# calc union sets
for km in (20,10):
 idx, jdx=np.where(D<=km*1000+1e-7)
 idset=sorted(set(idx)); unique=openh.iloc[idset]
 account_bed=np.nansum(openh.iloc[idx].beds.values) # duplicates intentionally
 valid=unique[unique.beds.notna()&np.isfinite(unique.beds)&unique.beds.ge(0)]
 azu=unique[unique.state.eq('AZ')]; azvalid=azu[azu.beds.notna()&azu.beds.ge(0)]
 out=unique[~unique.state.eq('AZ')]; outv=out[out.beds.notna()&out.beds.ge(0)]
 print(km,'accounts',len(idx),'unique',len(idset),'repeat',len(idx)-len(idset),'sum account beds',account_bed,
       'unique beds',valid.beds.sum(),'unique missing',unique.beds.isna().sum(),
       'az loc fac,beds,missing',len(azu),azvalid.beds.sum(),azu.beds.isna().sum(),
       'nonaz fac beds',len(out),outv.beds.sum())
 print('county support 0',list(geoms.keys())[np.where(D.min(axis=0)>km*1000)[0]])
# sensitivity differences
c=pd.read_csv(w/'county_service_accounts.csv')
print('county rate delta stats',c.beds_per_1000_change_20km_vs_10km.min(),c.beds_per_1000_change_20km_vs_10km.max(),c.beds_per_1000_change_20km_vs_10km.mean())
print('highest 20km rates')
print(c.nlargest(4,'beds_per_1000_20km')[['county_name','beds_per_1000_20km','beds_per_1000_10km']].to_string(index=False))
print('lowest positive')
print(c[c.open_facilities_20km>0].nsmallest(4,'beds_per_1000_20km')[['county_name','beds_per_1000_20km','beds_per_1000_10km']].to_string(index=False))