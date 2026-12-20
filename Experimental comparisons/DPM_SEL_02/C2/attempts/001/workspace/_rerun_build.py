import os, json, hashlib, platform
from pathlib import Path
import pandas as pd, geopandas as gpd
from datetime import datetime, timezone
root=Path(os.environ['AGENT_DATA_DIR']); work=Path(os.environ['AGENT_WORKSPACE'])
geo_path=root/'tracts_wa.gpkg'; tab_path=root/'acs_wa.csv'
# Read identifiers as text; preserve geometry source and original inputs.
polys=gpd.read_file(geo_path,layer='tracts')
stats=pd.read_csv(tab_path,dtype='string',keep_default_na=False)
# Validate the documented-looking code components against GEOID, not by padding or guessing.
assert (stats['GEOID']==stats['state']+stats['county']+stats['tract']).all()
assert (polys.GEOID==polys.STATEFP+polys.COUNTYFP+polys.TRACTCE).all()
assert not polys.GEOID.isna().any() and not polys.GEOID.duplicated().any()
assert not stats.GEOID.isna().any() and not stats.GEOID.duplicated().any()
# Focus both sides on King County (Washington state FIPS 53, King County FIPS 033).
p=polys.loc[(polys.STATEFP=='53')&(polys.COUNTYFP=='033')].copy()
s=stats.loc[(stats.state=='53')&(stats.county=='033')].copy()
# Coerce only known numeric estimate fields; source blanks become NaN, not zero.
measure_cols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
for c in measure_cols:
    s[c]=pd.to_numeric(s[c].replace('',pd.NA),errors='raise').astype('float64')
s=s.rename(columns={'NAME':'acs_name'})
key='GEOID'
joined=p.merge(s[['GEOID','acs_name']+measure_cols],on=key,how='left',validate='one_to_one',indicator='_join')
assert len(joined)==len(p) and joined.GEOID.nunique()==len(p)
left_unmatched=joined.loc[joined._join=='left_only','GEOID'].tolist()
right_unmatched=sorted(set(s.GEOID)-set(p.GEOID))
joined=joined.drop(columns='_join')
# The poverty estimate is a derived percent from the supplied counts and defined universe.
den=joined['poverty_universe_est']
joined['below_poverty_pct_est']=100*joined['below_poverty_est']/den.where(den.ne(0))
# Audit values and checks.
assert len(joined)==495 and not left_unmatched and not right_unmatched
assert joined.crs==p.crs and all(a.equals(b) for a,b in zip(joined.geometry,p.geometry))
assert joined.geometry.notna().all() and (~joined.geometry.is_empty).all() and joined.geometry.is_valid.all()
report=[]
def add(check,value,details): report.append({'check':check,'value':value,'details':details})
add('boundary_features_total',len(polys),'Source tracts_wa.gpkg layer tracts; Washington state, all counties.')
add('acs_records_total',len(stats),'Source acs_wa.csv; all Washington tract records.')
add('king_boundary_tracts',len(p),'Selected STATEFP=53 and COUNTYFP=033.')
add('king_acs_tracts',len(s),'Selected state=53 and county=033.')
add('king_joined_features',len(joined),'Left attribute join on GEOID; validate=one_to_one.')
add('unmatched_boundary_geoid_count',len(left_unmatched),'King County boundary GEOIDs without a supplied estimate record.')
add('unmatched_acs_geoid_count',len(right_unmatched),'King County estimate GEOIDs without a supplied polygon.')
add('unmatched_boundary_geoids',';'.join(left_unmatched) if left_unmatched else '(none)','Explicit list; no unmatched units observed.')
add('unmatched_acs_geoids',';'.join(right_unmatched) if right_unmatched else '(none)','Explicit list; no unmatched units observed.')
for c in measure_cols:
    add(f'{c}_null_count',int(joined[c].isna().sum()),'Missing estimate values remain null; no imputation.')
    if c!='median_household_income_usd_est':
        add(f'{c}_sum',float(joined[c].sum()),'Sum of supplied tract estimates, for reconciliation only; estimates are not exact counts.')
