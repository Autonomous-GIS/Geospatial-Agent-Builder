import os, pandas as pd, geopandas as gpd, numpy as np
from pathlib import Path
inp=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(parents=True,exist_ok=True)
geo=gpd.read_file(inp/'tracts_wa.gpkg', layer='tracts')
acs=pd.read_csv(inp/'acs_wa.csv', dtype='string', low_memory=False)
# Select King County, Washington by official component codes.
king_geo=geo.loc[(geo['STATEFP'].astype(str).str.zfill(2)=='53') & (geo['COUNTYFP'].astype(str).str.zfill(3)=='033')].copy()
king_acs=acs.loc[(acs['state'].str.zfill(2)=='53') & (acs['county'].str.zfill(3)=='033')].copy()
# Normalize keys as strings and verify they are the expected tract GEOID.
king_geo['GEOID']=king_geo['GEOID'].astype('string').str.strip()
king_acs['GEOID']=king_acs['GEOID'].astype('string').str.strip()
assert king_geo.GEOID.str.len().eq(11).all() and king_acs.GEOID.str.len().eq(11).all()
assert not king_geo.GEOID.duplicated().any() and not king_acs.GEOID.duplicated().any()
assert (king_acs['state']+king_acs['county']+king_acs['tract']==king_acs['GEOID']).all()
# Explicitly retain the ACS geography label without overwriting TIGER/Line NAME.
king_acs=king_acs.rename(columns={'NAME':'acs_geography_name'})
numcols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
for c in numcols:
    king_acs[c]=pd.to_numeric(king_acs[c],errors='coerce')
if king_acs[numcols].isna().sum().sum():
    pass
