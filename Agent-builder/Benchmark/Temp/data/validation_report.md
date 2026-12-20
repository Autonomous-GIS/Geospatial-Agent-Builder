# GIS benchmark dataset preflight

Generated (UTC): 2026-11-12T00:19:22+00:00

**No source or benchmark pack is automatically accepted.** Technical checks are distinct from
scientific eligibility, temporal comparability, privacy/license review, prepared task inputs and reference answers.

| Source | Download status | Technical screen | Review issues |
|---|---|---|---:|
| N01 | downloaded_unreviewed | technical_screen_passed | 0 |
| N02 | downloaded_unreviewed | blocked | 2 |
| N03 | downloaded_unreviewed | technical_screen_passed | 1 |
| N04 | downloaded_unreviewed | technical_screen_passed | 1 |
| N05 | skipped_large | blocked | 1 |
| N06 | skipped_large | blocked | 1 |
| F01 | downloaded_unreviewed | technical_screen_passed | 1 |
| F02 | downloaded_unreviewed | technical_screen_passed | 1 |
| F03 | downloaded_unreviewed | technical_screen_passed | 1 |
| O01 | manual_required | blocked | 1 |
| M01 | downloaded_unreviewed | technical_screen_passed | 1 |
| H01 | discovered_not_downloaded | blocked | 1 |
| H02 | manual_required | blocked | 1 |
| H03 | downloaded_unreviewed | technical_screen_passed | 1 |
| H04 | manual_required | blocked | 1 |
| E01 | discovered_not_downloaded | blocked | 1 |
| E02 | manual_required | blocked | 1 |
| P01 | downloaded_unreviewed | technical_screen_passed | 1 |
| P02 | manual_required | blocked | 1 |
| L01 | downloaded_unreviewed | technical_screen_passed | 2 |
| D01 | discovered_not_downloaded | blocked | 1 |
| D02 | manual_required | blocked | 1 |

## Agent data packages

| Pack | Missing/blocked candidate sources | Ready? |
|---|---|---|
| CART | N02 | No — scientific review outstanding |
| DPM | N05, N06 | No — scientific review outstanding |
| SPA | N02 | No — scientific review outstanding |
| MOD | H01, E02 | No — scientific review outstanding |
| WEB | N02 | No — scientific review outstanding |
| URB | N05, N06 | No — scientific review outstanding |
| HYD | H01, H02, H04 | No — scientific review outstanding |
| ENV | E01, E02, H01 | No — scientific review outstanding |
| PHL | P02 | No — scientific review outstanding |
| DIS | D01, D02 | No — scientific review outstanding |

## Findings needing attention

### N02 — NYC Parks properties
- **review / park_eligibility:** NYC Parks records represent properties/acquisitions; public accessibility and overlapping geometry are not established.
- **blocker / invalid_geometry:** nyc_parks_properties.geojson: 14 invalid sampled geometries.

### N03 — NYC DOE schools
- **review / school_sites:** Check whether school points represent campuses or schools, duplicates, and year represented.

### N04 — NYC City Planning Facilities (FacDB)
- **review / facility_sites:** FacDB records may represent multiple programs per site; verify eligibility and unique facility/site identities.

### N05 — NYC PLUTO attributes, Brooklyn and Bronx
- **blocker / data_missing:** No local downloaded files; source status=skipped_large

### N06 — NYC Digital Tax Map polygons, Brooklyn and Bronx
- **blocker / data_missing:** No local downloaded files; source status=skipped_large

### F01 — 2024 Census TIGER tracts
- **review / tract_vintage:** TIGER 2024 tracts cannot be assumed equivalent to historical 2020/2021 polygons without checking boundary changes.

### F02 — ACS 2020–2024 5-year tract population
- **review / acs_support:** ACS 2020–2024 estimates include sampling uncertainty; tract-to-NTA conversion requires an explicit, audited crosswalk.

### F03 — 2020 Decennial Census Lancaster population
- **review / population_proxy:** 2020 resident counts are a proxy for 2021 Ida exposure, not people known to have been present during the event.

### O01 — Pennsylvania OSM road network
- **blocker / data_missing:** No local downloaded files; source status=manual_required

### M01 — EPA 2024 annual monitor concentrations
- **review / monitor_eligibility:** Check valid 2024 annual completeness and independent monitoring locations; distinct site counts do not establish model-ready observations.

### H01 — USGS 3DEP 1/3 arc-second Lancaster DEM
- **blocker / data_missing:** No local downloaded files; source status=discovered_not_downloaded

### H02 — USGS WBD and hydrography
- **blocker / data_missing:** No local downloaded files; source status=manual_required

### H03 — USGS Conestoga River gauge history
- **review / gauge_units:** Check discharge units (typically ft3/s), missing days, statistic code and 2021 event dates; no instantaneous hydrograph implied.

### H04 — NRCS SSURGO soils
- **blocker / data_missing:** No local downloaded files; source status=manual_required

### E01 — Landsat Collection 2 Level-2 surface reflectance
- **blocker / data_missing:** No local downloaded files; source status=discovered_not_downloaded

### E02 — Annual NLCD 2020/2024 land cover
- **blocker / data_missing:** No local downloaded files; source status=manual_required

### P01 — CDC PLACES 2024 census-tract modeled indicators, NY
- **review / modeled_health:** PLACES values are modeled prevalence, not observed case counts or causal effects; compare geography vintages carefully.

### P02 — CDC/ATSDR SVI 2022 tract data
- **blocker / data_missing:** No local downloaded files; source status=manual_required

### L01 — NCES 2020–21 public school locations
- **review / historical_schools:** Filter to Lancaster County FIPS 42071 and verify 2020–21 school operating status and coordinate completeness.
- **review / sample_only:** EDGE_GEOCODE_PUBLICSCH_2021.zip: geometry sampled, not comprehensively validated.

### D01 — USGS Ida 2021 Lancaster flood extent
- **blocker / data_missing:** No local downloaded files; source status=discovered_not_downloaded

### D02 — FEMA National Flood Hazard Layer
- **blocker / data_missing:** No local downloaded files; source status=manual_required

## Scientific acceptance steps

1. Check real field semantics, geometry/support, temporal coverage and sample size for each task.
2. Reconcile GEOID/geography vintages; do not infer successful spatial joins from common column names.
3. Prepare frozen, task-specific input packs and independent reference calculations.
4. Pilot one question per agent, then approve or revise benchmark inputs with documented changes.