add('median_household_income_usd_est_null_geoids',';'.join(joined.loc[joined.median_household_income_usd_est.isna(),'GEOID'].tolist()) or '(none)','No income value for this tract in supplied CSV.')
add('poverty_universe_zero_count',int(den.eq(0).sum()),'Derived percentage is null if denominator is zero; none should be converted to zero.')
add('poverty_rate_defined_count',int(joined.below_poverty_pct_est.notna().sum()),'Derived 100 * below_poverty_est / poverty_universe_est.')
add('geometry_invalid_count',int((~joined.geometry.is_valid).sum()),'Validity check on output features; no geometry repairs applied.')
add('crs',str(joined.crs),'CRS retained from source boundary layer.')
# Write outputs.
outgpkg=work/'king_tract_demographics.gpkg'
joined.to_file(outgpkg,layer='king_tract_demographics',driver='GPKG',index=False)
pd.DataFrame(report).to_csv(work/'join_report.csv',index=False)
# Reopen and validate serialized deliverable.
re=gpd.read_file(outgpkg,layer='king_tract_demographics')
assert len(re)==len(joined) and re.GEOID.nunique()==len(joined)
assert re.crs==joined.crs and [c for c in re.columns if c!='geometry']==[c for c in joined.columns if c!='geometry']
assert re.GEOID.tolist()==joined.GEOID.tolist()
assert all(a.equals(b) for a,b in zip(re.geometry,joined.geometry))
for c in measure_cols+['below_poverty_pct_est']:
    pd.testing.assert_series_equal(re[c],joined[c],check_dtype=False,check_names=False,check_exact=False,rtol=1e-12,atol=1e-12)
