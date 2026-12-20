from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
text='''# Miami-Dade facility proximity sensitivity — methods

## Purpose and files
`miami_facility_sensitivity.csv` reports the straight-line distance from each Miami-Dade County census-tract internal point to the nearest recorded hospital under three facility-eligibility rules. It contains 707 tracts (one row per GEOID), with nearest hospital ID, facility type, and distance in miles for each rule.

## Inputs and geographic selection
- `hospitals.csv`: records were selected as Florida (`state == FL`) and Miami-Dade County (`county_fips == 12086`). The resulting facility set contains 38 unique hospital IDs, with valid coordinates: 37 marked `OPEN` and one marked `CLOSED`.
- `tracts_fl.gpkg` (layer `tracts`): tracts selected using state FIPS 12 and county FIPS 086. This yields 707 tracts. The input CRS is EPSG:4326.
- The tract location is the supplied Census-style internal point (`INTPTLAT`, `INTPTLON`), not a polygon centroid. Hospital positions use the supplied `latitude` and `longitude`.

## Eligibility scenarios
All rules are applied only to the 38 Miami-Dade hospital records above:

1. **`all_records`** — every recorded type and status, including the one closed record (38 eligible facilities).
2. **`open_any_type`** — status is `OPEN`, regardless of facility type (37 eligible facilities).
3. **`open_general_acute_care`** — status is `OPEN` and type is exactly `GENERAL ACUTE CARE` (23 eligible facilities).

These definitions bracket a broad inventory, an operating-facility inventory, and a narrower general-acute-care definition. No unrecorded facilities or hospitals in neighboring counties are added. “Nearest” means nearest under the particular rule, not necessarily the same hospital across scenarios.

## Distance and output details
For each tract point and each eligible facility, the WGS84 ellipsoidal geodesic distance was computed using `pyproj.Geod` (ellipsoid `WGS84`) and converted from meters to statute miles (1 mile = 1,609.344 m). The facility with the smallest distance was selected. In a distance tie, the smaller `hospital_id` is selected for deterministic output. Distances are rounded to six decimal places in the CSV.

Columns ending in `_nearest_hospital_id`, `_nearest_type`, and `_distance_miles` correspond to the scenario named by their prefix. The hospital source's `name` value is not included because all selected Miami-Dade records have the same literal value (`Florida`), which does not distinguish facilities; IDs are used instead. Input tract GEOID, tract label, and internal-point coordinates are included for identification and reproducibility.

## Sensitivity summary
Across the 707 tracts, median / mean / 90th-percentile / maximum nearest distances (miles) are:

| Scenario | Median | Mean | 90th percentile | Maximum |
|---|---:|---:|---:|---:|
| All records | 1.704 | 1.993 | 3.591 | 16.654 |
| Open, any type | 1.706 | 2.005 | 3.596 | 16.654 |
| Open general acute care | 1.957 | 2.293 | 4.261 | 20.949 |

Compared with `all_records`, the selected nearest ID differs for 14 tracts under `open_any_type` and 241 tracts under `open_general_acute_care`. All 707 GEOIDs are unique, and all scenario distance/nearest-facility outputs are populated.

## Interpretation and limitations
These are point-to-point geographic distances, not driving, walking, or emergency-response travel distances. They do not account for road networks, traffic, barriers, facility capacity, service availability, or population distribution within tracts. Results are conditional on the supplied hospital inventory, its coordinate/status/type accuracy, and the county-only facility scope. The all-records scenario intentionally includes a closed facility as a sensitivity comparison and should not be interpreted as currently available care. No population weighting or statistical inference is performed.
'''
(W/'methods.md').write_text(text)
print('created', (W/'methods.md').stat().st_size, 'bytes')
print('artifacts',[(p.name,p.stat().st_size) for p in W.iterdir() if p.is_file() and p.name in ['miami_facility_sensitivity.csv','methods.md']])