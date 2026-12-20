import os,json
w=os.environ['AGENT_WORKSPACE']; report=json.load(open(os.path.join(w,'pa_data_test_report.json')))
notes='''# Pennsylvania tract–ACS validation notes

## Execution

- Test module: `test_pa_tract_acs.py`
- Inputs (read-only): `acs_pa.csv` and `tracts_pa.gpkg` in `AGENT_DATA_DIR`
- Command run: `python test_pa_tract_acs.py`
- Result: **{overall}** — {passed}/{tests_run} tests passed; {failed} failures and {errors} errors.
- Machine-readable details: `pa_data_test_report.json`

## What was checked

The seven tests check required columns and nonempty inputs; EPSG:4326 and valid/nonempty polygon geometries within a deliberately broad Pennsylvania coordinate envelope; Pennsylvania state FIPS; uniqueness and exact one-to-one ACS/GPKG GEOID coverage; agreement of state/county/tract components with GEOIDs in both files; agreement of ACS tract and county/state labels with the geography labels; numeric, finite, nonnegative and integer-valued count estimates; logical bounds (`below_poverty_est <= poverty_universe_est <= total_population_est`); and material area overlap between tract polygons after reprojection to an equal-area CRS.

## Observations

- The files each contain {acs_rows:,} rows/features and {acs_unique_geoid:,} distinct GEOIDs, with no GEOID coverage gaps or duplicates.
- All {tract_features:,} geometries are valid MultiPolygons; the geography contains {county_count} counties. The measured overlap area fraction is {overlap:.3g}, effectively zero within floating-point precision.
- Population and poverty count fields have no missing values and passed the range/order checks.
- Median household income is missing for {income_missing} records. Missing income was allowed as a potentially unavailable/suppressed estimate; nonmissing values were checked for finite, nonnegative values. This validation does not infer why an estimate is missing.

## Scope and limitations

These are internal consistency and plausibility tests, not an independent accuracy audit. The state envelope is intentionally broad and only catches obvious geographic displacement; no external state/county boundary source was available for point-in-polygon or county-boundary verification. Matching GEOIDs and labels demonstrates alignment between these files, not that either file is authoritative or that ACS estimates are correct for a particular vintage. The script uses only local inputs and does not modify them.
'''.format(**report['summary'], acs_rows=report['metrics']['acs_rows'], acs_unique_geoid=report['metrics']['acs_unique_geoid'], tract_features=report['metrics']['tract_features'], county_count=report['metrics']['county_count'], overlap=report['metrics']['overlap_area_fraction'], income_missing=report['metrics']['median_household_income_usd_est']['missing'])
open(os.path.join(w,'validation_notes.md'),'w').write(notes)
print(notes)
print('FILES')
for f in ['test_pa_tract_acs.py','pa_data_test_report.json','validation_notes.md']:
 print(f,os.path.getsize(os.path.join(w,f)))