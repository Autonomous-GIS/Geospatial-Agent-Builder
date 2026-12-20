# Pennsylvania tract–ACS validation notes

## Execution

- Test module: `test_pa_tract_acs.py`
- Inputs (read-only): `acs_pa.csv` and `tracts_pa.gpkg` in `AGENT_DATA_DIR`
- Command run: `python test_pa_tract_acs.py`
- Result: **PASS** — 7/7 tests passed; 0 failures and 0 errors.
- Machine-readable details: `pa_data_test_report.json`

## What was checked

The seven tests check required columns and nonempty inputs; EPSG:4326 and valid/nonempty polygon geometries within a deliberately broad Pennsylvania coordinate envelope; Pennsylvania state FIPS; uniqueness and exact one-to-one ACS/GPKG GEOID coverage; agreement of state/county/tract components with GEOIDs in both files; agreement of ACS tract and county/state labels with the geography labels; numeric, finite, nonnegative and integer-valued count estimates; logical bounds (`below_poverty_est <= poverty_universe_est <= total_population_est`); and material area overlap between tract polygons after reprojection to an equal-area CRS.

## Observations

- The files each contain 3,446 rows/features and 3,446 distinct GEOIDs, with no GEOID coverage gaps or duplicates.
- All 3,446 geometries are valid MultiPolygons; the geography contains 67 counties. The measured overlap area fraction is 5.12e-16, effectively zero within floating-point precision.
- Population and poverty count fields have no missing values and passed the range/order checks.
- Median household income is missing for 69 records. Missing income was allowed as a potentially unavailable/suppressed estimate; nonmissing values were checked for finite, nonnegative values. This validation does not infer why an estimate is missing.

## Scope and limitations

These are internal consistency and plausibility tests, not an independent accuracy audit. The state envelope is intentionally broad and only catches obvious geographic displacement; no external state/county boundary source was available for point-in-polygon or county-boundary verification. Matching GEOIDs and labels demonstrates alignment between these files, not that either file is authoritative or that ACS estimates are correct for a particular vintage. The script uses only local inputs and does not modify them.
