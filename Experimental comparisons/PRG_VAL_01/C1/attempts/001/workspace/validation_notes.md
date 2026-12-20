# Validation notes: Pennsylvania tracts and ACS

## Scope and execution

The test suite in `test_pa_tract_acs.py` was run against the read-only inputs `tracts_pa.gpkg` and `acs_pa.csv` using pytest. Result: **7 passed, 0 failed**. Per-test outcomes, dataset measurements, runtime versions, and the GEOID reconciliation are recorded in `pa_data_test_report.json`.

Run again with:

```bash
pytest -q test_pa_tract_acs.py
```

By default the tests resolve inputs from `AGENT_DATA_DIR`. Optional `PA_TRACTS_PATH` and `PA_ACS_PATH` environment variables can point to alternate files.

## Checks performed

- Required vector and ACS columns, nonempty inputs, unique/non-null GEOIDs.
- Polygon geometry presence, validity, non-emptiness, expected EPSG:4326 CRS, and internal-point coordinates covered by their corresponding tract geometry.
- Broad Pennsylvania longitude/latitude envelope checks to catch gross mislocation or coordinate-axis swaps. This envelope is deliberately not a precise state-boundary test.
- State/county/tract FIPS concatenation and formatting on both inputs; Pennsylvania state FIPS `42`.
- Exact, one-to-one equality of the tract and ACS GEOID sets.
- ACS estimate numeric/finite/nonnegative checks and logical population/poverty ordering (`below_poverty <= poverty_universe <= total_population`). Count estimates are expected to be whole persons.

## Observations and interpretation

Both inputs contain 3,446 distinct tract keys and their GEOID sets match exactly. The boundary layer uses EPSG:4326 and has 3,446 valid, nonempty multipolygons across 67 county codes. The reported geographic bounds are approximately -80.520 to -74.690 longitude and 39.720 to 42.516 latitude. All supplied tract internal points lie within/on their respective geometries.

There are 69 missing median-household-income estimates. These are retained as permissible missing/suppressed estimates; the tests do not require income to be present. One Census feature (GEOID `42049990000`) has zero land area but positive water area; this is a water tract and is not treated as an error.

## Limits

These tests establish internal consistency of the supplied boundary and ACS files, not their authoritative correctness. The geographic envelope is a coarse sanity check rather than a comparison against a separately sourced Pennsylvania boundary. The suite does not validate ACS vintage, margin-of-error fields, methodology, population totals against an external benchmark, or exact correspondence of the `NAME` text to official county/tract naming beyond required broad labels. It does not repair inputs or write to them. All tests are deterministic for the supplied files; changed source data could legitimately change counts and summary values.
