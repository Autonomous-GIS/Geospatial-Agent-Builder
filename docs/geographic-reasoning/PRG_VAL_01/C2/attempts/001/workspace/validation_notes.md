# Validation notes: Pennsylvania tracts and ACS estimates

## Outcome

The supplied files passed **8/8 pytest checks** (run in this environment with `pytest -q -ra test_pa_tract_acs.py`). The tests and machine-readable results are in `test_pa_tract_acs.py` and `pa_data_test_report.json`.

## Inputs and approach

- `acs_pa.csv`: 3,446 tract rows; GEOID used as the stable cross-file join key.
- `tracts_pa.gpkg`, layer `tracts`: 3,446 polygon features, reported CRS EPSG:4326, MultiPolygon geometries.
- The test suite separately assesses input schema, identifier/join integrity, Census geographic-code components, geometry/location plausibility, tract-name agreement, and basic ACS count-estimate relationships. It also includes small mutation-style checks to show that a GEOID mismatch and an impossible poverty count are detected.

## Main findings

- Every ACS GEOID has exactly one matching tract feature and vice versa; there are no duplicate IDs in either file. All are 11-digit Pennsylvania GEOIDs with state code `42`.
- ACS state/county/tract components agree with the GEOID and with the corresponding polygon `STATEFP`, `COUNTYFP`, and `TRACTCE` fields. ACS tract-name labels agree with polygon `NAMELSAD` labels.
- The polygon layer records EPSG:4326 and has no null or empty geometry or invalid geometries in the tested snapshot. The test requires CRS metadata, transforms to WGS84, and checks a broad PA screening envelope; the CRS label itself is not independently certified. Polygon and MultiPolygon geometries are accepted. All 3,446 internal-point coordinate pairs (`INTPTLAT`/`INTPTLON`) are covered by their respective polygons. Its bounds are approximately longitude −80.520 to −74.690 and latitude 39.720 to 42.516.
- Population, poverty-universe, and below-poverty values parse as counts, are nonnegative, and satisfy `below_poverty_est <= poverty_universe_est <= total_population_est` for every tract.
- `median_household_income_usd_est` is blank in 69 rows. All nonblank values parse and are nonnegative. Tests intentionally preserve blanks rather than inferring their cause or treating missing estimates as zero.

## Interpretation and limits

These are **internal consistency and screening checks**, not a certification of the values' source accuracy. The files do not state the ACS product/survey period or tract-boundary vintage. No separate authoritative ACS release or reference geography was provided, so this work cannot confirm the correct vintage, independently validate the estimates, or establish that the two inputs represent the intended release. The internal-point coordinates are attributes of the tract file itself; containment provides a useful coordinate/geometric consistency test but not an independent external control. A broad Pennsylvania bounding-box check and per-feature validity do not establish statewide coverage, absence of inter-tract gaps/overlaps, or positional accuracy. The reason for the 69 blank income estimates is unknown.

The GPKG reports EPSG:4326; coordinate interpretation is screened using its CRS metadata, a WGS84 extent, and the embedded internal-point controls, but the CRS assignment has no independent authoritative confirmation. No CRS relabeling or geometry repair was performed. The checks do not compare ACS numeric values to polygon attributes (the polygon file contains no equivalent ACS estimates). See the JSON report for exact counts, versions, input hashes, and check-level status.
