import os, pathlib, pandas as pd, json, numpy as np
from shapely.geometry import shape, Point
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
h=pd.read_csv(D/'hospitals.csv'); pop=pd.read_csv(D/'county_population.csv')
features=json.loads((D/'counties.geojson').read_text())['features']
polys={f['properties']['GEOID']:shape(f['geometry']) for f in features}
# Select only Arizona county populations using stable state FIPS and state name.
azpop=pop[(pop.state_fips==4)&(pop.state_name=='Arizona')].copy()
azpop['GEOID']=azpop.GEOID.astype(str).str.zfill(5)
assert len(azpop)==15 and azpop.GEOID.is_unique and (azpop.population_2024>0).all()
# Arizona facility points assigned once to county polygon using same supplied geographic layer.
az=h[h.state.eq('AZ')].copy()
assert az.hospital_id.is_unique and az[['latitude','longitude']].notna().all().all()
assigned=[]
for r in az.itertuples():
    point=Point(r.longitude,r.latitude)
    hits=[gid for gid,g in polys.items() if gid.startswith('04') and g.contains(point)]
    if not hits:
        hits=[gid for gid,g in polys.items() if gid.startswith('04') and g.covers(point)]
    if len(hits)!=1: raise AssertionError(f'facility {r.hospital_id}: {hits}')
    assigned.append(hits[0])
az['assigned_geoid']=assigned
az['reported_geoid']=az.county_fips.astype(int).astype(str).str.zfill(5)
az['county_code_mismatch']=az.assigned_geoid.ne(az.reported_geoid)
# eligibility: facility status exactly OPEN and non-null reported bed count; preserve nulls as unknown, not zero.
open_=az[az.status.eq('OPEN')].copy()
assert len(open_)==135 and open_.hospital_id.is_unique
known=open_.beds.dropna()
assert (known>=0).all() and np.equal(known.to_numpy(), np.floor(known.to_numpy())).all()
# Summaries of all OPEN facility records, preserving missing bed counts separately.
agg=open_.groupby('assigned_geoid').agg(
    open_facility_records=('hospital_id','size'),
    facilities_with_reported_beds=('beds','count'),
    recorded_beds=('beds','sum'),
    open_facilities_missing_beds=('beds',lambda s:int(s.isna().sum()))
).reset_index()
mismatches=az.groupby('assigned_geoid').county_code_mismatch.sum().rename('facility_county_code_mismatches').reset_index()
closed=az[az.status.eq('CLOSED')].groupby('assigned_geoid').size().rename('closed_facility_records_excluded').reset_index()
out=azpop.merge(agg,left_on='GEOID',right_on='assigned_geoid',how='left',validate='one_to_one')
out=out.merge(mismatches,left_on='GEOID',right_on='assigned_geoid',how='left',suffixes=('','_mismatch'),validate='one_to_one')
out=out.merge(closed,left_on='GEOID',right_on='assigned_geoid',how='left',suffixes=('','_closed'),validate='one_to_one')
# discard only join helper fields. Missing counts become zero, because the supplied facility inventory has no matched rows there.
for c in ['open_facility_records','facilities_with_reported_beds','recorded_beds','open_facilities_missing_beds','facility_county_code_mismatches','closed_facility_records_excluded']:
    out[c]=out[c].fillna(0)
    assert (out[c]>=0).all()
out['rate_beds_per_1000_residents']=out.recorded_beds/out.population_2024*1000
out['rank_desc']=out.rate_beds_per_1000_residents.rank(method='min',ascending=False).astype(int)
# Final human-readable deliverable, comparison ordered highest to lowest rate.
cols=['GEOID','county_name','population_2024','recorded_beds','rate_beds_per_1000_residents','rank_desc','open_facility_records','facilities_with_reported_beds','open_facilities_missing_beds','closed_facility_records_excluded','facility_county_code_mismatches']
result=out[cols].rename(columns={'GEOID':'county_fips','county_name':'county','rank_desc':'rank_beds_per_1000_desc'}).sort_values(['rank_beds_per_1000_desc','county_fips'])
result['recorded_beds']=result.recorded_beds.astype(int)
for c in ['population_2024','rank_beds_per_1000_desc','open_facility_records','facilities_with_reported_beds','open_facilities_missing_beds','closed_facility_records_excluded','facility_county_code_mismatches']:
    result[c]=result[c].astype(int)
