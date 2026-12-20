import os, json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
md='''# Recommendation: Maricopa hospital-proximity screening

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
'''
(W/'recommendation.md').write_text(md,encoding='utf-8')
state={
 'objective':'Recommend and deliver a geographic indicator comparison for screening Maricopa County neighborhoods (census tracts) for closer review of access to recorded hospitals.',
 'definitions':{
   'study_geography':'Arizona census tracts where STATEFP=04 and COUNTYFP=013; 1,009 unique GEOIDs.',
   'origin':'Census internal point INTPTLAT/INTPTLON from tract layer; not population-weighted.',
   'recommended_indicator':'Straight-line distance in kilometres from tract internal point to nearest Arizona hospital record with status OPEN and type GENERAL ACUTE CARE or CRITICAL ACCESS; greater distance ranks higher for closer review.',
   'comparators':'Nearest OPEN hospital of any type; counts of OPEN any-type or general-acute/critical-access sites within 10 and 20 km; site counts are unweighted and circles are not travel catchments.'
 },
 'selected_method':'Descriptive nearest-site proximity screening plus comparison columns for facility-type scope and radial site counts. Transform WGS84 to EPSG:26912 (UTM 12N), compute planar Euclidean distances in metres and report km. Use full OPEN Arizona hospital inventory to permit cross-county sites. No population/capacity-adjusted method selected because tract-level population and comparable facility capacity are absent.',
 'inputs':[
   {'path':'tracts_az.gpkg','provenance':'Supplied read-only input','date':'No vintage stated in supplied metadata','units':'Polygons; WGS84 input CRS; includes GEOID, INTPTLAT/INTPTLON, ALAND.'},
   {'path':'hospitals.csv','provenance':'Supplied read-only input; source column references AZDHS source URL but no record vintage is specified','date':'Status reference date not supplied','units':'Site IDs, type/status, latitude/longitude; beds partly missing, staff entirely missing for open AZ sites.'},
   {'path':'county_population.csv','provenance':'Supplied read-only input','date':'population_2024','units':'County-wide persons; not allocated to tracts.'},
   {'path':'counties.geojson','provenance':'Supplied read-only input','date':'No vintage stated','units':'County boundaries; WGS84.'}
 ],
 'verified_evidence':{
   'tracts':1009,'unique_tract_ids':1009,'valid_tract_geometries':True,'internal_points_inside_tracts':1009,
   'hospital_ids_unique_all_records':True,'arizona_records':144,'arizona_open_records':135,'arizona_closed_records':9,
   'arizona_open_general_acute':72,'arizona_open_critical_access':13,'maricopa_hospital_records':73,'maricopa_open_records':69,
   'county_population_2024':4673096,'open_arizona_staff_missing':135,'open_arizona_beds_missing':34
 },
 'artifacts':['maricopa_indicator_comparison.csv','recommendation.md'],
 'completed_operations':['Inspected schemas, CRS, counts, missingness, IDs, facility type/status, and tract geometries.','Filtered Maricopa tracts using Census state/county FIPS.','Transformed tract internal points and Arizona open hospital points to EPSG:26912.','Calculated nearest distances, nearest facility IDs/type/county, radial site counts, and screening ranks.','Added tract area and >100 km2 flag to expose coarse spatial support.','Compared type scope, nearest distance vs 10 km acute-site count, and centroid vs internal-point ranking.'],
 'validation':{
   'crs_distance_units':'EPSG:26912 metres converted to kilometres; WGS84 input coordinates transformed, not relabelled.',
   'geometry':'All tract geometries valid; all selected Census internal points covered by corresponding tract polygon.',
   'ids':'1,009 unique tract GEOIDs; hospital IDs unique in input.',
   'output':'1,009 rows, stable GEOID, no missing computed metric fields.',
   'sensitivity':'Any-type vs acute/critical nearest distance rank correlation 0.867, top-decile overlap 91/101; nearest acute distance vs acute/critical count within 10 km rank correlation -0.554; centroid/internal-point nearest-distance Spearman 0.999.',
   'manual_route_validation':'Not applicable/unavailable: no network or travel-time matrix provided.'
 },
 'unresolved_assumptions':['OPEN status date and hospital dataset vintage unspecified.','Internal point does not represent where tract residents live; no tract population/need or population-weighted origin available.','General acute care/critical access is used as a general-care proxy; specialty eligibility and actual service/capacity not validated.','Straight-line distance omits mode, route barriers, traffic, and time.','19 tracts exceed 100 km2; distant values in large tracts must be reviewed against actual populated locations.'],
 'next_action':'Use the delivered measure only as a geographic screening shortlist. Obtain fine-scale population/need, current validated service/capacity inventory, and mode/time-specific routing before operational prioritization.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print('wrote',[(p.name,p.stat().st_size) for p in [W/'recommendation.md',W/'skill_task_state.json',W/'maricopa_indicator_comparison.csv']])