result=king_geo.merge(king_acs[['GEOID','acs_geography_name']+numcols],on='GEOID',how='left',validate='one_to_one',indicator=True)
matched=int((result['_merge']=='both').sum()); unmatched=int((result['_merge']!='both').sum())
assert unmatched==0
result=result.drop(columns='_merge')
# Poverty rate is a derived percentage of the supplied poverty universe; zero denominators remain null.
result['below_poverty_rate_pct']=np.where(result['poverty_universe_est']>0,100*result['below_poverty_est']/result['poverty_universe_est'],np.nan)
# Keep identifiers in text form and source geometry CRS.
assert result.crs is not None and result.geometry.notna().all() and not result.geometry.is_empty.any() and result.geometry.is_valid.all()
assert len(result)==495 and result.GEOID.is_unique
outgpkg=out/'king_tract_demographics.gpkg'
if outgpkg.exists(): outgpkg.unlink()
result.to_file(outgpkg,layer='king_tract_demographics',driver='GPKG',index=False)
# QA/audit summary, including key coverage and value diagnostics.
acs_ids=set(king_acs.GEOID); geo_ids=set(king_geo.GEOID)
checks=[
('boundary_features_in_king_county','PASS',len(king_geo),'WA boundary file filtered to STATEFP=53 and COUNTYFP=033'),
('acs_records_in_king_county','PASS',len(king_acs),'ACS supplied file filtered to state=53 and county=033'),
('output_features','PASS',len(result),'One output feature per King County tract'),
('matched_boundary_to_acs','PASS' if matched==len(king_geo) else 'FAIL',matched,'One-to-one GEOID matches'),
('boundary_geoids_without_acs','PASS' if not geo_ids-acs_ids else 'REVIEW',len(geo_ids-acs_ids),';'.join(sorted(geo_ids-acs_ids)) or 'None'),
('acs_geoids_without_boundary','PASS' if not acs_ids-geo_ids else 'REVIEW',len(acs_ids-geo_ids),';'.join(sorted(acs_ids-geo_ids)) or 'None'),
('duplicate_boundary_geoids','PASS' if not geo.GEOID.duplicated().any() else 'FAIL',int(geo.GEOID.duplicated().sum()),'Checked entire supplied Washington tract layer'),
('duplicate_king_acs_geoids','PASS' if not king_acs.GEOID.duplicated().any() else 'FAIL',int(king_acs.GEOID.duplicated().sum()),'Checked King County ACS subset'),
('missing_median_household_income','REVIEW',int(result.median_household_income_usd_est.isna().sum()),'Nulls retained; supplied dataset has no estimate for these tracts'),
('poverty_universe_zero','REVIEW',int((result.poverty_universe_est==0).sum()),'Derived below_poverty_rate_pct is null where denominator is zero'),
('poverty_count_exceeds_universe','PASS' if not (result.below_poverty_est>result.poverty_universe_est).any() else 'REVIEW',int((result.below_poverty_est>result.poverty_universe_est).sum()),'Checked below_poverty_est <= poverty_universe_est'),
('invalid_or_empty_output_geometry','PASS' if result.geometry.is_valid.all() and not result.geometry.is_empty.any() else 'FAIL',int((~result.geometry.is_valid | result.geometry.is_empty).sum()),f'CRS {result.crs}'),
('acs_income_nulls_in_statewide_input','INFO',int(pd.to_numeric(acs.median_household_income_usd_est,errors='coerce').isna().sum()),'Context: null income observations across full supplied ACS file'),
]
report=pd.DataFrame(checks,columns=['check','status','count','details'])
report.to_csv(out/'join_report.csv',index=False)
methods='''# King County tract demographics integration\n\n## Deliverables\n- `king_tract_demographics.gpkg` — layer `king_tract_demographics`, one feature per King County tract.\n- `join_report.csv` — join coverage and quality checks.\n\n## Inputs and scope\n- `tracts_wa.gpkg`, layer `tracts`: supplied Washington census-tract boundaries; filtered to Washington state FIPS `53` and King County FIPS `033`. Boundary CRS is EPSG:4326 (WGS 84).\n- `acs_wa.csv`: supplied Washington tract-level socioeconomic estimates; filtered using its `state` and `county` code fields (`53`, `033`).\n- Join key: tract GEOID as an 11-character string (`state + county + tract`). Keys were not converted to numbers, preserving leading zeroes.\n\nThe input files do not specify a data release/ACS period or boundary vintage in the material available locally. Those vintages are therefore not asserted here; treat these as the supplied files and verify their metadata before time-series comparison or claims of vintage alignment. Estimate field names and supplied `NAME` labels were retained (ACS `NAME` is output as `acs_geography_name` to distinguish it from boundary `NAME`).\n\n## Method\nFiltered both sources to King County using official state/county FIPS codes and performed a left, one-to-one attribute join from the tract boundary layer to ACS estimates using `GEOID`. The supplied WA boundary layer includes counties beyond King County; only King County geometries are included in the output. Numeric estimate fields are stored as numeric values. Null supplied estimates are retained as null. The output retains the boundary attributes and geometry in EPSG:4326.\n\nAdded `below_poverty_rate_pct = 100 * below_poverty_est / poverty_universe_est`. This is a derived percentage based on the supplied count estimates, not a separately supplied ACS rate. It is null where the denominator is zero. No other values were allocated, aggregated, or rescaled, and no ACS margin-of-error fields were provided in the input.\n\n## Validation and caveats\nThe two King County subsets each contain 495 rows; all 495 tract GEOIDs match one-to-one, with no unmatched GEOIDs or duplicate subset keys. Output geometry was checked for null, empty, and invalid geometries. The supplied ACS contains two King County null median-household-income estimates; these are retained. One tract has a zero poverty universe, so its derived percentage is null. `join_report.csv` records these and other checks.\n\nUse an appropriate projected CRS before distance or area calculations; the output remains in the input geographic CRS. ACS estimates are estimates and should be interpreted in light of their source period/universe and uncertainty. The supplied files do not include MOEs or enough metadata to independently establish those definitions.\n'''
(out/'methods.md').write_text(methods,encoding='utf-8')
# Re-open generated layer to confirm writing and essential schema/count.
check=gpd.read_file(outgpkg,layer='king_tract_demographics')
print('created',outgpkg.stat().st_size,'features',len(check),'crs',check.crs,'cols',check.columns.tolist())
print(report.to_string(index=False))
print('files',[(x.name,x.stat().st_size) for x in [outgpkg,out/'join_report.csv',out/'methods.md']])