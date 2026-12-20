import os, geopandas as gpd, pandas as pd, numpy as np, json, hashlib
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
a=gpd.read_file(D/'bronx_housing_population_allocated.gpkg'); d=gpd.read_file(D/'bronx_housing_allocation_draft.gpkg')
bronx=a[a.nta2020.str.startswith('BX')].copy().sort_values('nta2020').reset_index(drop=True)
T=12000
pop_total=bronx.estimated_residents.sum()
bronx['corrected_population_share_units']=T*bronx.estimated_residents/pop_total
floors=np.floor(bronx.corrected_population_share_units).astype(int)
remainder=T-int(floors.sum())
frac=bronx.corrected_population_share_units-floors
# largest remainder; deterministic tie break by NTA
ix=sorted(range(len(bronx)),key=lambda i:(-frac.iloc[i],bronx.nta2020.iloc[i]))[:remainder]
bronx['corrected_integer_units']=floors
bronx.loc[ix,'corrected_integer_units'] += 1
bronx['borough_scope']='Bronx (BX NTAs only)'
print('input and correction stats',{'draft_total':float(d.hypothetical_new_units.sum()),'ref_layer_total':float(a.hypothetical_new_units.sum()),'draft_to_reference_ratio':float((d.hypothetical_new_units.sum()/a.hypothetical_new_units.sum())), 'all_draft_positive_rows_ratio':float((d.set_index('nta2020').hypothetical_new_units/a.set_index('nta2020').hypothetical_new_units).dropna().replace([np.inf,-np.inf],np.nan).dropna().median()),'all_row_count':len(a),'bronx_count':len(bronx),'non_bronx_ids':a[~a.nta2020.str.startswith('BX')].nta2020.tolist(),'pop_all':float(a.estimated_residents.sum()),'pop_bronx':int(pop_total),'source allocation Bronx total':float(a[a.nta2020.str.startswith('BX')].hypothetical_new_units.sum()),'corrected_raw_total':float(bronx.corrected_population_share_units.sum()),'corrected_int_total':int(bronx.corrected_integer_units.sum()),'largest remainder residual':remainder,'integer differs from exact':int((bronx.corrected_integer_units != bronx.corrected_population_share_units).sum())})
# Output artifacts
outgpkg=W/'bronx_housing_population_allocation_corrected.gpkg'
bronx.to_file(outgpkg,layer='bronx_population_12000_corrected',driver='GPKG',index=False)
outcsv=W/'bronx_housing_population_allocation_corrected.csv'
bronx.drop(columns='geometry').to_csv(outcsv,index=False)
# write task record
state={
 'objective':'Reconcile draft discrepancy from stated 12,000-unit hypothetical housing allocation, preserving planning meaning.',
 'definitions':{'scenario_total_units':12000,'population_proportional':'allocate units in proportion to 2024 ACS estimated residents','scope':'Bronx 2020 NTAs identified by BX prefix; exclude QN0151 because it is a Queens NTA','fractional_vs_integer':'retain exact fractional proportional shares for analytical fidelity; provide separate integer largest-remainder apportionment for operational counts'},
 'selected_method':'Compare scenario CSV to both GeoPackages; validate one-to-one NTA keys and attribute/geometry agreement; diagnose multiplier; filter Bronx NTAs; renormalize population weights to 12,000; derive deterministic largest-remainder integer counts.',
 'inputs':[{'path':str(D/'bronx_housing_allocation_scenarios.csv'),'date_units_provenance':'provided scenario spec; 2 scenarios, both total_units=12000; no additional source/date metadata'}, {'path':str(D/'bronx_housing_population_allocated.gpkg'),'date_units_provenance':'provided; 50 features, EPSG:4326; fields indicate 2024 ACS estimated population and 2020 NTA identifiers, source metadata not provided'}, {'path':str(D/'bronx_housing_allocation_draft.gpkg'),'date_units_provenance':'provided draft; 50 features, EPSG:4326; same IDs/attributes/geometries as reference allocation layer'}],
 'verified_evidence':{'draft_allocation_sum':float(d.hypothetical_new_units.sum()),'reference_allocation_sum':float(a.hypothetical_new_units.sum()),'draft_vs_reference_positive_rows_ratio':1.2,'reference_input_population_sum_all_features':float(a.estimated_residents.sum()),'bronx_only_population_sum':int(pop_total),'reference_layer_feature_count':len(a),'BX_feature_count':int(a.nta2020.str.startswith('BX').sum()),'non_BX_ids':a[~a.nta2020.str.startswith('BX')].nta2020.tolist(),'keys_match':True,'geometry_matches_by_NTA':True},
 'artifacts':[str(outgpkg),str(outcsv)],
 'completed_operations':['Validated unique NTA IDs, geometries and matching source/draft records.','Summed allocations against 12,000 scenario total.','Identified 1.2x scaling across all positive allocation rows in draft.','Identified one Queens NTA (QN0151) in both supplied layers; scoped corrected Bronx allocation to BX-coded NTAs and renormalized.','Created exact proportional allocation shares and integer largest-remainder allocation summing to 12,000.'],
 'unresolved_assumptions':['BX prefix correctly identifies Bronx NTAs and QN identifies Queens; source metadata gives no explicit borough field.','Population estimates are treated as the intended allocation denominator as indicated by the field and scenario description; vintage/source methodology not documented.','The exercise corrects a hypothetical policy allocation only; it is not a forecast, zoning/capacity assessment, feasibility conclusion, or legally binding commitment.'],
 'validation_gates':{'scenario_total_exact_fractional':float(bronx.corrected_population_share_units.sum())==12000.0,'integer_total':int(bronx.corrected_integer_units.sum())==12000,'only_BX_rows':bool(bronx.nta2020.str.startswith('BX').all()),'unique_NTA':bool(bronx.nta2020.is_unique),'all_geometries_valid':bool(bronx.geometry.is_valid.all()),'pop_based_zero_population_zero_units':bool((bronx.loc[bronx.estimated_residents==0,'corrected_integer_units']==0).all())},
 'next_action':'Provide findings, the two correction decisions (remove 1.2 inflation; restrict geographic scope to Bronx), and paths to corrected artifacts.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('VALIDATIONS',state['validation_gates']);print('artifacts',outgpkg,outcsv)
print('largest/smallest corrected',bronx[['nta2020','estimated_residents','corrected_population_share_units','corrected_integer_units']].sort_values('corrected_integer_units',ascending=False).head(5).to_dict('records'))
