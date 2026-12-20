import os,pathlib,json,pandas as pd, geopandas as gpd,numpy as np
from pyproj import Geod
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(D/'hospitals.csv'); t=gpd.read_file(D/'tracts_fl.gpkg',layer='tracts'); out=pd.read_csv(W/'miami_facility_sensitivity.csv')
mi=t[(t.STATEFP.astype(str).str.zfill(2)=='12')&(t.COUNTYFP.astype(str).str.zfill(3)=='086')]
fac=h[(h.state=='FL')&(h.county_fips==12086)]
scens={'all_recorded':fac,'open_any_type':fac[fac.status.astype(str).str.upper()=='OPEN'],'open_general_acute':fac[(fac.status.astype(str).str.upper()=='OPEN')&(fac.type.astype(str).str.upper()=='GENERAL ACUTE CARE')],'open_general_acute_or_children':fac[(fac.status.astype(str).str.upper()=='OPEN')&(fac.type.astype(str).str.upper().isin(['GENERAL ACUTE CARE','CHILDREN']))]}
geo=Geod(ellps='WGS84'); rec=out.iloc[0]; f=fac[fac.hospital_id==rec.nearest_hospital_id].iloc[0]; manual=geo.inv(rec.tract_internal_lon,rec.tract_internal_lat,f.longitude,f.latitude)[2]/1000
assert abs(manual-rec.nearest_distance_km)<0.00002
assert out.shape==(707*4,12) and out.groupby('eligibility_definition').GEOID.nunique().eq(707).all()
piv=out.pivot(index='GEOID',columns='eligibility_definition',values='nearest_distance_km')
assert (piv.all_recorded<=piv.open_any_type+1e-9).all() and (piv.open_any_type<=piv.open_general_acute_or_children+1e-9).all() and (piv.open_general_acute_or_children<=piv.open_general_acute+1e-9).all()
summary=out.groupby('eligibility_definition').agg(eligible_facilities=('eligible_facility_count','first'),tracts=('GEOID','nunique'),min_km=('nearest_distance_km','min'),median_km=('nearest_distance_km','median'),mean_km=('nearest_distance_km','mean'),p90_km=('nearest_distance_km',lambda s:s.quantile(.9)),max_km=('nearest_distance_km','max')).reindex(['all_recorded','open_any_type','open_general_acute_or_children','open_general_acute'])
print(summary.round(3).to_string())
maxrows={code:out[(out.eligibility_definition==code)&(out.nearest_distance_km==row.max_km)].GEOID.iloc[0] for code,row in summary.iterrows()}
labels={'all_recorded':'All county hospital records, any type or status','open_any_type':'Recorded status OPEN, any type','open_general_acute_or_children':'OPEN, type GENERAL ACUTE CARE or CHILDREN','open_general_acute':'OPEN, type GENERAL ACUTE CARE'}
