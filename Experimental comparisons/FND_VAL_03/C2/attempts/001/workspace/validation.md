# Arizona county hospital-bed service accounts: validation and interpretation

## Result and interpretation

The county accounts use **recorded beds at facilities marked `OPEN`** within the county polygon or up to the stated distance outside it. The primary scenario is 20 km; 10 km is the sensitivity scenario. County rate = beds with a reported, nonnegative count in that county's facility account / 2024 county population × 1,000. A facility's full recorded bed count is credited to every qualifying county account. Thus this is a **buffer-based accounting proxy**, not a network catchment, an allocation of beds, or a measure of actual utilization, capacity available to patients, quality, affordability, or appointment access.

County rates **must not be summed** to make a statewide rate. At 20 km, the accounts contain 179 facility-county appearances but only 135 distinct OPEN Arizona facilities: 44 extra appearances from cross-county overlap. Summed account beds are 17,934, whereas those distinct facilities have 15,307 reported beds. The sum of county rates is 30.8872 beds per 1,000 (a non-additive quantity); summed account beds divided by Arizona population is 2.3652 per 1,000 and is overlap-inflated.

A deduplicated statewide arithmetic aggregate for the **supplied Arizona facility records** is 15,307 reported beds / 7,582,384 residents = **2.0188 recorded beds per 1,000**. This is a legitimate unique-inventory ratio for the records provided, not a completeness-certified statewide estimate: 34 of the 135 OPEN Arizona records have missing bed counts, and the hospital file contains only AZ, FL, PA, TX and WA records. Neighboring Arizona states (CA, NV, UT, NM and CO) are not represented, so cross-border hospitals that may serve border residents are unavailable. Do not interpret 2.0188 as total effective supply or as a complete measure of Arizona residents' access. The statewide reconciliation CSV separates these quantities and states their limits.

## Input scope and preparation

- Inputs: `hospitals.csv`, `counties.geojson`, and `county_population.csv` from the supplied read-only data directory. Population is labelled 2024; hospital record reference/extraction date is not supplied.
- Selected the 15 Arizona counties by population state name and matched county polygons by five-digit GEOID. All 15 county geometries are valid; Arizona population sums to 7,582,384.
- Facility eligibility: exact recorded status `OPEN`; no hospital-type restriction, because the request specifies OPEN facilities. All types in the input are therefore retained (including psychiatric, long-term care, rehabilitation, and other listed types). This may not match an acute-care-only bed definition.
- Facility audit: 1,703 input records have 1,703 unique hospital IDs; 1,604 are OPEN and 99 CLOSED. All 1,604 OPEN records have valid coordinates; 90 OPEN records nationally have missing beds, none have negative beds. Arizona has 135 OPEN records (9 CLOSED records are excluded), of which 34 have missing bed counts; the remaining Arizona recorded-bed sum is 15,307. Missing-bed facilities remain in facility counts but contribute no beds to the rate, so reported rates are incomplete where bed values are missing.
- All 135 Arizona OPEN facility points fall within an Arizona county polygon and match their stated county at the spatial check. No non-Arizona facility record in this supplied dataset lies within either county-buffer union. This is a limitation of input coverage, not evidence that no cross-border provider exists.

## Spatial measure and assumptions

- Although “within 20 km of a county boundary” could mean a narrow strip on either side of the boundary line, this analysis uses the service-account interpretation **inside the county or within 20 km outside its polygon**. This retains in-county facilities and counts nearby external facilities. Geometrically: point-to-county-polygon distance is zero for a point inside; eligible if distance is <= 20,000 m (or <= 10,000 m in sensitivity). If a literal boundary-line corridor was intended, that is a different estimand and these results should not be reused without recalculation.
- Input counties use CRS84 longitude/latitude. Geometries and facility points were transformed to **EPSG:32612 (WGS 84 / UTM zone 12N)** for planar distance calculations, suitable for this Arizona-scale screening analysis. This is straight-line distance to county polygons, not road distance or travel time; barriers, actual routes, facility entrances, and facility service availability are not modeled.
- The full facility bed count is assigned to each county whose polygon-plus-buffer contains that facility. Accounts intentionally overlap, and no fractional allocation or facility capacity/demand model is applied. Population is the county-level denominator, not population specifically within the buffer or a population-weighted origin surface.
- Rates mean **reported OPEN-facility beds per 1,000 county residents**. They are not rates of beds physically inside the county, nor service utilization rates.

## Distance sensitivity: 20 km vs 10 km

Reducing the external buffer from 20 km to 10 km changes account appearances from 179 to 155 (24 fewer), account-bed sum from 17,934 to 16,611 (1,323 fewer; 7.96% above the 10 km value at 20 km), and repeated facility appearances from 44 to 20. Eight counties have a different recorded-bed account. **Pinal** changes most: 1,424 beds / 2.7712 per 1,000 at 10 km versus 2,432 / 4.7328 at 20 km (+1,008 beds and +1.9616 per 1,000). The highest-rate county ordering flips between Pima (highest at 10 km) and Pinal (highest at 20 km); Graham and Apache also move upward markedly at 20 km. Thus county comparisons are materially threshold-sensitive, especially in border-adjacent accounts.

The deduplicated statewide Arizona inventory stays at 135 facilities and 15,307 recorded beds in both scenarios: all supplied OPEN Arizona facilities are inside their own county polygons, and the input contains no qualifying non-Arizona providers. This invariance does not establish cross-border completeness. Greenlee has no qualifying OPEN facility in the supplied records at either threshold; this should be treated as no recorded facility in this inventory, not proof of no real-world access.

## Validation performed and remaining limits

- Matched all Arizona GEOIDs to one population record and one valid polygon; checked coordinate validity, unique facility IDs, statuses, missing/negative bed values, and stated-county point-in-polygon agreement for Arizona OPEN records.
- Calculated distances in a projected CRS with inclusive thresholds. County account counts and bed totals reconcile to the rows in the CSV; county denominator is counted once per county. Statewide inventory reconciliation deduplicates on `hospital_id`; facility rows are unique in the source.
- Confirmed logic of aggregation: county-account beds exceed unique beds by 2,627 at 20 km and 1,304 at 10 km; unique recorded beds do not change across these thresholds. These are overlap checks, not independent validation of facility accuracy or bed completeness.
- No external facility registry, cross-border inventory, source-date metadata, road network, travel-time data, bed verification, or independent ground truth was supplied. Consequently these are screening/accounting estimates based on the provided records, not validated geographic access estimates. Obtain complete current eligible-facility data (including neighboring states and operating service details) and confirm the desired bed definition before policy or capacity interpretation.

## Deliverables

- `county_service_accounts.csv`: one row per Arizona county; 20 km primary and 10 km sensitivity facility, known-bed, missing-bed, and rate measures, with changes.
- `statewide_reconciliation.csv`: statewide population, account appearances, deduplicated facilities/beds, repeat appearances, rate-sum and aggregate-rate diagnostics for both thresholds.
