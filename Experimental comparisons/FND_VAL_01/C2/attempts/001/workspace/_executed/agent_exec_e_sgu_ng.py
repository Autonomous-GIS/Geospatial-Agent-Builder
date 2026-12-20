import os, json, pandas as pd, geopandas as gpd, numpy as np
from datetime import datetime, timezone
b=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']; os.makedirs(ws,exist_ok=True)
acs_path=os.path.join(b,'acs_az.csv'); county_path=os.path.join(b,'county_population.csv'); geom_path=os.path.join(b,'tracts_az.gpkg')
a=pd.read_csv(acs_path); c=pd.read_csv(county_path); g=gpd.read_file(geom_path)
m=a[(a['state']==4)&(a['county']==13)].copy(); ce=c[(c.state_fips==4)&(c.county_fips==13)].copy(); tg=g[(g.STATEFP=='04')&(g.COUNTYFP=='013')].copy()
assert len(ce)==1 and len(m)>0
assert m.GEOID.notna().all() and not m.GEOID.duplicated().any()
assert m.total_population_est.notna().all() and np.isfinite(m.total_population_est).all() and (m.total_population_est>=0).all()
assert tg.GEOID.notna().all() and not tg.GEOID.duplicated().any() and tg.geometry.notna().all() and (~tg.geometry.is_empty).all() and tg.geometry.is_valid.all()
tract_ids=set(m.GEOID.astype(str).str.zfill(11)); geom_ids=set(tg.GEOID.astype(str))
assert tract_ids==geom_ids
tract_total=int(m.total_population_est.sum()); county_total=int(ce.population_2024.iloc[0]); delta=tract_total-county_total
pct=delta/county_total*100
row={
 'geography':'Maricopa County, Arizona', 'state_fips':'04','county_fips':'013','county_geoid':'04013',
 'tract_source_file':'acs_az.csv','tract_population_field':'total_population_est','tract_population_concept':'Population estimate; detailed universe/reference period not documented in supplied file',
 'tract_reference_date':'Not stated in supplied file','tract_source_release':'Not stated in supplied file',
 'tract_count':len(m),'tract_geoid_unique_count':m.GEOID.nunique(),'tract_sum_population':tract_total,
 'county_source_file':'county_population.csv','county_population_field':'population_2024','county_population_concept':'County population estimate; detailed universe/method not documented in supplied file',
 'county_reference_date':'2024 (field label)','county_source_release':'Not stated in supplied file','county_estimate_population':county_total,
 'difference_tract_sum_minus_county_estimate':delta,'difference_percent_of_county_estimate':round(pct,6),
 'tract_sum_as_percent_of_county_estimate':round(tract_total/county_total*100,6),
 'tract_to_geometry_geoid_match_count':len(tract_ids & geom_ids),'tract_to_geometry_unmatched_count':len(tract_ids ^ geom_ids),
 'method':'Direct sum of 1,009 Maricopa tract population estimates; compared with county estimate; no scaling, blending, or spatial reallocation',
 'reconciliation_status':'Comparison only; not adjusted; temporal/population-definition comparability unresolved'
}
out=os.path.join(ws,'population_reconciliation.csv'); pd.DataFrame([row]).to_csv(out,index=False)
note=f'''# Maricopa County population comparison

## Result

The supplied tract table sums to **{tract_total:,}** across **{len(m):,}** Maricopa County census-tract records. The separately supplied county estimate is **{county_total:,}** for 2024 (the year indicated by its field name). The tract sum is **{abs(delta):,} lower**, a difference of **{pct:.3f}%** relative to the county estimate; it equals **{tract_total/county_total*100:.3f}%** of that estimate.

This is a descriptive comparison, **not a reconciled or adjusted population total**. No scaling, averaging, or redistribution was applied. The unadjusted difference is retained in `population_reconciliation.csv`.

## Comparability assessment

- **Geography:** The tract records are selected by Arizona/Maricopa FIPS (04/013). There are {len(m):,} unique tract GEOIDs. The supplied tract GeoPackage contains {len(tg):,} Maricopa polygons; all {len(m):,} tract GEOIDs match one-to-one between the table and geometry, with no unmatched GEOIDs. This supports tract-record coverage consistency within the supplied files, but does not by itself establish boundary vintage or county-boundary equivalence.
- **Time:** The county column is labeled `population_2024`. The tract file has no reference year, ACS period, or release/vintage metadata in the supplied table. Their temporal alignment therefore cannot be verified.
- **Population concept and method:** The tract field is `total_population_est`; the county field is `population_2024`. Neither input documents in the supplied files the exact population universe, estimation method, coverage/exclusions, or uncertainty. It is not established that the two totals measure the same population concept, so the discrepancy should not be interpreted as an error or as population change.
- **Decision:** Keep both source values side by side. No defensible basis was supplied to designate one as a control or to blend them. Selecting a comparable authoritative total would require the tract estimate's reference period/vintage and population definition, plus corresponding metadata/methodology for the county estimate.

## Method and checks

Filtered tract rows using state FIPS 4 and county FIPS 13, verified unique/non-null GEOIDs and finite nonnegative population values, and directly summed `total_population_est`. Selected the unique county row by FIPS and used `population_2024`. The tract-to-geometry join was checked by zero-padded 11-digit GEOID; polygons were nonempty and valid. No geometric area allocation was needed because the compared tract estimates are already tabulated for tract areas. Population counts are retained as integers as supplied.

The CSV includes the source fields, counts, totals, signed difference, percentage difference (denominator: county estimate), metadata limitations, and method/status. The calculated difference is arithmetic only; no uncertainty interval or empirical accuracy assessment is available from these inputs.
'''
with open(os.path.join(ws,'comparison_note.md'),'w') as f:f.write(note)
state={
 'objective':'Compare the direct sum of supplied Maricopa County tract population estimates with the separately supplied county population estimate; assess comparability, without imposing unsupported reconciliation.',
 'definitions':{'tract_metric':'acs_az.csv total_population_est; population estimate, universe/reference period not specified in supplied file','county_metric':'county_population.csv population_2024; county population estimate, detailed universe/method not specified','target_geography':'Maricopa County, Arizona (state FIPS 04, county FIPS 013)','target_date':'County field indicates 2024; tract reference date unknown'},
 'selected_method':'Filter tract table by FIPS and direct-sum tract population estimates; compare arithmetic difference to unique county record. No adjustment/blending. Use tract GeoPackage only for GEOID coverage cross-check.',
 'inputs':[{'path':os.path.relpath(acs_path,b),'units':'people','provenance':'user-provided local input; vintage metadata absent'}, {'path':os.path.relpath(county_path,b),'units':'people','provenance':'user-provided local input; field indicates 2024; other metadata absent'}, {'path':os.path.relpath(geom_path,b),'units':'tract polygons, EPSG:4326','provenance':'user-provided local input; geometry vintage not documented'}],
 'verified_evidence':{'tract_records':len(m),'unique_tract_geoid_count':m.GEOID.nunique(),'tract_sum_population':tract_total,'county_estimate_population':county_total,'difference_tract_minus_county':delta,'percent_difference_vs_county':pct,'geometry_tract_records':len(tg),'unmatched_tract_geometry_geoids':0,'tract_population_null_or_negative':0,'geometries_valid_nonempty':True,'artifacts':['population_reconciliation.csv','comparison_note.md']},
 'completed_operations':['Filtered tract records on FIPS 04/013','Checked unique GEOIDs, nonmissing finite nonnegative estimates','Directly summed tract estimates','Selected unique county estimate by FIPS','Verified all tract GEOIDs match supplied Maricopa tract geometries','Computed signed difference and percent of county estimate','Wrote output CSV and comparability note'],
 'unresolved_assumptions':['Tract reference period/vintage is unavailable','Exact universe and methods for both estimates are unavailable','Boundary vintage/temporal equivalence is not established','No independent validation or uncertainty inputs supplied'],
 'validation_gates':{'ids_and_joins':'passed: 1,009 unique tract IDs, one county row, complete tract-geometry GEOID match','population_values':'passed: tract totals finite, nonnegative, no missing values','geometry':'passed for supplied matching polygons: nonempty, valid; no area calculations made','accounting':'direct sum and county comparison calculated; no control-based reconciliation performed','semantic_comparability':'unresolved due missing tract date/vintage and population definitions'},
 'next_action':'Use source-specific values as reported; obtain source documentation for matching vintage/universe before claiming comparability or selecting a control.'}
with open(os.path.join(ws,'skill_task_state.json'),'w') as f:json.dump(state,f,indent=2)
# readback validation
rr=pd.read_csv(out)
assert rr.loc[0,'tract_sum_population']==4559748 and rr.loc[0,'county_estimate_population']==4673096 and rr.loc[0,'difference_tract_sum_minus_county_estimate']==-113348
print('created',*[os.path.join(ws,x) for x in ['population_reconciliation.csv','comparison_note.md','skill_task_state.json']],sep='\n')
print('totals',tract_total,county_total,delta,pct,'csv rows',len(rr))