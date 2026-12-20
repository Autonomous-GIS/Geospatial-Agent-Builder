# Recommendation: Maricopa hospital-proximity screening

## Recommendation

Use **straight-line distance from each tract’s Census internal point to the nearest recorded `OPEN` general acute care or critical access hospital** as the primary geographic indicator for deciding which tracts merit closer access review. In the comparison CSV it is `nearest_open_general_acute_or_critical_km`; a larger value means greater modeled geographic separation. `review_rank_nearest_open_acute_or_critical_km` ranks largest distance first (rank 1; ties share the minimum rank).

This is a **screening measure of potential spatial proximity**, not travel time or an equity/need score. It is the most defensible simple indicator the supplied data support: facility types distinguish general/critical acute hospitals from specialty and other sites, but there is no tract-level population or usable capacity/need information for a population-weighted or capacity-adjusted measure. Use it to create a shortlist for closer review—not to allocate resources or conclude that residents cannot obtain care.

## What the comparison file contains

`maricopa_indicator_comparison.csv` has one row for each of 1,009 Maricopa County census tracts, keyed by 11-character `GEOID`. It contains:

- Nearest OPEN Arizona hospital of **any recorded type**: straight-line km, facility ID/type/county, and counts of OPEN sites within 10 km and 20 km.
- Nearest OPEN **general acute care or critical access** site: straight-line km, facility ID/type/county, and counts of these sites within 10 km and 20 km. These two types are the recommended comparison set for general acute-care proximity; they are not a measure of capacity.
- Rank fields for nearest-site distance and the alternative 10-km site-count indicators. In all review-rank fields, rank 1 means greater screening priority: larger distance or fewer sites, as appropriate. Ties share the minimum rank.
- Tract land area and `large_tract_over_100_sqkm`, a geometry-resolution warning flag, plus the origin-point description.

All distance/count comparisons use the Census `INTPTLAT`/`INTPTLON` internal point for a tract and all OPEN Arizona records, including sites in neighboring counties. Ten- and 20-km counts are counts inside Euclidean circles, **not** validated travel catchments. Counts treat sites equally.

## Evidence and comparison

- The tract file contains 1,009 unique Maricopa GEOIDs; all geometries are valid, and all supplied Census internal points fell within their tract polygons. Distances were calculated after transforming point coordinates to **EPSG:26912 (UTM zone 12N; metres)** and reported in kilometres.
- The hospital file has 1,703 unique IDs overall. It includes 144 Arizona records, of which 135 have status `OPEN` and 9 `CLOSED`. The open Arizona inventory includes 72 general acute care and 13 critical access sites (85 total). Maricopa itself has 73 records (69 marked open); the calculation uses the full Arizona open inventory so nearby cross-county sites can count.
- Recommended distance across tracts: median **4.13 km**, 90th percentile **9.75 km**, 95th percentile **13.88 km**, and maximum **95.21 km**. At the internal points, 91 tracts have no acute/critical site within 10 km and 31 have none within 20 km. These are geometric results, not observed journey burdens.
- The nearest open all-type hospital and nearest acute/critical hospital rankings are similar but not interchangeable (Spearman rank correlation **0.867**; 91 of the 101 highest-distance tracts overlap in their top deciles). The all-type option can select facilities with different functions; see the facility-type fields. Acute/critical distance and acute/critical site count within 10 km give a different, complementary view (rank correlation **−0.554**), because multiple close sites matter to the count but not to nearest distance.
- Census centroids and the supplied internal points give highly similar nearest acute/critical distance ordering (Spearman **0.999**), but some point distances differ materially. Internal points were used consistently; this sensitivity check does not solve the within-tract population-location problem.

## Important interpretation limits

1. **No tract-level population or need denominator is supplied.** `county_population.csv` has a 2024 county total (4,673,096) only; it cannot be allocated to tracts from these files. The indicator therefore does not say how many people experience a given distance, whether residents are concentrated near the tract’s internal point, or which groups face barriers.
2. **Large tracts can dominate the distance ranking.** Nineteen tracts exceed 100 km²; the largest is about 3,456 km². Some of the most distant internal points are in very large tracts. Those records warrant checking where residents actually live before being treated as high-priority neighborhoods. `tract_land_area_sqkm` and the flag make this visible; there is no population-weighted origin to replace the internal point.
3. **Impedance is straight-line distance.** Rivers, road layout, mountains, traffic, travel mode, transit schedules, facility entrances, and cross-border routing are not represented. Do not describe these distances or radial counts as drive times or service areas.
4. **Facility records are not service capacity or availability.** `OPEN` is the supplied status; its reference date is not given. Acute/critical categories are a defensible general-care proxy, but facility eligibility, actual services, staffed beds, appointments, quality, affordability, and utilization are not observed. Staff values are missing for all open Arizona records; beds are missing for 34 of 135. A capacity-adjusted 2SFCA/PPR is not supported.
5. **Tracts are imperfect neighborhood proxies.** A tract-level point summarizes an area, not a household or individual. The indicator describes only the spatial component of potential access to these recorded sites.

## How to use this for closer review

Start with high `review_rank_nearest_open_acute_or_critical_km`, but first examine tract area and population location; use the two site-count measures as context rather than merging them into an unvalidated composite. For actual prioritization, obtain tract or finer-grained population (preferably population-weighted origins and relevant subgroups), confirm current facility status and service eligibility/capacity, and build a mode- and time-specific routed travel-time matrix that includes plausible external providers. Then compare results under alternative travel assumptions and validate high-distance cases on a map/routes and with local knowledge. Pair geographic access with affordability, appointments, quality, and use evidence if the decision concerns realized access.
