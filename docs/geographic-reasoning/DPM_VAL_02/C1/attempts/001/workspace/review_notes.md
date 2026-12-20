# Texas hospital county-assignment audit

## Result

Compared the recorded county and county FIPS for **798 Texas hospital records** against county polygons in the supplied `counties.geojson`. The audit found **21 exception records** and **777 records matching on both county name and FIPS**.

| Audit status | Records |
|---|---:|
| `COUNTY_FIPS_MISMATCH` | 15 |
| `COUNTY_NAME_MISMATCH` | 4 |
| `MATCH` | 777 |
| `NAME_AND_FIPS_MISMATCH` | 2 |


There were **6** single-map records whose county name did not match and **17** whose county FIPS did not match. These categories overlap. **19** records had a recorded county name that did not agree with the county identified by its recorded FIPS in the supplied county reference. This internal inconsistency is diagnostic; it is not a separate count of mapped-assignment exceptions.

## Method

- Filtered `hospitals.csv` to `state == TX`; kept one audit row per source hospital.
- Treated the CSV `longitude`/`latitude` fields as geographic coordinates in WGS 84 / CRS84, consistent with the county GeoJSON's declared CRS84. Coordinate columns are present for all Texas records. This is an assumption because the CSV itself has no CRS metadata.
- Matched hospital points to Texas county polygons using `intersects`, which includes points on polygon boundaries. Each record had exactly one spatial match; no unmatched or multiple-match records were found.
- Compared county names after trimming outer whitespace and case-folding. Compared county FIPS as five-character strings against GeoJSON `GEOID` values. No fuzzy name matching or automatic correction was applied.
- The supplied Texas county reference contains 254 county polygons; all supplied county geometries are valid and non-empty. No external or independently authoritative county boundary/hospital source was available, so findings are relative to the supplied files and coordinate assumption.

## Deliverables

- `tx_hospital_county_audit.csv`: all Texas source records, recorded and mapped county attributes, match indicators, audit status, and diagnostic details.
- `tx_hospital_exceptions.gpkg`: point features for records where either the recorded county name or recorded county FIPS disagrees with the mapped county; layer `hospital_exceptions` (EPSG:4326).

The source files were read only. Exceptions are reported, not repaired. `MATCH` means both recorded county name and FIPS agree with the unique spatial assignment; it does not independently establish the positional accuracy of the hospital coordinates or the authority of the source records.
