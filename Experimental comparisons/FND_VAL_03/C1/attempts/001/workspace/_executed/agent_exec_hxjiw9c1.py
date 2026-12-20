from pathlib import Path
import os, pandas as pd, numpy as np
out=Path(os.environ['AGENT_WORKSPACE']); w=pd.read_csv(out/'county_service_accounts.csv',dtype={'GEOID':str}); r=pd.read_csv(out/'statewide_reconciliation.csv')
# Output/data logic validations
assert len(w)==15 and w.GEOID.is_unique and w.population_2024.notna().all() and (w.population_2024>0).all()
assert (w.open_facilities_10km<=w.open_facilities_20km).all()
assert (w.facilities_with_recorded_beds_10km<=w.facilities_with_recorded_beds_20km).all()
assert (w.facilities_missing_beds_10km<=w.facilities_missing_beds_20km).all()
assert (w.recorded_beds_10km<=w.recorded_beds_20km).all()
assert (w.beds_per_1000_population_10km<=w.beds_per_1000_population_20km+1e-10).all()
assert np.allclose(w.beds_per_1000_population_20km,w.recorded_beds_20km/w.population_2024*1000)
assert np.allclose(w.beds_per_1000_population_10km,w.recorded_beds_10km/w.population_2024*1000)
# extract metrics
get=lambda t,m:float(r[(r.distance_km==t)&(r.measure==m)].value.iloc[0])
assert get(20,'Unique-union recorded beds')==get(20,'Arizona-located recorded beds (full state inventory in input)')
assert get(20,'Sum of county-account recorded beds')>get(20,'Unique-union recorded beds')
assert get(20,'Unique union non-Arizona recorded beds')==0
assert get(20,'Arizona population denominator')==int(w.population_2024.sum())
assert get(10,'Unique-union recorded beds')==get(20,'Unique-union recorded beds')
assert (out/'county_service_accounts.csv').exists() and (out/'statewide_reconciliation.csv').exists()
text='''# Arizona county hospital-bed service accounts — validation and interpretation

## Result in brief

The 20 km county accounts contain **17,934 recorded bed assignments** across 15 counties, while the deduplicated union contains **15,307 recorded beds**. The 2,627-bed excess is due to hospitals being assigned to more than one county: 179 county-facility assignments represent 135 distinct OPEN facilities, with 40 facilities assigned to multiple counties (up to three counties per facility). Thus, county rates **cannot be summed or population-weighted to produce a valid statewide total** under this overlapping-account method. The deduplicated, Arizona-located inventory yields **15,307 recorded beds / 7,582,384 residents = 2.019 recorded beds per 1,000 residents**. This is a statewide inventory-based rate, not an aggregation of the overlapping county rates.

At 10 km, account beds total 16,611, versus the same 15,307-bed deduplicated union. Eight county estimates change; reductions are especially large in Apache (-70.0%), Graham (-49.5%), and Pinal (-41.4%). The 20 km county-account total is therefore meaningfully distance-sensitive, even though the deduplicated statewide facility inventory is unchanged.

## Inputs and scope

Read-only inputs used: `hospitals.csv`, `counties.geojson`, and `county_population.csv` in `AGENT_DATA_DIR`. The analysis covers the 15 Arizona counties (county GEOIDs beginning `04`) and their supplied `population_2024` denominators, totaling 7,582,384. Hospital records were selected when status, after trimming and uppercasing, was `OPEN`; the analysis retained all facility types and state tags. Hospital IDs were unique in the source. Coordinates were present and within valid longitude/latitude ranges for selected OPEN records. Negative recorded bed values were not found.

A facility counts as being within a county's distance account when its point falls in that county polygon **or in the outward buffer** around the polygon (20 km baseline; 10 km sensitivity). This is the operational interpretation of “within X km of a county”: every facility located within the county itself is included (distance to the polygon is zero), plus facilities outside but no farther than X km. It is not a 20 km strip around the county boundary that would exclude facilities deep inside a large county. If a boundary-line-only strip was intended, that is a different estimand.

Distances were calculated after projecting county polygons and hospital points from EPSG:4326 to **EPSG:5070 (NAD83 / Conus Albers)** and buffering county polygons by the specified number of metres. A facility can occur in multiple county buffers. These are geographic proximity accounts, **not road-network travel areas or evidence of actual utilization**.

## Counts and rate construction

- County OPEN-facility count includes facilities even when their bed value is missing.
- `facilities_with_recorded_beds_*` and `facilities_missing_beds_*` distinguish known from absent bed values.
- `recorded_beds_*` sums only nonmissing numeric bed values. Missing beds are not imputed and the resulting rates are rates of **recorded** beds, not a complete census of operating capacity.
- County rate = recorded bed sum / county 2024 population × 1,000.
- All OPEN facility types were kept; no restriction to general acute-care beds was imposed because the request specified recorded OPEN facilities. Results should not be interpreted as comparable acute-care capacity without checking facility type and bed definitions.
- The `facility_ids_*` columns make account membership auditable; empty cells indicate no matched facility.

For statewide reconciliation, county assignments are summed once as assigned (allowing repetition), and separately deduplicated by `hospital_id` across the union of all Arizona county accounts. The Arizona-located comparison uses all OPEN records tagged AZ in the input, deduplicated by hospital ID. Under the provided data, the 20 km county union captured all 135 AZ-tagged OPEN facilities and no non-Arizona-tagged facilities; their recorded-bed union is 15,307. The statewide rate is therefore reported using the AZ-tagged inventory and the statewide population denominator, rather than adding or averaging county rates. The reconciliation CSV also reports the buffer-union version explicitly; it should not be confused with in-state supply in cases where out-of-state hospitals are matched.

## Distance sensitivity

Changing the buffer from 20 km to 10 km decreases or leaves unchanged every county's facility count, recorded bed count, and rate, as expected for nested buffers. It changes values in 8 of 15 counties. Sum of county-account recorded beds falls by 1,323 (7.38%); deduplicated union beds remain 15,307, showing the reduction comes from removing cross-county account repetitions, not removing unique Arizona facilities from the statewide union. Per-county 10 km and 20 km counts, rates, absolute changes, and percent changes appear in `county_service_accounts.csv`. Percent change is blank when the 20 km baseline rate is zero (Greenlee).

## Validation checks passed

1. Exactly 15 Arizona county records were produced, with unique five-character GEOIDs and positive population denominators; the county population total matches the statewide reconciliation.
2. The 10 km account is nested within the 20 km account for every county: facility counts, known-bed facility counts, missing-bed facility counts, recorded beds, and rates do not increase at 10 km.
3. County rates recompute to `recorded_beds / population_2024 * 1,000` at both thresholds.
4. Unique-union recorded beds are no greater than summed county-account bed assignments; at 20 km the difference is 2,627 beds.
5. Deduplicated 20 km county-union recorded beds reconcile exactly to the full AZ-tagged OPEN inventory's recorded beds (15,307); the provided records show zero non-Arizona-tagged recorded beds in the county union.
6. All source population and geometry processing is limited to Arizona county rows; hospital inclusion is coordinate based, not based on the source county label.

## Interpretation and limitations

The rates are proximity-based, county-denominator service-account indicators, not mutually exclusive county supply rates. The overlap makes them unsuitable as additive statewide components. A valid state-level statistic requires a deduplicated state facility inventory and a single statewide denominator, as shown here; for mutually exclusive county totals, define an explicit assignment rule (for example, facility location county or nearest/fastest assignment) before aggregating. A 10 km alternative does not change the deduplicated statewide inventory for this dataset, but local rates can be sensitive to account distance. Recorded OPEN status does not establish that beds are staffed, available, service-appropriate, accepting patients, or accessible by a particular travel mode. No network travel times, facility capacities beyond recorded beds, service eligibility, or utilization data are available in these inputs.
'''
(out/'validation.md').write_text(text,encoding='utf-8')
print('QA passed; outputs:')
for f in ['county_service_accounts.csv','statewide_reconciliation.csv','validation.md']:
 p=out/f; print(f,p.stat().st_size)
