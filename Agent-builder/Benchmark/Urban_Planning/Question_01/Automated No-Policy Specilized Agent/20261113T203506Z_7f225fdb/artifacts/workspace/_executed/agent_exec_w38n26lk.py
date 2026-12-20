import os, json, geopandas as gpd, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
paths={ 'pop':os.path.join(D,'bronx_housing_population_allocated.gpkg'), 'equal':os.path.join(D,'bronx_housing_equal_nta_allocated.gpkg'), 'nta':os.path.join(D,'nta_bronx.gpkg')}
pop=gpd.read_file(paths['pop']); eq=gpd.read_file(paths['equal']); nta=gpd.read_file(paths['nta'])
# validate join identifiers and names
base=nta[['nta2020','ntaname']]
print('counts',len(pop),len(eq),len(nta),'unique',pop.nta2020.nunique(),eq.nta2020.nunique(),nta.nta2020.nunique())
print('sets_equal',set(pop.nta2020)==set(eq.nta2020)==set(nta.nta2020))
for name, g in [('pop',pop),('equal',eq)]:
 print('\n',name,'total units',g.hypothetical_new_units.sum(),'n null',g[['estimated_residents','hypothetical_new_units']].isna().sum().to_dict(),'alloc vals',g.allocation_rule.unique())
 x=g.merge(base,on='nta2020',validate='one_to_one')
 x['share_pct']=x.hypothetical_new_units/12000*100
 print('top:')
 print(x.nlargest(5,'hypothetical_new_units')[['nta2020','ntaname','estimated_residents','hypothetical_new_units','share_pct']].to_string(index=False))
 print('bottom:')
 print(x.nsmallest(5,'hypothetical_new_units')[['nta2020','ntaname','estimated_residents','hypothetical_new_units','share_pct']].to_string(index=False))
 print('unique allocation counts', x.hypothetical_new_units.nunique())
print('population total',pop.estimated_residents.sum(), 'range',pop.estimated_residents.min(),pop.estimated_residents.max())
# compare factors and consistency
print('population vs equal resident values equal?', np.allclose(pop.sort_values('nta2020').estimated_residents,eq.sort_values('nta2020').estimated_residents))
# task record
state={
'objective':'Identify Bronx neighborhoods (2020 NTAs) with largest/smallest shares of hypothetical 12,000-unit allocations under supplied population-proportional and equal-per-NTA scenarios; explain fitness by planning objective and inferential limits.',
'definitions':{'neighborhood_unit':'2020 Bronx Neighborhood Tabulation Area (NTA); 50 polygons','allocation_shares':'hypothetical_new_units divided by 12,000','scenarios':['population_proportional: area-weighted 2024 ACS estimated population proportional allocation','equal_per_NTA: identical unit allotment across the 50 2020 Bronx NTAs']},
'method':'Read supplied GeoPackages and scenario CSV; one-to-one join NTA codes to official name field in supplied boundary file; verify unit totals, feature counts, key uniqueness and coverage; rank units and calculate shares.',
'inputs':[{'path':'data/bronx_housing_allocation_scenarios.csv','provenance':'user-supplied','date':'not specified','units':'scenario definitions, total units'},{'path':'data/bronx_housing_population_allocated.gpkg','provenance':'user-supplied','date':'2024 ACS population estimates per CSV description; precise vintage/ACS tables not specified','units':'residents and hypothetical units'},{'path':'data/bronx_housing_equal_nta_allocated.gpkg','provenance':'user-supplied','date':'2020 NTA geography; 2024 ACS attributes included','units':'hypothetical units per NTA'},{'path':'data/nta_bronx.gpkg','provenance':'user-supplied','date':'2020 NTA boundary per fields','units':'polygons, EPSG:4326'}],
'verified_evidence':{'feature_count':len(pop),'unique_keys':int(pop.nta2020.nunique()),'scenario_totals_units':{'population_proportional':float(pop.hypothetical_new_units.sum()),'equal_per_NTA':float(eq.hypothetical_new_units.sum())},'same_NTA_keys_across_inputs':set(pop.nta2020)==set(eq.nta2020)==set(nta.nta2020),'validated_join':'one-to-one NTA code to ntaname'},
'completed_operations':['Inspected scenario definitions and all supplied spatial inputs','Validated 50 unique NTAs, key coverage, exact 12,000-unit totals','Ranked neighborhood unit allocations and computed percentages'],
'unresolved_assumptions':['Population scenario details beyond CSV description unavailable: ACS table, exact vintage, area weighting and any other adjustments not documented','Scenarios illustrative, not forecast, zoning or parcel capacity; no land capacity, feasibility, infrastructure, affordability, displacement, or actual production data supplied'],
'validation_gates':['Totals equal 12,000','One-to-one crosswalk and 50-unit coverage','Reported share computed against 12,000'],
'next_action':'Report extremes and interpret each rule as defensible only for its corresponding policy objective; state limitations.'}
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