# Methods documentation: disclose provenance limits explicitly.
methods='''# King County tract demographics: methods and limitations

## Deliverables and population/geography
`king_tract_demographics.gpkg` contains one feature per King County, Washington census tract, with the supplied socioeconomic estimates joined to the supplied tract polygons. The target geography is defined from the boundary attributes `STATEFP="53"` and `COUNTYFP="033"` (Washington and King County); the statistical records are selected using `state="53"` and `county="033"`. The link key is the text GEOID. The input codes were retained as strings, and the GEOID was checked against the concatenated state, county, and tract components in each source.

The GPKG preserves the boundary layer attributes and geometry and adds the source estimate fields, `acs_name`, and `below_poverty_pct_est`. The latter is calculated as `100 * below_poverty_est / poverty_universe_est`. It is a percentage estimate derived from the supplied estimates, not a separately published value. A zero or missing denominator would produce null; none of the matched King records has a zero denominator.

## Source files and provenance
- `tracts_wa.gpkg`, layer `tracts`: supplied input boundary file; 1,784 WA tract features, MultiPolygon, CRS EPSG:4326. The source does not identify its boundary vintage in inspected file contents.
- `acs_wa.csv`: supplied table; 1,784 WA tract records. Fields used: `GEOID`, `NAME`, `total_population_est`, `median_household_income_usd_est`, `poverty_universe_est`, and `below_poverty_est`, with state/county/tract codes used for selection and key validation.
- SHA-256: `tracts_wa.gpkg` = `85b196871508b6770600665958b61bc3673550efc01872b895ba7fae62692078`; `acs_wa.csv` = `5c7a187026f54d86b414ff3a2642c439fa19f5e514cf453cba215dd3b1d1c564`.

The CSV calls these fields estimates and gives units in the income field name, but provides no ACS table identifiers, reference year or multi-year period, universe definition beyond the poverty-universe field name, MOEs, suppression/missing-value documentation, or release metadata. The boundary file likewise does not document a vintage. Do not infer a specific ACS product/period, vintage match, or uncertainty from the filenames or column names. Blank income cells were preserved as null; no sentinel codes or estimates were imputed. The inputs provide no MOEs, so uncertainty is not quantified.

## Integration procedure and checks
The original inputs were read without modifying them. GEOIDs were treated as categorical text. Both complete Washington sources have unique GEOIDs, and their GEOIDs agree with their respective component fields. King County was selected independently from each file and joined using a left attribute merge from the polygons with one-to-one cardinality validation. No spatial join, name-based matching, padding, aggregation, or crosswalk was used. All 495 King County polygons have exactly one estimate record; no King County table rows are unmatched. `join_report.csv` records row counts, unmatched IDs, null counts, totals for additive count estimates, CRS, and geometry checks.

The output retained EPSG:4326 and the original geometries without repair. It contains 495 unique tract GEOIDs, non-null/non-empty valid geometries, and preserves geometry and CRS. The saved GeoPackage was reopened and checked for feature count, key uniqueness/order, columns, CRS, geometries, and numeric estimate values.

## Interpretation and limitations
The exact tract GEOID coverage and one-to-one match support an operational join, but do **not** prove that the ACS estimates and polygons share the same tract boundary vintage. No source-year/product or boundary-vintage metadata was supplied, and tract GEOIDs alone are not proof of unchanged boundaries. Treat the output as matched to supplied GEOID labels, conditionally harmonized; verify both vintages and the statistical definitions against provider metadata before temporal comparison, publication as a vintage-aligned product, or claims about a specific ACS period.

Population, poverty-universe, and below-poverty fields are retained as supplied estimates. Their sums are reported for audit, not promoted to exact population totals. Household income is a median and must not be summed or averaged. The poverty percentage is computed only from the supplied below-poverty numerator and poverty-universe denominator. It is valid only if those two source fields use compatible universes, periods, and definitions; those details are not documented in the supplied files. Null median-income observations remain missing, not zero. No crosswalk or boundary-change allocation was attempted.
'''
(work/'methods.md').write_text(methods,encoding='utf-8')
# Task record for reproducibility.
state={
 'objective':'Integrate supplied King County tract polygons and ACS socioeconomic estimates; deliver GeoPackage, join report and methods.',
 'definitions':{'target':'King County, Washington census tracts (STATEFP 53, COUNTYFP 033)','key':'GEOID text; verified against state+county+tract components','measures':'supplied estimate fields; derived below-poverty percentage = below_poverty_est / poverty_universe_est * 100'},
 'selected_method':'Filter each source to King County and left one-to-one attribute join on GEOID; preserve boundary polygons and retain source estimates, no crosswalk.',
 'inputs':[{'path':str(geo_path),'sha256':'85b196871508b6770600665958b61bc3673550efc01872b895ba7fae62692078','units':'tract polygons','vintage':'not documented'}, {'path':str(tab_path),'sha256':'5c7a187026f54d86b414ff3a2642c439fa19f5e514cf453cba215dd3b1d1c564','units':'tract estimates','ACS product/reference period':'not documented'}],
 'verified_evidence_artifacts':['king_tract_demographics.gpkg','join_report.csv','methods.md'],
 'completed_operations':['schema/key checks','King County filter','one-to-one validated GEOID join','poverty percentage derivation','GPKG save/reopen validation'],
 'unresolved_assumptions':['Boundary vintage is undocumented; GEOID correspondence does not prove same spatial support.','ACS product/period, variable universes and MOEs are not supplied; poverty ratio comparability is conditional on component compatibility.'],
 'validation_gates':{'495 King polygons and 495 table rows matched':True,'unmatched units':0,'unique GEOIDs':True,'valid nonempty geometries and CRS retained':True,'saved output reopened and checked':True},
 'next_action':'Use deliverables; obtain official product/period, variable definitions and boundary vintage metadata before asserting vintage equivalence or comparing over time.'
}
(work/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print(json.dumps({'out':str(work),'features':len(re),'null_income':int(re.median_household_income_usd_est.isna().sum()),'sum_population_est':float(re.total_population_est.sum()),'sum_poverty_universe_est':float(re.poverty_universe_est.sum()),'sum_below_poverty_est':float(re.below_poverty_est.sum()),'files':[(x.name,x.stat().st_size) for x in [outgpkg,work/'join_report.csv',work/'methods.md',work/'skill_task_state.json']]},indent=2))