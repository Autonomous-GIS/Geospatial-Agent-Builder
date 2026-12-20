# Decision note: Centre County recorded OPEN hospital beds

**Estimate: 438 recorded beds / 159,805 residents × 1,000 = 2.741 beds per 1,000 residents** (2024 population denominator). This is a recorded-capacity ratio, not staffed or currently available beds, occupancy, or access.

## Inclusion and calculation

The numerator includes every Pennsylvania hospital record marked `OPEN` whose reported county FIPS is Centre (42027) **or** whose longitude/latitude falls within Centre County in `counties.geojson`; candidate records are counted once. All three candidates meet both location tests and have numeric `beds`: 260 general acute care, 105 psychiatric, and 73 rehabilitation beds (438 total). No facility-type filter was applied. The population is Centre County's `population_2024` value in `county_population.csv` (n=159,805).

## Incomplete records and geography

No Centre candidate has a missing `beds` value; none is imputed. Each Centre record has a missing `staff` field, so the source does not establish staffed-bed capacity. To make missingness auditable, the CSV also lists all 20 Pennsylvania `OPEN` records with missing `beds` as excluded diagnostic rows (not assigned to Centre unless the county test says so); they contribute zero, not an assumed zero capacity. Reported county FIPS was checked against point-in-polygon county assignment for all 279 Pennsylvania records. There are 12 discrepancies statewide, but **zero among Centre candidates**. All discrepancies are retained in the account as diagnostic-only rows; reported county alone does not override the Centre spatial test.

## Limitations

Facility record date/reference period is not supplied. `beds` is treated as recorded beds because the source does not document a more specific capacity definition; absent staffed-bed data means this must not be described as operational capacity. Results depend on listed facilities, coordinates, county boundaries, and the supplied 2024 resident population. The CSV's facility rows show inclusion decisions and contributions; its `SUMMARY` row states the final estimate.
