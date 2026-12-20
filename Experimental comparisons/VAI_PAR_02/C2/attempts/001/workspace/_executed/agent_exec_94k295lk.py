import os,pathlib,pandas as pd,numpy as np
from pyproj import Geod
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(D/'hospitals.csv'); tr=pd.read_csv(D/'tracts_fl.gpkg', layer='tracts') if False else None
import geopandas as gpd
tr=gpd.read_file(D/'tracts_fl.gpkg',layer='tracts')
mi=tr[(tr.STATEFP.astype(str).str.zfill(2)=='12')&(tr.COUNTYFP.astype(str).str.zfill(3)=='086')].copy()
fac=h[(h.state=='FL')&(h.county_fips==12086)].copy()
mi['tract_lat']=pd.to_numeric(mi.INTPTLAT); mi['tract_lon']=pd.to_numeric(mi.INTPTLON)
scenarios=[('all_recorded',fac),('open_any_type',fac[fac.status.astype(str).str.upper()=='OPEN']),('open_general_acute',fac[(fac.status.astype(str).str.upper()=='OPEN')&(fac.type.astype(str).str.upper()=='GENERAL ACUTE CARE')]),('open_general_acute_or_children',fac[(fac.status.astype(str).str.upper()=='OPEN')&(fac.type.astype(str).str.upper().isin(['GENERAL ACUTE CARE','CHILDREN']))])]
assert [len(f) for _,f in scenarios]==[38,37,23,24]
geod=Geod(ellps='WGS84'); rows=[]
for _,o in mi.iterrows():
  for scenario,fs in scenarios:
    _,_,d=geod.inv(np.full(len(fs),o.tract_lon),np.full(len(fs),o.tract_lat),fs.longitude.to_numpy(),fs.latitude.to_numpy())
    j=int(np.argmin(d)); f=fs.iloc[j]
    rows.append({'GEOID':o.GEOID,'tract_name':o.NAMELSAD,'tract_internal_lat':o.tract_lat,'tract_internal_lon':o.tract_lon,'eligibility_definition':scenario,'eligible_facility_count':len(fs),'nearest_hospital_id':f.hospital_id,'nearest_hospital_name':f.name,'nearest_hospital_type':f.type,'nearest_hospital_status':f.status,'nearest_distance_km':d[j]/1000,'nearest_distance_mi':d[j]/1609.344})
out=pd.DataFrame(rows)
out.to_csv(W/'miami_facility_sensitivity.csv',index=False,float_format='%.9f')
# Independent exhaustive validation: re-evaluate min cost and destination for every output row from raw inputs.
checks=[]
for r in out.itertuples(index=False):
 fs=dict(scenarios)[r.eligibility_definition]
 _,_,d=geod.inv(np.full(len(fs),r.tract_internal_lon),np.full(len(fs),r.tract_internal_lat),fs.longitude.to_numpy(),fs.latitude.to_numpy())
 j=int(np.argmin(d)); f=fs.iloc[j]
 checks.append((abs(float(r.nearest_distance_km)-d[j]/1000),r.nearest_hospital_id==f.hospital_id,abs(float(r.nearest_distance_mi)-d[j]/1609.344)))
assert max(c[0] for c in checks)<5.1e-10 and max(c[2] for c in checks)<5.1e-10 and all(c[1] for c in checks)
p=out.pivot(index='GEOID',columns='eligibility_definition',values='nearest_distance_km')
assert len(mi)==707 and out.shape==(2828,12) and out.GEOID.nunique()==707
assert (p.all_recorded<=p.open_any_type+1e-12).all()
assert (p.open_any_type<=p.open_general_acute_or_children+1e-12).all()
assert (p.open_general_acute_or_children<=p.open_general_acute+1e-12).all()
print('output rows',len(out),'cols',len(out.columns),'exhaustive closest-id checks',sum(c[1] for c in checks),'/',len(checks))
print('max distance numerical delta km',max(c[0] for c in checks),'max miles delta',max(c[2] for c in checks))
print('summary')
print(out.groupby('eligibility_definition').nearest_distance_km.agg(['min','median','mean',lambda s:s.quantile(.9),'max']).round(3).to_string())