result['rate_beds_per_1000_residents']=result.rate_beds_per_1000_residents.round(6)
result.to_csv(W/'county_bed_rates.csv',index=False)
# Validation gates: conservation, population join, arithmetic spot-checks, statewide pooled rate.
assert len(result)==15 and result.county_fips.is_unique and result.population_2024.sum()==7582384
assert result.recorded_beds.sum()==int(known.sum())==15307
assert int(result.open_facility_records.sum())==135
assert int(result.facilities_with_reported_beds.sum())==101
assert int(result.open_facilities_missing_beds.sum())==34
assert int(result.closed_facility_records_excluded.sum())==9
# Independent recalculation of selected rows and pooled summary.
for geoid in ['04019','04013','04021','04011']:
    row=result.loc[result.county_fips.eq(geoid)].iloc[0]
    expected=row.recorded_beds/row.population_2024*1000
    assert abs(row.rate_beds_per_1000_residents-expected)<0.00000051
pooled=int(result.recorded_beds.sum())/int(result.population_2024.sum())*1000
assert abs(pooled-2.0187582164)<1e-9
# County-code conflict count and details.
conflicts=az[az.county_code_mismatch]
assert len(conflicts)==2
# Write work record.
state={
 'objective':'Compare recorded hospital bed counts relative to resident population across Arizona counties; deliver county_bed_rates.csv and methods.md.',
 'definitions':{'numerator':'Sum of non-missing beds for Arizona facility records with status exactly OPEN, all supplied facility types; source bed concept is unspecified and is labeled recorded beds.','denominator':'Supplied 2024 county population for Arizona (state FIPS 04), population_2024; county geography via five-character GEOID.','indicator':'recorded_beds / population_2024 * 1000; administrative county inventory rate, not an access or adequacy measure.'},
 'method':'Filter state AZ, spatially assign each point exactly once to supplied Arizona county polygons, aggregate OPEN facility records and non-missing bed values; join population by GEOID; compute beds per 1,000 residents; rank descending.',
 'inputs':[{'path':'input/hospitals.csv','date':'not stated','units':'beds field as supplied; facility records','provenance':'supplied input; source column mostly identifies AZDHS ALS database URL, no data dictionary provided'}, {'path':'input/county_population.csv','date':'2024 population per column name','units':'persons','provenance':'supplied input'}, {'path':'input/counties.geojson','date':'not stated','units':'county polygons; GeoJSON coordinate geometry','provenance':'supplied input'}],
 'verified_evidence':{'Arizona_counties':15,'Arizona_facility_rows':len(az),'facility_ids_unique':bool(az.hospital_id.is_unique),'open_records':len(open_),'open_records_with_reported_beds':int(open_.beds.notna().sum()),'open_records_missing_beds':int(open_.beds.isna().sum()),'open_recorded_beds_sum':int(known.sum()),'closed_records_excluded':int(az.status.eq('CLOSED').sum()),'reported_county_vs_point_polygon_mismatches':len(conflicts),'county_polygon_assignment_unmatched_or_ambiguous':0,'total_2024_population':int(result.population_2024.sum()),'pooled_beds_per_1000':pooled},
 'artifacts':['Workspace/county_bed_rates.csv','Workspace/methods.md'],
 'completed_operations':['Inspected schemas, nulls and categories.','Validated Arizona population rows and positive denominators.','Checked Arizona hospital IDs, coordinates, bed values and county assignment.','Aggregated OPEN facilities and retained missing-bed counts separately.','Joined by county GEOID, calculated rates and ranks.','Validated bed-total conservation, facility counts, population total, spot rates and pooled rate.'],
 'assumptions_and_limits':['Status timing and operational bed definition are not supplied; OPEN is only the supplied status label.','All open facility types included, not just general acute care.','County point location is used to assign county; two records disagree with their table county_fips, flagged in output.','Beds missing for open facilities are excluded from recorded bed totals, not imputed to zero.','County-boundary rates omit cross-county use and facilities outside Arizona; they are not potential-access or adequacy estimates.'],
 'validation_gates':{'county_count_and_join_cardinality':'passed: 15 unique Arizona GEOIDs; one-to-one population join','bed_conservation':'passed: 15,307 known beds = sum of eligible input rows','facility_counts':'passed: 135 open; 101 with beds, 34 missing; 9 closed excluded','spatial_assignment':'passed: every Arizona point matched exactly one Arizona county polygon; two county-code disagreements flagged','arithmetic':'passed: selected county rates recalculated and pooled regional rate computed from summed beds / summed population'},
 'next_action':'Deliver CSV and methods note; interpretation remains descriptive due to source limitations.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
# concise QA confirmation
print('wrote',W/'county_bed_rates.csv','and',W/'skill_task_state.json')
print(result.head(3).to_string(index=False))
print('pooled',pooled,'conflicts',conflicts[['hospital_id','county','reported_geoid','assigned_geoid','beds']].to_dict('records'))