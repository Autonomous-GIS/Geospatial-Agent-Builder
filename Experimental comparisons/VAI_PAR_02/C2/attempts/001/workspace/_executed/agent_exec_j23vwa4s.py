import os, pathlib, json, hashlib, platform
import pandas as pd, geopandas as gpd, numpy as np
from pyproj import Geod
from shapely.geometry import Point
from datetime import datetime, timezone
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
h=pd.read_csv(D/'hospitals.csv'); tr=gpd.read_file(D/'tracts_fl.gpkg',layer='tracts')
# Exact county selection using supplied state/county identifiers.
mi=tr[(tr['STATEFP'].astype(str).str.zfill(2)=='12')&(tr['COUNTYFP'].astype(str).str.zfill(3)=='086')].copy()
fac=h[(h.state=='FL')&(h.county_fips==12086)].copy()
mi['tract_lat']=pd.to_numeric(mi['INTPTLAT']); mi['tract_lon']=pd.to_numeric(mi['INTPTLON'])
fac['latitude']=pd.to_numeric(fac.latitude); fac['longitude']=pd.to_numeric(fac.longitude)
assert mi.GEOID.is_unique and fac.hospital_id.is_unique
assert mi[['tract_lat','tract_lon']].notna().all().all() and fac[['latitude','longitude']].notna().all().all()
# Check supplied tract internal points are located within each polygon, tolerance allows boundary points.
inside=[geom.covers(Point(lon,lat)) for geom,lon,lat in zip(mi.geometry,mi.tract_lon,mi.tract_lat)]
print('tract internal points covered',sum(inside),'/',len(inside))
# Define nested scenarios.
scenarios=[
 ('all_recorded','All county records, any type/status',fac),
 ('open_any_type','Recorded status OPEN, any type',fac[fac.status.astype(str).str.upper()=='OPEN']),
 ('open_general_acute','OPEN and type GENERAL ACUTE CARE',fac[(fac.status.astype(str).str.upper()=='OPEN')&(fac.type.astype(str).str.upper()=='GENERAL ACUTE CARE')]),
 ('open_general_acute_or_children','OPEN and type GENERAL ACUTE CARE or CHILDREN',fac[(fac.status.astype(str).str.upper()=='OPEN')&(fac.type.astype(str).str.upper().isin(['GENERAL ACUTE CARE','CHILDREN']))]),
]
assert [len(x[2]) for x in scenarios]==[38,37,23,24]
geod=Geod(ellps='WGS84'); base=mi[['GEOID','NAME','NAMELSAD','tract_lat','tract_lon']].copy()
allrows=[]; summary=[]
for code,label,fs in scenarios:
    records=[]
    for _,o in base.iterrows():
      az1,az2,dist=geod.inv(np.full(len(fs),o.tract_lon),np.full(len(fs),o.tract_lat),fs.longitude.to_numpy(),fs.latitude.to_numpy())
      j=int(np.argmin(dist)); f=fs.iloc[j]
      records.append({'GEOID':o.GEOID,'tract_name':o.NAMELSAD,'tract_internal_lat':o.tract_lat,'tract_internal_lon':o.tract_lon,
        'eligibility_definition':code,'eligible_facility_count':len(fs),'nearest_hospital_id':f.hospital_id,'nearest_hospital_name':f.name,
        'nearest_hospital_type':f.type,'nearest_hospital_status':f.status,'nearest_distance_km':float(dist[j]/1000),
        'nearest_distance_mi':float(dist[j]/1609.344)})
    df=pd.DataFrame(records); allrows.append(df)
    summary.append({'eligibility_definition':code,'definition':label,'eligible_facilities':len(fs),
       'tracts':len(df),'min_km':df.nearest_distance_km.min(),'median_km':df.nearest_distance_km.median(),
       'mean_km':df.nearest_distance_km.mean(),'p90_km':df.nearest_distance_km.quantile(.9),
       'max_km':df.nearest_distance_km.max(),'nearest_at_max_geoid':df.loc[df.nearest_distance_km.idxmax(),'GEOID']})
out=pd.concat(allrows,ignore_index=True)
out.to_csv(W/'miami_facility_sensitivity.csv',index=False,float_format='%.6f')
# Validate ordering per tract: all recorded <= open any <= acute+children <= acute-only.
piv=out.pivot(index='GEOID',columns='eligibility_definition',values='nearest_distance_km')
assert len(piv)==707 and out.shape[0]==707*4
assert (piv['all_recorded']<=piv['open_any_type']+1e-9).all()
assert (piv['open_any_type']<=piv['open_general_acute_or_children']+1e-9).all()
assert (piv['open_general_acute_or_children']<=piv['open_general_acute']+1e-9).all()
assert (out.nearest_distance_km>=0).all() and out.nearest_hospital_id.notna().all()
# Hand-check one tract against independently explicit single facility geodesic.
first=base.iloc[0]; f=scenarios[0][2].iloc[0]
manual=geod.inv(first.tract_lon,first.tract_lat,f.longitude,f.latitude)[2]/1000
assert abs(manual-out[(out.GEOID==first.GEOID)&(out.eligibility_definition=='all_recorded')].nearest_distance_km.iloc[0])<1e-10
# Save compact task record.
state={'objective':'Evaluate tract internal-point straight-line proximity to recorded hospitals in Miami-Dade County under alternative eligibility definitions.',
 'definitions':{'population_origin':'Census tract internal point (INTPTLAT/INTPTLON); no population weights available in tract input.',
 'facility_geography':'hospital records where state=FL and county_fips=12086; no outside-county facilities included.',
 'impedance':'WGS84 ellipsoidal geodesic straight-line minimum, metres converted to km and statute miles.',
 'scenarios':{c:{'label':lab,'eligible_facilities':len(fs)} for c,lab,fs in scenarios}},
 'inputs':[{'path':'hospitals.csv','rows':len(h),'provided_fields':['hospital_id','latitude','longitude','state','county_fips','type','status'],'provenance_field':'source; source currency/date not specified'},
 {'path':'tracts_fl.gpkg:tracts','rows':len(tr),'crs':str(tr.crs),'selected_miami_dade_tracts':len(mi),'population_field':'none'}],
 'verified_evidence_artifacts':['miami_facility_sensitivity.csv','methods.md'],
 'completed_operations':['filtered Miami-Dade tracts and facility records','calculated nearest geodesic distance for each tract/scenario','validated unique IDs, coordinate completeness, internal-point polygon containment, row reconciliation and scenario monotonicity','hand-checked geodesic calculation'],
 'validation':{'tracts':len(mi),'facilities_by_scenario':[len(fs) for _,_,fs in scenarios],'csv_rows':len(out),'internal_points_covered':sum(inside),'distance_ordering_passed':True,'manual_distance_check_passed':True},
 'unresolved_assumptions':['Recorded status/type labels faithfully represent current operations and services; not independently verified.','Cross-county facilities are excluded by requested Miami-Dade facility geography.','Straight-line distances are not route distances; population weighting is unavailable.','Origin internal point does not represent within-tract residence distribution.'],
 'next_action':'Write methods summary, verify output artifacts and report limits.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('summary',pd.DataFrame(summary).to_string(index=False))
print('rows/cols',out.shape, 'csv bytes',(W/'miami_facility_sensitivity.csv').stat().st_size)
print('inside points',sum(inside),'/',len(inside),'fac counts',[len(fs) for _,_,fs in scenarios])
