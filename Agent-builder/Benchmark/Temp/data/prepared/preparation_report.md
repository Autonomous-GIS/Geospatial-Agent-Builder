# GIS benchmark candidate input preparation

Generated (UTC): 2026-11-12T00:29:49+00:00

**NOT approved benchmark data, ground truth, or completed 50 task fixtures.**

Completed steps: 10/10; failed: 0.

| Preparation step | Status | Details |
|---|---|---|
| nta_borough_boundaries | completed | {'all_nta': 262, 'boroughs': ['brooklyn', 'queens', 'bronx']} |
| parks_geometry_repair | completed | {'park_records': 2061, 'invalid_before': 14, 'invalid_after': 0, 'manual_review_rows': 14} |
| school_borough_subsets | completed | {'brooklyn': 600, 'queens': 408, 'bronx': 484} |
| facilities_borough_subsets | completed | {'brooklyn': 10030, 'bronx': 5657} |
| tract_acs_inputs | completed | {'tracts_by_borough': {'brooklyn': 805, 'queens': 725, 'bronx': 361}, 'join_coverage': 1.0, 'older_adult_metric': 'B01001 ages 65+, valid estimate counts only'} |
| places_tract_inputs | completed | {'NYC_PLACES_rows': 2231, 'outcome': 'casthma_crudeprev'} |
| epa_candidate_rows | completed | {'candidate_rows': 1335, 'distinct_sites': 94} |
| lancaster_population | completed | {'lancaster_tracts': 116} |
| lancaster_historical_schools | completed | {'within_lancaster': 114, 'within_bbox': 207, 'school_year_values': ['2020-2021']} |
| conestoga_daily_gauge | completed | {'daily_records': 122, 'numeric_discharge': 122} |

## Prepared outputs

| File | Records | Caution |
|---|---:|---|
| prepared/nta_brooklyn.gpkg | 69 | 2020 NTA geographic units; not equivalent to 2024 ACS census tracts. |
| prepared/nta_queens.gpkg | 82 | 2020 NTA geographic units; not equivalent to 2024 ACS census tracts. |
| prepared/nta_bronx.gpkg | 50 | 2020 NTA geographic units; not equivalent to 2024 ACS census tracts. |
| prepared/parks_geometry_repair_audit.csv | 2061 | Inspect changed polygons and >2% relative area changes; pre-repair area may be unreliable for invalid geometry. |
| prepared/parks_all_properties_repaired.gpkg | 2061 | Contains all city park property/acquisition records: does NOT certify public access, unique parks, or absence of overlaps. |
| prepared/schools_brooklyn.gpkg | 600 | Hosted school points; school year, multiple schools per campus, and point location semantics need review. |
| prepared/schools_queens.gpkg | 408 | Hosted school points; school year, multiple schools per campus, and point location semantics need review. |
| prepared/schools_bronx.gpkg | 484 | Hosted school points; school year, multiple schools per campus, and point location semantics need review. |
| prepared/facilities_brooklyn.csv | 10030 | Each row may be a service/program rather than a unique physical site; do not deduplicate without review. |
| prepared/facilities_bronx.csv | 5657 | Each row may be a service/program rather than a unique physical site; do not deduplicate without review. |
| prepared/acs_tracts_brooklyn.gpkg | 805 | 2020-24 ACS tract estimates and MOEs on 2024 TIGER geography; NOT NTA estimates. Aggregation must be justified. |
| prepared/acs_tracts_queens.gpkg | 725 | 2020-24 ACS tract estimates and MOEs on 2024 TIGER geography; NOT NTA estimates. Aggregation must be justified. |
| prepared/acs_tracts_bronx.gpkg | 361 | 2020-24 ACS tract estimates and MOEs on 2024 TIGER geography; NOT NTA estimates. Aggregation must be justified. |
| prepared/places_nyc_tracts.csv | 2231 | CDC PLACES modeled prevalence (not observed disease cases); not evidence of causality. |
| prepared/places_tracts_brooklyn.gpkg | 805 | Modeled CDC tract health indicators; missing joins and different reference years must be disclosed. |
| prepared/places_tracts_queens.gpkg | 725 | Modeled CDC tract health indicators; missing joins and different reference years must be disclosed. |
| prepared/places_tracts_bronx.gpkg | 361 | Modeled CDC tract health indicators; missing joins and different reference years must be disclosed. |
| prepared/epa_pm25_2024_panjny_candidate_rows.csv | 1335 | Multiple metrics/POCs/monitor-completeness rows per site; NOT independent observations or model-ready training data. |
| prepared/lancaster_2020_population_tracts.gpkg | 116 | 2020 population is a proxy for residents potentially exposed during the 2021 Ida event; not event presence. |
| prepared/schools_lancaster_2021.gpkg | 114 | Schools in 2020-21 NCES geocoded inventory; check operational status and positional uncertainty before flood-exposure analysis. |
| prepared/conestoga_gauge_daily_2021.csv | 122 | USGS daily mean flow in cubic feet per second; not instantaneous streamflow and not a simulated hydrograph. |

## Remaining work
- Acquire study-area-specific, versioned sources needed by other agent questions.
- Determine public-park eligibility and audit repaired polygons.
- Prepare NTA-level demographic quantities with justified geography conversion; do not treat census tracts as NTAs.
- Create and freeze conflict/diagnosis fixtures, scenarios and independent reference calculations for the 50 questions.
- Perform task-specific scientific acceptance before agent comparison.
