import os,pathlib,pandas as pd,json
from shapely.geometry import shape,Point
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); pop=pd.read_csv(D/'county_population.csv')
features=json.loads((D/'counties.geojson').read_text())['features']; polys={f['properties']['GEOID']:shape(f['geometry']) for f in features}; names={f['properties']['GEOID']:f['properties']['NAME'] for f in features}
azpop=pop[(pop.state_fips==4)&(pop.state_name=='Arizona')].copy(); az=h[h.state.eq('AZ')].copy()
assigned=[]
for r in az.itertuples():
 pt=Point(r.longitude,r.latitude)
 hits=[gid for gid,g in polys.items() if gid.startswith('04') and g.contains(pt)]
 if not hits:
  hits=[gid for gid,g in polys.items() if gid.startswith('04') and g.covers(pt)]
 if len(hits)!=1: raise ValueError((r.hospital_id,hits))
 assigned.append(hits[0])
az['assigned_geoid']=assigned
open_=az[az.status.eq('OPEN')].copy()
agg=open_.groupby('assigned_geoid').agg(open_facility_records=('hospital_id','size'),facilities_with_reported_beds=('beds','count'),recorded_beds=('beds','sum')).reset_index()
miss=open_.assign(missing=open_.beds.isna()).groupby('assigned_geoid').missing.sum().rename('open_facilities_missing_beds').reset_index()
out=azpop.assign(GEOID=azpop.GEOID.astype(str).str.zfill(5)).merge(agg,left_on='GEOID',right_on='assigned_geoid',how='left',validate='one_to_one').merge(miss,left_on='GEOID',right_on='assigned_geoid',how='left',suffixes=('','_m'),validate='one_to_one')
# remove duplicate join columns; fill counts for no facilities
for c in ['open_facility_records','facilities_with_reported_beds','recorded_beds','open_facilities_missing_beds']:
 out[c]=out[c].fillna(0)
out['beds_per_1000_residents']=out.recorded_beds/out.population_2024*1000
out['county_name']=out.county_name.str.replace(' County','',regex=False)
out['rate_rank_desc']=out.beds_per_1000_residents.rank(method='min',ascending=False).astype(int)
print(out[['GEOID','county_name','population_2024','recorded_beds','beds_per_1000_residents','open_facility_records','facilities_with_reported_beds','open_facilities_missing_beds','rate_rank_desc']].sort_values('rate_rank_desc').to_string(index=False))
print('state pop',out.population_2024.sum(),'beds',out.recorded_beds.sum(),'pool rate',out.recorded_beds.sum()/out.population_2024.sum()*1000)
print('counts facilities',len(az),len(open_),int(open_.beds.notna().sum()),int(open_.beds.isna().sum()),'beds sum',open_.beds.sum())
