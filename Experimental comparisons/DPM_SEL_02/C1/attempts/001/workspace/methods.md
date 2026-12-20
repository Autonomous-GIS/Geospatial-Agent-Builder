# King County tract demographics integration

## Deliverables
- `king_tract_demographics.gpkg` — layer `king_tract_demographics`, one feature per King County tract.
- `join_report.csv` — join coverage and quality checks.

## Inputs and scope
- `tracts_wa.gpkg`, layer `tracts`: supplied Washington census-tract boundaries; filtered to Washington state FIPS `53` and King County FIPS `033`. Boundary CRS is EPSG:4326 (WGS 84).
- `acs_wa.csv`: supplied Washington tract-level socioeconomic estimates; filtered using its `state` and `county` code fields (`53`, `033`).
- Join key: tract GEOID as an 11-character string (`state + county + tract`). Keys were not converted to numbers, preserving leading zeroes.

The input files do not specify a data release/ACS period or boundary vintage in the material available locally. Those vintages are therefore not asserted here; treat these as the supplied files and verify their metadata before time-series comparison or claims of vintage alignment. Estimate field names and supplied `NAME` labels were retained (ACS `NAME` is output as `acs_geography_name` to distinguish it from boundary `NAME`).

## Method
Filtered both sources to King County using official state/county FIPS codes and performed a left, one-to-one attribute join from the tract boundary layer to ACS estimates using `GEOID`. The supplied WA boundary layer includes counties beyond King County; only King County geometries are included in the output. Numeric estimate fields are stored as numeric values. Null supplied estimates are retained as null. The output retains the boundary attributes and geometry in EPSG:4326.

Added `below_poverty_rate_pct = 100 * below_poverty_est / poverty_universe_est`. This is a derived percentage based on the supplied count estimates, not a separately supplied ACS rate. It is null where the denominator is zero. No other values were allocated, aggregated, or rescaled, and no ACS margin-of-error fields were provided in the input.

## Validation and caveats
The two King County subsets each contain 495 rows; all 495 tract GEOIDs match one-to-one, with no unmatched GEOIDs or duplicate subset keys. Output geometry was checked for null, empty, and invalid geometries. The supplied ACS contains two King County null median-household-income estimates; these are retained. One tract has a zero poverty universe, so its derived percentage is null. `join_report.csv` records these and other checks.

Use an appropriate projected CRS before distance or area calculations; the output remains in the input geographic CRS. ACS estimates are estimates and should be interpreted in light of their source period/universe and uncertainty. The supplied files do not include MOEs or enough metadata to independently establish those definitions.
