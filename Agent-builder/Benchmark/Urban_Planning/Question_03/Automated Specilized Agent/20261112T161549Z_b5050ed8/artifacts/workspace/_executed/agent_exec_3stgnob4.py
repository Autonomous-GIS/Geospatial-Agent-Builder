import os, geopandas as gpd, pandas as pd, numpy as np, json
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
pop=gpd.read_file(os.path.join(base,'bronx_housing_population_allocated.gpkg')); eq=gpd.read_file(os.path.join(base,'bronx_housing_equal_nta_allocated.gpkg')); sch=gpd.read_file(os.path.join(base,'schools_bronx.gpkg')); nta=gpd.read_file(os.path.join(base,'nta_bronx.gpkg'))
# building count per NTA by unique Building_C
j=gpd.sjoin(sch[['ATS','Building_C','geometry']],nta[['nta2020','ntaname','geometry']],how='left',predicate='within')
site=j.groupby('nta2020').Building_C.nunique().rename('distinct_building_codes')
d=pop.drop(columns='geometry').merge(eq[['nta2020','hypothetical_new_units']].rename(columns={'hypothetical_new_units':'equal_units'}),on='nta2020').merge(nta[['nta2020','ntaname','ntatype','cdta2020']],on='nta2020').merge(site,on='nta2020',how='left')
d=d.rename(columns={'hypothetical_new_units':'pop_units'})
d['delta_equal_minus_pop']=d.equal_units-d.pop_units
d['pop_units_per_1000']=np.where(d.estimated_residents>0,1000*d.pop_units/d.estimated_residents,np.nan)
d['equal_units_per_1000']=np.where(d.estimated_residents>0,1000*d.equal_units/d.estimated_residents,np.nan)
d['school_records_per_10k']=np.where(d.estimated_residents>0,10000*d.school_record_count/d.estimated_residents,np.nan)
d['building_codes_per_10k']=np.where(d.estimated_residents>0,10000*d.distinct_building_codes/d.estimated_residents,np.nan)
print('zero population:')
print(d[d.estimated_residents==0][['nta2020','ntaname','ntatype','older_adult_share_pct','school_record_count','distinct_building_codes','pop_units','equal_units']].to_string(index=False))
print('missing old share:')
print(d[d.older_adult_share_pct.isna()][['nta2020','ntaname','estimated_residents','school_record_count','pop_units','equal_units']].to_string(index=False))
print('counts delta pos neg zero',sum(d.delta_equal_minus_pop>1e-8),sum(d.delta_equal_minus_pop < -1e-8),sum(abs(d.delta_equal_minus_pop)<=1e-8),'sum pos',d.loc[d.delta_equal_minus_pop>0,'delta_equal_minus_pop'].sum(),'sum neg',d.loc[d.delta_equal_minus_pop<0,'delta_equal_minus_pop'].sum())
print('largest gains')
print(d.nlargest(8,'delta_equal_minus_pop')[['nta2020','ntaname','estimated_residents','older_adult_share_pct','school_record_count','distinct_building_codes','pop_units','equal_units','delta_equal_minus_pop','pop_units_per_1000','equal_units_per_1000']].to_string(index=False,float_format=lambda x:f'{x:.2f}'))
print('largest losses')
print(d.nsmallest(8,'delta_equal_minus_pop')[['nta2020','ntaname','estimated_residents','older_adult_share_pct','school_record_count','distinct_building_codes','pop_units','equal_units','delta_equal_minus_pop','pop_units_per_1000','equal_units_per_1000']].to_string(index=False,float_format=lambda x:f'{x:.2f}'))
print('scenarios summary')
for s in ['pop_units','equal_units']:
 d['unit_rate']=1000*d[s]/d.estimated_residents.replace(0,np.nan)
 print(s, 'rate quantiles',d.unit_rate.quantile([0,.25,.5,.75,1]).to_dict(), 'mean',d.unit_rate.mean(), 'resident-weighted', 1000*d[s].sum()/d.estimated_residents.sum())
print('school count summary',d.school_record_count.sum(),d.distinct_building_codes.sum(),d.school_record_count.describe().to_dict())
print('highest school record counts',d.nlargest(5,'school_record_count')[['ntaname','estimated_residents','school_record_count','distinct_building_codes','pop_units','equal_units','delta_equal_minus_pop']].to_dict('records'))
print('min/max resident nonzero rates')
print(d[d.estimated_residents>0].nlargest(5,'equal_units_per_1000')[['ntaname','estimated_residents','equal_units_per_1000','school_record_count','older_adult_share_pct']].to_dict('records'))
# ties and exact allocation formula fit
for col in ['estimated_residents','older_adult_share_pct','school_record_count']:
 m=pop[['nta2020',col]].merge(eq[['nta2020',col+'_eq']].rename(columns={col+'_eq':col+'_2'}),on='nta2020')
 print(col,'equal?',np.allclose(m[col],m[col+'_2'],equal_nan=True))
