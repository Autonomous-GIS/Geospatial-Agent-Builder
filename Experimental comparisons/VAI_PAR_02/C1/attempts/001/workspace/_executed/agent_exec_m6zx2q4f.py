import os
out=os.environ['AGENT_WORKSPACE']
text='''# Miami-Dade County hospital proximity sensitivity

## Deliverables and scope

`miami_facility_sensitivity.csv` contains one row for each of **707 Miami-Dade County census tracts** in `tracts_fl.gpkg`. Tracts were selected with state FIPS `12` and county FIPS `086`. The facility records were selected from `hospitals.csv` by `state == FL` and `county == Miami-Dade` (38 records, all with distinct hospital IDs). No external data were added.

This is a tract-level **geographic proximity** measure: straight-line distance from the Census tract internal point (`INTPTLAT`, `INTPTLON`) to the nearest facility point in each eligibility set. Internal points are used as consistent representative locations; they are not population-weighted. Facility coordinates are the supplied latitude/longitude points, whose exact representation (entrance, campus point, etc.) is not specified in the input.

## Eligibility scenarios

| CSV prefix | Eligible records | Rule |
|---|---:|---|
| `all_recorded` | 38 | Every Miami-Dade hospital record, regardless of status or type (includes one closed record). |
| `open_any_type` | 37 | `status == OPEN`, regardless of facility type. |
| `open_general_acute` | 23 | Open records with `type == GENERAL ACUTE CARE`. |
| `open_acute_plus_children_military` | 25 | Open records classified as general acute care, children, or military. This is an expanded acute-care sensitivity definition, not a claim that all such facilities provide identical services. |

These are data-field rules, not independently verified judgments about service availability. No facility was filtered by beds, trauma designation, or another service/capacity criterion.

## Calculation

1. Read the tract geometries and tabular hospital records from the supplied files; use the tract internal-point coordinate fields as origin locations.
2. Transform both origin and facility coordinates from WGS 84 (`EPSG:4326`) to UTM zone 17N (`EPSG:32617`), a local projected CRS with metre units appropriate for Miami-Dade.
3. For every tract point and each eligibility set, find the nearest hospital point and calculate planar Euclidean distance. Distances are rounded to 0.1 m in the CSV. A nearest hospital ID and name are included alongside each distance.
4. Keep all 707 tracts in every scenario. All scenarios returned a nearest facility; missing distances or IDs would indicate no eligible facility/result, rather than a zero-distance value.

The CSV has the tract GEOID and descriptive fields followed by three columns per scenario: `*_nearest_distance_m`, `*_nearest_hospital_id`, and `*_nearest_hospital_name`.

## Results

Nearest-distance distribution across the 707 tract internal points:

| Eligibility scenario | Median (km) | Mean (km) | 90th percentile (km) | Maximum (km) |
|---|---:|---:|---:|---:|
| All recorded | 2.741 | 3.206 | 5.777 | 26.792 |
| Open, any type | 2.744 | 3.226 | 5.786 | 26.792 |
| Open general acute care | 3.148 | 3.689 | 6.856 | 33.701 |
| Open acute + children + military | 3.143 | 3.679 | 6.856 | 33.701 |

Relative to all recorded locations, restricting to open facilities of any type raises nearest distance for 14 of 707 tracts; the maximum increase is 1.375 km. Restricting to open general acute care raises it for 241 tracts (maximum increase 9.102 km). The expanded acute + children + military set raises it for 222 tracts (maximum increase 9.102 km). Nearest-record identity differs from the all-recorded scenario for 14, 241, and 222 tracts, respectively. The close results for the two acute-care definitions reflect that the added children/military facilities affect some nearest assignments but do not materially change the countywide median.

## Interpretation and limitations

Results describe proximity to **recorded in-county hospital points**, not travel distance/time, realized access, or receipt/quality of care. They do not account for roads, transit, travel mode, barriers, congestion, opening hours, service lines, capacity, affordability, population distribution within tracts, or population demand. The input's hospital point locations and status/type classifications were taken as supplied and not independently validated. A tract internal point may not represent where residents live, especially in large or irregular tracts. Restricting facilities to Miami-Dade County also excludes nearby hospitals across county borders, which may make proximity appear worse for boundary tracts. Distances should therefore be interpreted as a facility-definition sensitivity analysis, not as a comprehensive healthcare accessibility score.

## Quality checks

- Confirmed 707 unique tract GEOIDs, 38 unique in-county hospital IDs, and nonmissing coordinates for selected origins and facilities.
- Confirmed all four scenarios had finite, nonnegative distances and a nearest hospital ID for every tract.
- Confirmed expected nesting: nearest distances do not decrease when moving from all-recorded to open-any-type, and open general-acute distances are no less than those for the expanded acute set (within rounding tolerance).
- Output is one row per tract and sorted by GEOID.
'''
path=os.path.join(out,'methods.md')
with open(path,'w',encoding='utf-8') as f:f.write(text)
print(path,os.path.getsize(path))