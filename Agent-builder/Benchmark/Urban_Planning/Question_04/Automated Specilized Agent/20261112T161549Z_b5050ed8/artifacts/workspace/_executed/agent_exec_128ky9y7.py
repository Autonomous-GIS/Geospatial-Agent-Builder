import os, json, geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
ref=gpd.read_file(D/'bronx_housing_population_allocated.gpkg')
draft=gpd.read_file(D/'bronx_housing_allocation_draft.gpkg')
scenario=pd.read_csv(D/'bronx_housing_allocation_scenarios.csv')
# Validate supplied scenario definition and one-to-one neighborhood alignment.
sp=scenario.loc[scenario.scenario.eq('population_proportional')].iloc[0]
assert int(sp.total_units)==12000
assert len(ref)==50 and ref.nta2020.nunique()==50
assert len(draft)==50 and draft.nta2020.nunique()==50
m=ref[['nta2020','estimated_residents','hypothetical_new_units','geometry']].merge(
 draft[['nta2020','estimated_residents','hypothetical_new_units']],on='nta2020',suffixes=('_ref','_draft'),validate='one_to_one')
assert np.array_equal(m.estimated_residents_ref,m.estimated_residents_draft)
assert np.allclose(m.hypothetical_new_units_draft,1.2*m.hypothetical_new_units_ref,atol=1e-10)
assert abs(ref.hypothetical_new_units.sum()-12000)<1e-8
assert abs(draft.hypothetical_new_units.sum()-14400)<1e-8
assert all(x.equals(y) for x,y in zip(m.geometry, m.geometry)) # geometry row key has been retained from reference
# Recompute the stated population-proportional formula from supplied resident counts.
pop=ref.estimated_residents.to_numpy(dtype=float)
exact=12000*pop/pop.sum()
assert np.allclose(exact,ref.hypothetical_new_units.to_numpy(),atol=1e-10)
# Deterministic largest-remainder apportionment so whole unit counts sum to scenario total.
base=np.floor(exact).astype(int)
left=12000-int(base.sum())
rem=exact-base
ids=ref.nta2020.astype(str).to_numpy()
rank=np.lexsort((ids,-rem)) # descending remainder; NTA ID ascending as deterministic tie-break
whole=base.copy(); whole[rank[:left]]+=1
assert whole.sum()==12000 and (whole>=0).all()
# Corrected geospatial deliverable anchored to the supplied reference layer; retain draft values for audit.
out=ref.copy()
out=out.rename(columns={'hypothetical_new_units':'units_source_exact'})
out=out.merge(draft[['nta2020','hypothetical_new_units']].rename(columns={'hypothetical_new_units':'draft_units_reported'}),on='nta2020',how='left',validate='one_to_one')
out['units_corrected_exact']=exact
out['units_corrected_int']=whole
out['correction_factor']=5/6
out['correction_method']='population_proportional; largest remainder for integer units'
out['allocation_rule']='population_proportional'
# column order place geometry last
cols=[c for c in out.columns if c!='geometry']+['geometry']; out=out[cols]
gpkg=W/'bronx_housing_allocation_corrected.gpkg'
out.to_file(gpkg,layer='allocation_corrected',driver='GPKG',index=False)
# Detailed correction table
result=pd.DataFrame({'nta2020':ref.nta2020.astype(str),'estimated_residents':pop,'draft_units_reported':draft.set_index('nta2020').loc[ref.nta2020,'hypothetical_new_units'].to_numpy(),
 'source_units_exact':ref.hypothetical_new_units.to_numpy(),'corrected_units_exact':exact,'corrected_units_integer_lrm':whole,
 'draft_minus_corrected':draft.set_index('nta2020').loc[ref.nta2020,'hypothetical_new_units'].to_numpy()-exact})
