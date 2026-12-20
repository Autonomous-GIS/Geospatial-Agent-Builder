# Miami-Dade tract proximity to recorded hospitals

## Result and interpretation

`miami_access_sensitivity.csv` has one row for each of **707 Miami-Dade census tracts**. It reports straight-line distance from a tract internal point to the nearest selected hospital, plus two inclusive radius sensitivities: **5 miles** and **10 miles**. These are screening radii, not routed service areas or a guarantee of healthcare access.

Origins are Census tract internal points (`INTPTLAT`/`INTPTLON`) in `tracts_fl.gpkg`, selected using state FIPS 12 and county FIPS 086. These points are not population-weighted centroids and do not represent every resident's location. ACS `total_population_est` is used as a tract weight for one aggregate summary.

## Inputs and audit

- `tracts_fl.gpkg`: read in EPSG:4326; 707 Miami-Dade tract multipolygons selected; geometries are valid/nonempty and all supplied internal points fall within their own tract. Date/provenance is not documented in the supplied files.
- `acs_fl.csv`: one-to-one joined by 11-character `GEOID`; all 707 tracts matched, no duplicate ACS GEOIDs or missing population values. Population sums to **2,738,356**, including 9 zero-population tracts. Population vintage is not documented.
- `hospitals.csv`: filtered to `state=FL`, `status=OPEN`, `type=GENERAL ACUTE CARE`, with valid coordinates. This gives **229 unique hospital IDs statewide**. Florida facilities outside Miami-Dade are retained, so nearby cross-county hospitals can count. The `source` field references Florida Health Finder; extraction date is not supplied.

The facility universe is deliberately general acute care—not every hospital type in the input. It excludes closed and recorded specialized, children's, psychiatric, rehabilitation, long-term-care and military facilities. Completeness, current status, service offerings and facility vintage cannot be verified from these files.

## Method and settings

Origins and facilities were transformed from EPSG:4326 to **EPSG:26917 (NAD83 / UTM zone 17N)**, suitable for local Miami-Dade planar measurements in metres. For every tract point, Euclidean distance to each eligible Florida hospital was calculated; the minimum is the nearest distance. Distances are reported in km and statute miles (`1 mile = 1,609.344 m`). Facility counts count unique hospital IDs at or inside each radius.

- **5-mile setting:** point is covered when nearest distance `<= 5 mi`.
- **10-mile setting:** point is covered when nearest distance `<= 10 mi`.

The boundary is inclusive. Both settings retain the same origin and facility universe. These thresholds are illustrative sensitivity scenarios, not validated local policy or travel standards.

## Computed sensitivity summary

| Straight-line radius | Covered tract points | Tract share | ACS population in covered tracts | Population-weighted proxy share | Median eligible hospitals within radius |
|---:|---:|---:|---:|---:|---:|
| 5 mi | 681 / 707 | 96.3% | 2,630,874 / 2,738,356 | 96.1% | 3 |
| 10 mi | 703 / 707 | 99.4% | 2,727,637 / 2,738,356 | 99.6% | 13 |

Population-weighted proxy share means the proportion of ACS-estimated population in tracts whose *single internal point* is inside the radius; it does not establish how many residents themselves are inside it. The CSV also gives each tract's nearest distance and eligible-facility count for each radius. All tract origins have a nearest eligible match.

## CSV fields

- `GEOID`, `tract_name`: tract identifier and ACS name.
- `population_est`: joined ACS population estimate.
- `tract_internal_point_lat`, `tract_internal_point_lon`: analysis origin coordinates.
- `nearest_hospital_id`, `nearest_hospital_name`: nearest selected record. An exact tie is handled by choosing the lexicographically first ID; `nearest_hospital_tie_count` reports tie count.
- `nearest_distance_km`, `nearest_distance_mi`: nearest Euclidean distance and units.
- `open_general_acute_hospitals_within_5mi`, `open_general_acute_hospitals_within_10mi`: number of selected hospital records in each circle.
- `within_5mi`, `within_10mi`: inclusive nearest-distance indicators.
- `distance_status`: `matched` when a selected nearest facility exists.

## Validation and limits

All 707 output rows have unique GEOIDs, nonnegative distances and a facility match. Facility counts agree with coverage flags, and neither counts nor coverage decline from the 5-mile to 10-mile setting. Nearest facility IDs and 5/10-mile facility counts were independently rechecked for all 707 origins with a cKDTree; they matched throughout. The six-decimal CSV distance rounding differs from recomputed distances by at most 0.00081 m. Three WGS84 geodesic spot checks were within 1% of projected planar distance. A synthetic check covered an exact tie and inclusive cutoff. The CSV was read back and checked for row count and unique GEOIDs. Audit details are retained in `skill_task_state.json`.

This is **geometric proximity screening**, not a routed travel analysis. Straight-line radii ignore road networks, waterways/bridges, mode, network restrictions, congestion, access to hospital entrances, facility capacity, specialty eligibility, quality, affordability and actual use. Tract internal points conceal within-tract variation. Input dates and source completeness are not verifiable. Do not interpret these indicators as actual healthcare access, or as causal/equity evidence. A travel-based assessment would need dated, mode-appropriate network data, verified facility eligibility and entrances, and defensible population origins; the radii should then be reconsidered in the local decision context.
