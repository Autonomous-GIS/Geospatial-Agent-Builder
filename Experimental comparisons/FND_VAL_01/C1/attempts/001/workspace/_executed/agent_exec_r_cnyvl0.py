import os,pandas as pd,sqlite3,numpy as np
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
acs=pd.read_csv(base/'acs_az.csv',dtype={'state':str,'county':str,'GEOID':str})
county=pd.read_csv(base/'county_population.csv',dtype={'GEOID':str,'state_fips':str,'county_fips':str})
mar=acs[(acs.state.str.zfill(2)=='04') & (acs.county.str.zfill(3)=='013')].copy()
ctrl=county[(county.state_fips.str.zfill(2)=='04') & (county.county_fips.str.zfill(3)=='013')]
assert len(ctrl)==1
ctr=int(ctrl.population_2024.iloc[0]); tract_total=int(mar.total_population_est.sum()); delta=tract_total-ctr
pct=delta/ctr*100
conn=sqlite3.connect(base/'tracts_az.gpkg')
bound=pd.read_sql("select GEOID from tracts where STATEFP='04' and COUNTYFP='013'",conn)
mar_ids=set(mar.GEOID.astype(str).str.zfill(11)); b_ids=set(bound.GEOID.astype(str).str.zfill(11))
row={
'geography':'Maricopa County, Arizona','county_geoid':'04013',
'comparison':'Sum of census-tract total_population_est minus county population_2024',
'tract_source_file':'acs_az.csv','county_source_file':'county_population.csv',
'tract_count':len(mar),'tract_population_total':tract_total,
'county_population_estimate_2024':ctr,'difference_tract_minus_county':delta,
'percent_difference_vs_county':pct,'tract_total_as_percent_of_county':tract_total/ctr*100,
'geoid_duplicate_count':int(mar.GEOID.duplicated().sum()),'tract_missing_population_count':int(mar.total_population_est.isna().sum()),
'boundary_tract_count':len(bound),'tract_ids_unmatched_to_boundary':len(mar_ids-b_ids),'boundary_ids_without_tract_estimate':len(b_ids-mar_ids),
'tract_reference_year_documented':False,'tract_reference_year':'not specified in input file',
'comparison_is_adjusted':False
}
df=pd.DataFrame([row]); df.to_csv(out/'population_reconciliation.csv',index=False)
note=f'''# Maricopa County population comparison

## Result

The sum of the tract-level `total_population_est` values for Maricopa County is **{tract_total:,}** across **{len(mar):,}** tracts. The separately supplied county estimate (`population_2024`) is **{ctr:,}**. The tract sum is **{abs(delta):,} lower** (tract sum minus county estimate: **{delta:,}**), or **{pct:.2f}%** relative to the county estimate. The tract sum is **{tract_total/ctr*100:.2f}%** of the county estimate.

This is a direct comparison; neither source was scaled or otherwise adjusted to make the totals agree.

## Comparability assessment

- **Geography:** Both records identify Maricopa County, Arizona (county GEOID **04013**). The tract table contains {len(mar):,} unique tract records. Its GEOIDs match all {len(bound):,} Maricopa tract GEOIDs in the supplied tract boundary file, with no unmatched IDs in either direction. This supports geographic coverage/alignment with the provided boundaries; the geometries were not used to allocate or change the totals.
- **Measure:** The tract field is named `total_population_est`, which is consistent with a tract total-population estimate. The county field is `population_2024`. Both appear to represent population counts, but the supplied files do not document population universe or estimation methodology sufficiently to establish that they use identical definitions.
- **Time:** The county field explicitly refers to 2024. The tract file is named `acs_az.csv`, but contains no reference year or ACS period in the supplied fields/metadata. Therefore, it cannot be confirmed that the tract estimates refer to 2024 or the same population reference date. If they are ACS period estimates, their period and estimation basis may differ from a single-year county estimate.
- **Interpretation:** The **{abs(delta):,} ({abs(pct):.2f}%)** gap is a descriptive discrepancy, not evidence by itself that either source is wrong. Differences may reflect reference period, methodology, population universe, or source uncertainty. Since these dimensions are not fully documented, the totals should not be treated as strictly like-for-like or forced to agree without choosing and documenting a control source and a defensible adjustment rationale.

## Checks and method

Filtered tract records to state FIPS **04** and county FIPS **013**, summed `total_population_est`, and compared it with the unique county record for GEOID **04013**. The tract records have no duplicate GEOIDs or missing population values; the tract sum is {tract_total:,}. No boundary-based interpolation, benchmarking, or rounding adjustment was applied. The accompanying CSV contains the numerical comparison and coverage diagnostics.
'''
(out/'comparison_note.md').write_text(note)
# basic validation
r=pd.read_csv(out/'population_reconciliation.csv')
assert r.loc[0,'tract_population_total']==tract_total and r.loc[0,'county_population_estimate_2024']==ctr
assert r.loc[0,'tract_ids_unmatched_to_boundary']==0 and r.loc[0,'boundary_ids_without_tract_estimate']==0
print('written',out/'population_reconciliation.csv',os.path.getsize(out/'population_reconciliation.csv'))
print('written',out/'comparison_note.md',os.path.getsize(out/'comparison_note.md'))
print('delta',delta,'pct',pct,'row_count',len(mar),'ids match',len(mar_ids),len(b_ids))
print(df.to_string(index=False))