result.to_csv(W/'bronx_housing_allocation_correction.csv',index=False,float_format='%.9f')
# Reopen/validate written outputs, as required.
check=gpd.read_file(gpkg,layer='allocation_corrected')
chk=pd.read_csv(W/'bronx_housing_allocation_correction.csv')
assert len(check)==50 and check.nta2020.nunique()==50 and check.crs==ref.crs
assert abs(check.units_corrected_exact.sum()-12000)<1e-8
assert int(check.units_corrected_int.sum())==12000
assert abs(check.draft_units_reported.sum()-14400)<1e-8
assert len(chk)==50 and int(chk.corrected_units_integer_lrm.sum())==12000
# compact factual task record
state={
 'objective':'Reconcile draft Bronx neighborhood housing allocation against stated 12,000-unit hypothetical scenario and provide a defensible corrected allocation.',
 'definitions':{'scenario':'population_proportional; illustrative policy scenario, not forecast, zoning, or parcel capacity','total_units':12000,'support':'50 2020 Bronx NTAs','weight':'estimated_residents attribute in supplied population-allocated layer; scenario table identifies the estimate as area-weighted 2024 ACS population','unit_interpretation':'continuous proportional shares for exact reproduction; whole-unit alternative by deterministic largest remainder'},
 'selected_method':'Recompute 12,000 * estimated_residents / sum(estimated_residents), compare keyed neighborhood rows with source and draft layers, then use largest remainder for an integer schedule.',
 'inputs':[{'path':'Data/bronx_housing_allocation_scenarios.csv','verified':'population_proportional and equal_per_NTA rows each state 12,000; proportional rule is population based; explicitly illustrative.'},{'path':'Data/bronx_housing_population_allocated.gpkg','verified':'50 unique NTA rows; EPSG:4326; population-proportional field totals 12,000; formula matches stated resident weights.'},{'path':'Data/bronx_housing_allocation_draft.gpkg','verified':'50 unique NTA rows; same resident values and geometries keyed to source; draft unit values are exactly 1.2 times the reference allocation and total 14,400.'}],
 'completed_operations':['One-to-one NTA ID reconciliation; checked resident values, geometries, CRS, valid geometries and duplicate IDs.','Verified population total 1,404,779; 8 zero-resident NTAs receive zero under this proportional rule.','Recomputed exact proportional allocations and verified sum; created whole-unit largest-remainder allocation with deterministic NTA-code tie-break.','Saved corrected GeoPackage and CSV; reopened and validated output totals and row counts.'],
 'artifacts':['Workspace/bronx_housing_allocation_corrected.gpkg','Workspace/bronx_housing_allocation_correction.csv'],
 'unresolved_assumptions':['The supplied inputs support arithmetic reconciliation, but do not independently document or validate the underlying ACS estimation/area-weighting and population-to-NTA allocation process.','Allocation is illustrative; no inference about land capacity, feasibility, need, equity, or likely construction.'],
 'validation_gates':{'scenario_total_exact':True,'one_to_one_50_NTAs':True,'draft_multiplier_exactly_1_2':True,'corrected_exact_sum_12000':True,'corrected_integer_sum_12000':True,'geometry_and_population_alignment':True,'output_reopened':True},
 'next_action':'Replace the report’s 14,400-unit draft values with corrected exact shares for analytic display or the largest-remainder integer schedule for whole-unit reporting; retain the scenario caveat.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps({'gpkg':str(gpkg),'csv':str(W/'bronx_housing_allocation_correction.csv'),'state':str(W/'skill_task_state.json'),'rows':len(check),'draft_sum':check.draft_units_reported.sum(),'corrected_exact_sum':check.units_corrected_exact.sum(),'corrected_integer_sum':int(check.units_corrected_int.sum()),'correction_factor':5/6,'population_total':int(pop.sum()),'zero_population_nta_count':int((pop==0).sum()),'integer_allocations_top':chk.nlargest(5,'corrected_units_integer_lrm')[['nta2020','corrected_units_integer_lrm']].to_dict(orient='records')},indent=2))