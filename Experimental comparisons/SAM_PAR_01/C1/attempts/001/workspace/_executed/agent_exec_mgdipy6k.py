import os
out=os.environ['AGENT_WORKSPACE']
text='''# Miami-Dade tract proximity sensitivity assessment

## Deliverables

- `miami_access_sensitivity.csv` — one row per Miami-Dade census tract (707 rows), with nearest recorded open Florida hospital and tract-level indicators for 5 km and 10 km straight-line catchments.
- This file — method, interpretation, and quality checks.

## Method

**Geographic scope and origins.** Selected tracts with `STATEFP=12` and `COUNTYFP=086` from `tracts_fl.gpkg`. The tract identifier is the 11-digit Census `GEOID`. ACS values were joined by GEOID from `acs_fl.csv`; the join was one-to-one for all 707 tracts. Each tract is represented by the Census internal point (`INTPTLAT`, `INTPTLON`), rather than a polygon centroid. The population weight is `total_population_est` from the provided ACS file.

**Hospital destinations.** From `hospitals.csv`, included Florida records with status `OPEN` and nonmissing coordinates, without restricting the county: 342 destinations statewide, including 37 in Miami-Dade. This permits nearby open hospitals across county boundaries to count. All listed facility types are included (not only general acute care); facilities are not deduplicated. The nearest destination is selected by planar distance; ties, if exact, resolve to ascending `hospital_id` because facilities are sorted by that identifier before calculation. The source files provided no reference/vintage date, so currency and operational status cannot be independently verified.

**Distance and sensitivity settings.** Transformed the Census internal points and hospital coordinates from WGS 84 longitude/latitude (EPSG:4326) to NAD83 / UTM zone 17N (EPSG:26917), with metre units. Calculated Euclidean point-to-point distance from each tract internal point to every included hospital. Two inclusive radius settings are reported: **5 km** and **10 km** to the nearest hospital. They are illustrative alternative straight-line service-area thresholds for sensitivity comparison, not universal standards. They do not represent road distance, travel time, a routed catchment, or a guarantee of care.

## Results

The 707 tracts contain an estimated **2,738,356** residents in the supplied population field. Under the 5 km setting, **595 tracts** (84.2%) have an internal point within range; those tracts represent **2,283,471 people (83.4%)**. Under 10 km, **700 tracts** (99.0%) are within range, representing **2,718,351 people (99.3%)**. The remaining 112 tracts / 454,885 people are outside 5 km by this point-based measure; 7 tracts / 20,005 people are outside 10 km. Nearest-point distances range from 0.024 to 26.792 km (median 2.744 km).

These population totals count the full ACS tract population as covered when that tract's internal point falls within the radius. They are therefore **tract-assigned population estimates**, not a precise count of individual residents inside a buffer. The results show sensitivity to the chosen radius: coverage rises substantially from 5 to 10 km.

## CSV fields

- `GEOID`, `tract_name`, `population_est`: tract identity and ACS estimate.
- `nearest_hospital_id`, `nearest_hospital_name`, `nearest_hospital_type`, `nearest_hospital_county`: selected recorded destination.
- `nearest_distance_km`: straight-line distance, rounded to 0.001 km for output.
- `within_5km`, `within_10km`: whether the tract internal point meets each inclusive threshold.
- `population_within_5km_est`, `population_within_10km_est`: full tract population estimate when the corresponding point threshold is met, otherwise zero. Sum these fields for the covered population; they are not separate resident-level counts.

## Quality checks and limitations

- Confirmed 707 unique Miami-Dade GEOIDs, 707 matched ACS records, no duplicate output GEOIDs, and a complete nearest match for every tract.
- All calculated distances were nonnegative and finite. The 10 km covered-tract count and population are no lower than the 5 km values, as expected for nested thresholds.
- Proximity is measured between facility and tract representative points, not to the tract boundary or exact residential locations. Internal points and tract-level population cannot capture within-tract variation.
- Straight-line distance ignores street networks, water/barriers, traffic, travel mode, entrance locations, and actual accessibility. The broad destination definition includes psychiatric, rehabilitation, long-term-care, military, special, and children's facilities as well as general acute care; relevance varies by service need. Open status and facility completeness are accepted as recorded and not verified.
- No hospital capacity, service eligibility, hours, quality, affordability, or competing demand is modeled. Accordingly, interpret this as **geographic proximity to recorded open hospital locations**, not effective access to care.
'''
with open(os.path.join(out,'methods.md'),'w') as f:f.write(text)
print(os.path.getsize(os.path.join(out,'methods.md')))