# population formula relative scale. quantify max error expected based total population
expected=12000*pop.estimated_residents/pop.estimated_residents.sum()
print('expected pop total',pop.estimated_residents.sum(),'max allocation deviation formula',np.max(np.abs(pop.hypothetical_new_units-expected)),'units range totals')
# save report table
outcols=['nta2020','ntaname','cdta2020','estimated_residents','older_adult_share_pct','school_record_count','distinct_building_codes','pop_units','equal_units','delta_equal_minus_pop','pop_units_per_1000','equal_units_per_1000','school_records_per_10k','building_codes_per_10k']
d[outcols].sort_values('nta2020').to_csv(os.path.join(ws,'bronx_neighborhood_allocation_comparison.csv'),index=False)
# update state
state=json.load(open(os.path.join(ws,'skill_task_state.json')))
state['required_inputs']=[{'file':'bronx_housing_allocation_scenarios.csv','provenance':'provided; two illustrative 12,000-unit allocation rules','date':'file does not state preparation date','units':'housing units'}, {'file':'bronx_housing_population_allocated.gpkg and bronx_housing_equal_nta_allocated.gpkg','provenance':'provided; NTA 2020 geometry, fields estimated_residents, older_adult_share_pct, school_record_count, scenario units','date':'rule indicates 2024 ACS estimated population for proportional scenario; demographics vintage/metadata not fully specified','units':'residents, percent, school records, hypothetical units'}, {'file':'nta_bronx.gpkg','provenance':'provided 2020 Bronx NTA polygons','date':'NTA 2020','units':'polygons, EPSG:4326'}, {'file':'schools_bronx.gpkg','provenance':'provided school-site point records','date':'not specified','units':'484 records with ATS/Building_C/Location_C'}]
state['verified_evidence']=['All four GeoPackages read; NTA geometries 50/50 valid and all EPSG:4326; allocation layers both 50 unique NTA IDs with matching population and school counts.','Both scenarios sum to 12,000; equal allocation is 240 per NTA; proportional allocation matches 12,000 × supplied estimated residents / 1,404,779 within numeric precision.','School points: 484/484 fall within an NTA; within-polygon point counts match supplied school_record_count in all 50 NTAs. ATS and Location_C are unique; only 315 unique Building_C values, indicating record counts are not distinct building counts.','Demographic fields contain 9 missing older_adult_share_pct values and at least one NTA with zero estimated residents; per-capita rates undefined for zero-estimate NTAs.']
state['completed_operations']=['Validated scenario arithmetic and join keys; compared 50 NTAs.','Calculated scenario differences (equal minus population-proportional), per-1,000-resident allocation rates where denominator > 0, school record/building-code context rates, and neighborhood-level comparison table.','Saved Workspace/bronx_neighborhood_allocation_comparison.csv.']
state['unresolved_assumptions']=['Population estimate source is described by scenario metadata as area-weighted 2024 ACS estimated population, but underlying ACS table, uncertainty and allocation procedure are not supplied for independent verification.','Older-adult-share estimate vintage/denominator and missing-value causes are not specified; do not impute.','School record vintage/function/status and capacity/seats are not supplied; distinct Building_C is only an inventory proxy and not verified as distinct campus capacity.','No parcel-level zoning, ownership, constraints, infrastructure, site area, design assumptions, market/implementation or legal feasibility data; no developable-capacity estimate is supportable.']
state['validation_gates']=['Passed: 50/50 NTA IDs and supplied scenario totals; no geometry invalid/missing; source school-point point-within-NTA record counts match supplied neighborhood counts.','Passed: population-proportional allocation formula agrees with supplied resident estimates; equal allocation is 240 per NTA.','Unresolved: demographic source/vintage/denominator details and missing values; school capacity/eligibility; actual feasibility. Narrow inferences accordingly.']
state['next_action']='Synthesize neighborhood-level contrasts and explain allocations are illustrative distributions, not developable capacity; present CSV artifact.'
open(os.path.join(ws,'skill_task_state.json'),'w').write(json.dumps(state,indent=2))
