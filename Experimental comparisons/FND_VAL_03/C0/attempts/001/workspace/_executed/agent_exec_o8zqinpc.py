import os,json,pandas as pd,numpy as np
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
base=os.environ['AGENT_DATA_DIR'];out=os.environ['AGENT_WORKSPACE'];
h=pd.read_csv(base+'/hospitals.csv');pop=pd.read_csv(base+'/county_population.csv',dtype={'GEOID':str});gj=json.load(open(base+'/counties.geojson'))
tr=Transformer.from_crs('EPSG:4326','EPSG:26949',always_xy=True).transform
counties={str(f['properties'].get('GEOID',f.get('id',''))).zfill(5):transform(tr,shape(f['geometry'])) for f in gj['features'] if str(f['properties'].get('GEOID',f.get('id',''))).zfill(5).startswith('04')}
azpop=pop[pop.GEOID.str.startswith('04')].copy();azpop['county_fips']=azpop.GEOID.str[-3:]
az=h[h.state.astype(str).str.upper().eq('AZ')].copy();az['beds']=pd.to_numeric(az.beds,errors='coerce');azop=az[az.status.astype(str).str.upper().eq('OPEN')].copy();azop['point']=[transform(tr,Point(float(x),float(y))) for x,y in zip(azop.longitude,azop.latitude)]
D={}
for _,r in azop.iterrows():
 D[r.hospital_id]={f: r.point.distance(g.boundary) for f,g in counties.items()}
rows={r.hospital_id:r for _,r in azop.iterrows()}; population=int(azpop.population_2024.sum())
service=[]
for _,pr in azpop.sort_values('county_name').iterrows():
 f=pr.county_fips; rec={'county_fips':f,'county_name':pr.county_name,'population_2024':int(pr.population_2024)}
 for km in [20,10]:
  ids=sorted(hid for hid,dd in D.items() if dd[f]<=km*1000)
  sub=[rows[i] for i in ids];known=sum(pd.notna(r.beds) for r in sub);beds=sum(float(r.beds) for r in sub if pd.notna(r.beds))
  rec.update({f'open_facilities_{km}km':len(ids),f'bed_known_facilities_{km}km':known,f'bed_missing_facilities_{km}km':len(ids)-known,f'known_beds_{km}km':beds,f'known_beds_per_1000_{km}km':beds/int(pr.population_2024)*1000,f'hospital_ids_{km}km':';'.join(map(str,ids))})
 service.append(rec)
sdf=pd.DataFrame(service);sdf.to_csv(out+'/county_service_accounts.csv',index=False,float_format='%.6f')
recs=[]
for km in [10,20]:
 assignments=[(hid,f) for hid,dd in D.items() for f,d in dd.items() if d<=km*1000]
 ids=sorted(set(hid for hid,f in assignments));arows=[rows[hid] for hid,f in assignments];urows=[rows[i] for i in ids]
 bsum=sum(float(r.beds) for r in arows if pd.notna(r.beds));ub=sum(float(r.beds) for r in urows if pd.notna(r.beds))
 recs.append({'scope':f'county_boundary_band_{km}km','distance_km':km,'county_assignment_facility_count':len(assignments),'unique_open_facilities_in_union':len(ids),'duplicate_assignments_excess':len(assignments)-len(ids),'unique_open_facilities_not_in_any_county_band':len(azop)-len(ids),'county_assignment_known_beds_sum':bsum,'unique_union_known_beds':ub,'county_assignment_bed_missing_facility_assignments':sum(pd.isna(r.beds) for r in arows),'unique_union_bed_missing_facilities':sum(pd.isna(r.beds) for r in urows),'sum_county_account_beds_per_1000_state_population':bsum/population*1000,'deduplicated_union_beds_per_1000_state_population':ub/population*1000,'county_population_denominator_sum':population,'all_AZ_open_facilities':len(azop),'all_AZ_open_known_beds':float(azop.beds.sum()),'all_AZ_open_bed_missing_facilities':int(azop.beds.isna().sum()),'all_AZ_open_known_beds_per_1000_state_population':azop.beds.sum()/population*1000})
recs.append({'scope':'all_AZ_open_facilities_reference','distance_km':np.nan,'county_assignment_facility_count':np.nan,'unique_open_facilities_in_union':len(azop),'duplicate_assignments_excess':0,'unique_open_facilities_not_in_any_county_band':0,'county_assignment_known_beds_sum':np.nan,'unique_union_known_beds':float(azop.beds.sum()),'county_assignment_bed_missing_facility_assignments':np.nan,'unique_union_bed_missing_facilities':int(azop.beds.isna().sum()),'sum_county_account_beds_per_1000_state_population':np.nan,'deduplicated_union_beds_per_1000_state_population':azop.beds.sum()/population*1000,'county_population_denominator_sum':population,'all_AZ_open_facilities':len(azop),'all_AZ_open_known_beds':float(azop.beds.sum()),'all_AZ_open_bed_missing_facilities':int(azop.beds.isna().sum()),'all_AZ_open_known_beds_per_1000_state_population':azop.beds.sum()/population*1000})
rdf=pd.DataFrame(recs);rdf.to_csv(out+'/statewide_reconciliation.csv',index=False,float_format='%.6f')
print('population',population);print(sdf.drop(columns=[c for c in sdf if c.startswith('hospital_ids')]).to_string(index=False));print('\n',rdf.to_string(index=False))