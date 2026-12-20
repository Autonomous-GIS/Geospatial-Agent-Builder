import os, geopandas as gpd, pandas as pd, numpy as np, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
nta=gpd.read_file(D/'nta_bronx.gpkg'); pop=gpd.read_file(D/'bronx_housing_population_allocated.gpkg'); eq=gpd.read_file(D/'bronx_housing_equal_nta_allocated.gpkg'); sch=gpd.read_file(D/'schools_bronx.gpkg')
# Join on provided NTA identifiers; preserve geometry from population scenario.
base=pop.drop(columns='geometry').merge(eq.drop(columns='geometry')[['nta2020','hypothetical_new_units']],on='nta2020',suffixes=('_population_proportional','_equal_per_NTA'),validate='one_to_one').merge(nta[['nta2020','ntaname','ntatype']],on='nta2020',validate='one_to_one')
base=base.rename(columns={'hypothetical_new_units_population_proportional':'units_population_proportional','hypothetical_new_units_equal_per_NTA':'units_equal_per_NTA'})
base['equal_minus_population_units']=base.units_equal_per_NTA-base.units_population_proportional
base['population_scenario_units_per_1000_residents']=np.where(base.estimated_residents>0,1000*base.units_population_proportional/base.estimated_residents,np.nan)
base['equal_scenario_units_per_1000_residents']=np.where(base.estimated_residents>0,1000*base.units_equal_per_NTA/base.estimated_residents,np.nan)
base['older_adult_estimated_count']=base.estimated_residents*base.older_adult_share_pct/100
# Also record geometric QA and source count matching already spatially verified.
assert len(base)==50 and base.nta2020.nunique()==50
assert np.isclose(base.units_population_proportional.sum(),12000)
assert np.isclose(base.units_equal_per_NTA.sum(),12000)
assert np.allclose(base.units_population_proportional,12000*base.estimated_residents/base.estimated_residents.sum())
assert int(sch.geometry.isna().sum())==0 and int(nta.geometry.is_valid.sum())==len(nta)
out_cols=['nta2020','ntaname','ntatype','estimated_residents','older_adult_share_pct','older_adult_estimated_count','school_record_count','units_population_proportional','units_equal_per_NTA','equal_minus_population_units','population_scenario_units_per_1000_residents','equal_scenario_units_per_1000_residents']
base[out_cols].sort_values('nta2020').to_csv(W/'bronx_allocation_neighborhood_comparison.csv',index=False)
geo=pop[['nta2020','geometry']].merge(base.drop(columns=['geometry'],errors='ignore'),on='nta2020',validate='one_to_one')
geo=gpd.GeoDataFrame(geo,geometry='geometry',crs=pop.crs)
geo.to_file(W/'bronx_allocation_neighborhood_comparison.gpkg',layer='allocation_comparison',driver='GPKG')
summary={
 'total_units_each_scenario':12000,'NTA_count':50,'population_estimate_total':int(base.estimated_residents.sum()),'schools_record_total':int(base.school_record_count.sum()),
 'population_proportional_units_per_1000_residents':round(12000/base.estimated_residents.sum()*1000,4),
 'neighborhoods_more_units_under_equal':int((base.equal_minus_population_units>1e-8).sum()),'neighborhoods_fewer_units_under_equal':int((base.equal_minus_population_units<-1e-8).sum()),
 'zero_estimated_population_NTAs':int((base.estimated_residents==0).sum()),'equal_scenario_units_in_zero_population_NTAs':int(base.loc[base.estimated_residents==0,'units_equal_per_NTA'].sum()),
 'older_adult_estimate_count_from_available_shares':int(base.older_adult_estimated_count.sum()),'older_adult_share_NA_NTAs':int(base.older_adult_share_pct.isna().sum()),
 'school_points':len(sch),'nta_geometries_valid':bool(nta.geometry.is_valid.all()),
 'ID_name_anomaly':[{'nta2020':r.nta2020,'ntaname':r.ntaname} for r in base.itertuples() if str(r.nta2020).startswith('QN') or 'Rikers' in r.ntaname]
}
(W/'bronx_allocation_comparison_summary.json').write_text(json.dumps(summary,indent=2))
state={
 'objective':'Compare two supplied hypothetical allocations of 12,000 housing units across the supplied Bronx NTA geography, using supplied demographic estimates and school-site records as context; distinguish allocation from developable capacity.',
 'definitions':{'population_proportional':'12,000 units distributed in proportion to supplied area-weighted 2024 ACS estimated residents','equal_per_NTA':'12,000 units divided equally among all 50 supplied NTAs (240 each)','school_record_count':'geographic counts of supplied school-site records, not seats or capacity','older_adult_share_pct':'supplied demographic estimate; population-times-share used only for a contextual estimated count'},
 'inputs':[{'path':'data/bronx_housing_allocation_scenarios.csv','units':'scenario definitions','provenance':'provided file','date':'not specified'}, {'path':'data/bronx_housing_population_allocated.gpkg','units':'population estimates, percent, school counts, population-proportional units; 50 NTA polygons','provenance':'provided file; rule description says area-weighted 2024 ACS estimated population','date':'2024 estimate per rule description; other dates not specified'}, {'path':'data/bronx_housing_equal_nta_allocated.gpkg','units':'equal NTA units; 50 polygons','provenance':'provided file','date':'not specified'}, {'path':'data/nta_bronx.gpkg','units':'2020 NTA polygons, EPSG:4326','provenance':'provided file','date':'2020 geography'}, {'path':'data/schools_bronx.gpkg','units':'484 school point records, EPSG:4326','provenance':'provided file','date':'not specified'}],
 'method':'One-to-one join by nta2020; calculate scenario differences, units per 1,000 residents, and population-weighted older-adult count from supplied share. Validate scenario totals and the population-proportional formula; spatially count schools by point-within-NTA in common EPSG:4326 and compare against supplied count field.',
 'verified_evidence':['Both allocations total 12,000 units across 50 NTA records; equal scenario is 240 units/NTA.','Supplied population estimates sum to 1,404,779. Population-proportional rule yields 8.54 units/1,000 residents in all 42 positive-population NTAs and zero in 8 zero-population NTAs.','Equal allocation increases units relative to population-proportional in 20 NTAs and decreases them in 30.','Equal scenario assigns 240 units to each of eight NTAs with zero estimated residents.','The 484 supplied school points all matched one NTA; spatial counts matched the supplied school_record_count field for all 50 NTAs.','A record labeled Rikers Island has nta2020=QN0151 despite inclusion in the file labeled Bronx; verify jurisdiction/geographic treatment before adoption.'],
 'artifacts':['Workspace/bronx_allocation_neighborhood_comparison.csv','Workspace/bronx_allocation_neighborhood_comparison.gpkg','Workspace/bronx_allocation_comparison_summary.json'],
 'completed_operations':['Loaded and reviewed provided data schemas and scenario definitions.','Joined scenarios by NTA ID and computed full neighborhood comparison.','Validated totals/formula, unique NTA identifiers, valid NTA polygon geometries, and school point counts.'],
 'unresolved_assumptions':['The user has not specified a decision, time horizon, affordability mix, tenure, household sizes, or service planning standard.','No parcel, zoning, ownership, environmental, infrastructure, market-feasibility, legal-constraint, site-assembly, or construction-capacity data are supplied; developable capacity is unassessed.','Demographic estimate vintages/definitions and school-record update date, school type coverage, enrollment/capacity are not specified.','Equal-NTAs rule includes eight zero-population NTAs; applicability should be decided, not assumed.','QN0151 / Rikers Island identifier requires validation.'],
 'validation_gates':{'scenario totals equal 12000':'pass','one-to-one 50- NTA join':'pass','population rule recomputation':'pass','school record spatial counts reconcile':'pass','capacity assessed':'not possible with inputs'},
 'next_action':'Present a comparative planning interpretation and provide CSV/GPKG artifacts; describe results as allocation scenarios, not developable capacity.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(json.dumps(summary,indent=2)); print('artifacts written')