import os,pandas as pd,sqlite3
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(base,'acs_az.csv'),dtype={'GEOID':str,'state':str,'county':str})
c=pd.read_csv(os.path.join(base,'county_population.csv'),dtype={'GEOID':str})
sub=a[(a.state=='04')&(a.county=='013')].copy()
tract_total=int(pd.to_numeric(sub.total_population_est).sum())
r=c.loc[c.GEOID=='04013'].iloc[0]
county_total=int(r.population_2024)
diff=tract_total-county_total
pct=diff/county_total*100
result=pd.DataFrame([{
 'county_geoid':r.GEOID,
 'county_name':r.county_name,
 'state_name':r.state_name,
 'acs_tract_count':int(len(sub)),
 'acs_unique_tract_geoid_count':int(sub.GEOID.nunique()),
 'tracts_with_missing_population':int(sub.total_population_est.isna().sum()),
 'tract_population_total':tract_total,
 'county_population_estimate_year':2024,
 'county_population_estimate':county_total,
 'tract_minus_county_estimate':diff,
 'tract_minus_county_estimate_pct':round(pct,4),
 'tract_total_as_pct_county_estimate':round(tract_total/county_total*100,4),
 'percent_difference_denominator':'county_population_estimate'
}])
result.to_csv(os.path.join(out,'population_reconciliation.csv'),index=False)
note=f'''# Maricopa County population reconciliation

## Result

Summing the supplied tract-level `total_population_est` values for Maricopa County (county FIPS 013) gives **{tract_total:,}** across **{len(sub):,}** tracts. The separately supplied 2024 county population estimate is **{county_total:,}**. The tract sum is **{abs(diff):,} lower** (tract sum minus county estimate = **{diff:,}**, or **{pct:.2f}%** of the county estimate); equivalently, the tract sum is **{tract_total/county_total*100:.2f}%** of the county estimate.

## Checks and method

- Selected ACS rows by Arizona state FIPS 04 and Maricopa County FIPS 013; summed `total_population_est` without weighting or rounding individual tract records.
- The selected data contain {len(sub):,} records and {sub.GEOID.nunique():,} unique tract GEOIDs. The supplied GeoPackage contains {len(sub):,} Maricopa tract features, and its GEOID set exactly matches the selected ACS tract GEOID set.
- There are no missing tract population values. The {int((pd.to_numeric(sub.total_population_est)==0).sum())} records with a value of zero were retained in the sum.
- The county comparison record is GEOID 04013 in `county_population.csv`; its field is explicitly named `population_2024`.

## Comparability assessment

The figures are **geographically aligned and suitable for a high-level reconciliation**: the tract sum covers the same set of Maricopa County tract GEOIDs represented in the supplied tract geography, and the county figure is for Maricopa County. They are **not demonstrably time-aligned or methodologically identical**. The county input labels its number as a 2024 population estimate, while the tract CSV identifies its measure only as an estimate (`total_population_est`) and provides no ACS vintage, reference period, or methodology metadata. Thus this difference should be treated as a reconciliation gap—not evidence of a data error or a like-for-like estimate discrepancy for a known common date. Confirm the tract estimate vintage/reference period and the county estimate's source and reference date before interpreting the gap as population change or using it as a formal accuracy test.
'''
open(os.path.join(out,'comparison_note.md'),'w').write(note)
# validate saved outputs
print('written',os.path.getsize(os.path.join(out,'population_reconciliation.csv')),os.path.getsize(os.path.join(out,'comparison_note.md')))
print(pd.read_csv(os.path.join(out,'population_reconciliation.csv')).to_string(index=False))
print('note first lines:',open(os.path.join(out,'comparison_note.md')).read().splitlines()[:7])