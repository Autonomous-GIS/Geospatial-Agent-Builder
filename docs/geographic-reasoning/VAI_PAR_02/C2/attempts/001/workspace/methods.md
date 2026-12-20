# Miami-Dade recorded-hospital proximity sensitivity

## Deliverable and question

`miami_facility_sensitivity.csv` gives tract-level nearest-hospital **straight-line proximity** under four alternative eligibility definitions. It evaluates how the selected hospital inventory changes geometric proximity; it does not measure realized healthcare access.

## Inputs and spatial support

- `hospitals.csv`: selected records with `state == FL` and `county_fips == 12086` (Miami-Dade County). There are **38 records**, with 38 unique hospital IDs and no missing facility coordinates. All have supplied coordinates; facility types/statuses are used as recorded, not independently verified. The input has a `source` field, but no source vintage/reference date is specified.
- `tracts_fl.gpkg`, layer `tracts`: selected using `STATEFP=12`, `COUNTYFP=086`; **707 tracts** (unique GEOIDs). Source CRS is EPSG:4326. Each tract's supplied Census internal point (`INTPTLAT`, `INTPTLON`) was used; all 707 points fall within their corresponding polygon geometries.
- The tract input contains no population field. Results are per-tract point distances and the statistics below are **unweighted across tracts**—not population-weighted resident access.

## Method

For every tract internal point and every eligible facility set, I computed WGS84 ellipsoidal geodesic distance to every included facility, retained the minimum, and converted metres to kilometres and statute miles. This avoids planar distance calculations in geographic degrees. Facility count is the count of eligible input records (unique IDs in each selected set). The nearest-facility tie behavior is the first minimum in the input's record order; ties are not expected to affect distance, but an ID in the output is one selected nearest record.

Eligibility scenarios:

1. `all_recorded` — all 38 Miami-Dade records, regardless of recorded type or status (including one closed record).
2. `open_any_type` — status `OPEN`, any recorded type (37 records).
3. `open_general_acute_or_children` — status `OPEN` and type `GENERAL ACUTE CARE` or `CHILDREN` (24 records). This is a broader acute-facility inventory sensitivity, **not** confirmation that the children's facility provides general acute services.
4. `open_general_acute` — status `OPEN` and type `GENERAL ACUTE CARE` (23 records); the most restrictive included scenario here.

The categories are literal source labels. “OPEN” and type labels are not independent evidence of current operation, service scope, public eligibility, or staffed capacity.

## Results

Distances in km; summaries are across all 707 tract internal points.

| Eligibility definition | Eligible facilities | Minimum | Median | Mean | 90th percentile | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| `all_recorded` | 38 | 0.024 | 2.742 | 3.208 | 5.779 | 26.802 |
| `open_any_type` | 37 | 0.024 | 2.745 | 3.227 | 5.788 | 26.802 |
| `open_general_acute_or_children` | 24 | 0.033 | 3.149 | 3.682 | 6.858 | 33.714 |
| `open_general_acute` | 23 | 0.049 | 3.149 | 3.690 | 6.858 | 33.714 |

Moving from all records to open general-acute-only hospitals increased the nearest distance in **241 of 707 tracts**; the mean increase was **0.482 km**, median increase **0.000 km**, and largest increase **9.105 km** (tract GEOID `12086011408`). The main contrast is removal of non-general-acute facilities: restricting all recorded facilities to open status alone has comparatively little effect on nearest distances, whereas requiring general acute care changes distances in more tracts. These are descriptive point-distance sensitivities, not evidence of a population-level access disparity.

## CSV fields

One row per tract per eligibility definition (**2,828 rows**): `GEOID`, `tract_name`, tract internal point latitude/longitude, `eligibility_definition`, `eligible_facility_count`, nearest hospital ID/name/type/status, and nearest distance in km and miles. The output intentionally contains no population coverage, travel-time threshold, or capacity-adjusted score.

## QA and validation

- Confirmed unique tract GEOIDs and unique selected facility IDs; complete coordinates and non-empty scenario selections.
- Reconciled 707 tracts × 4 scenarios = 2,828 output rows; every scenario has 707 tract records and the intended facility count.
- Checked all supplied tract internal points are covered by their source tract geometry.
- Checked distances are nonnegative and nonmissing and nearest hospital IDs are present.
- Checked expected nesting invariant for every tract: distance to all recorded facilities ≤ open any type ≤ open general acute or children ≤ open general acute.
- Independently recomputed the nearest facility and WGS84 geodesic distance for every tract-scenario row from the raw input coordinates; all 2,828 selected IDs match and distances agree exactly with the nine-decimal CSV values.

## Interpretation and limitations

These are geometric distances from a single tract internal point to facility coordinate points, not road or travel-time distances. They ignore barriers, street networks, mode, congestion, facility entrances, and within-tract residential distribution. A tract's internal point is not a resident-weighted location, and unweighted tract statistics do not represent the share of people living at a given distance. The hospital inventory is restricted to records located in Miami-Dade; nearby facilities in other counties are excluded even if they might be closer to some edge tracts. The input snapshot date, completeness, facility service capability, and status accuracy are unknown. No universal distance threshold was supplied, so none is imposed. Proximity alone does not establish service availability, capacity, affordability, eligibility, quality, utilization, or clinical suitability.
