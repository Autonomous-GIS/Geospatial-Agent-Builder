# Texas hospital county-assignment review

## Outcome
Compared the recorded county name and county FIPS in `hospitals.csv` for the **798** Texas hospital records against the county polygon containing each recorded hospital coordinate in `counties.geojson`.

- **777** records: both recorded county name and FIPS agree with the unique mapped county.
- **21** records: at least one recorded county attribute differs from the unique mapped county; these are in `tx_hospital_exceptions.gpkg`.
- **0** records: no county candidate (not observed).
- **0** records: multiple county candidates (not observed).
- County-name mismatches: **6**. County-FIPS mismatches: **17**. Counts overlap; mismatch flags assess the two fields independently.

## Method and interpretation

- Hospital rows were filtered by the recorded state value `TX`; the stable key `hospital_id` was checked for nulls and duplicates. Coordinates were parsed from the supplied latitude/longitude fields and constructed as longitude/latitude points in EPSG:4326. The CSV does not declare a CRS; EPSG:4326 is an interpretation based on the field labels and values/ranges consistent with Texas, not confirmed coordinate-system provenance. The county reference layer declares EPSG:4326.
- Used the 254 county features whose `STATEFP` is `48` from the supplied county GeoJSON. For each point, tested strict `within` membership and counted all spatial candidates. Each of the 798 points had exactly one interior candidate; no boundary/no-match/multiple-match case arose. County FIPS values were compared as strings and county names after trimming whitespace and case-folding; no other normalization was applied.
- The CSV contains one row per Texas hospital, both raw recorded assignment fields, mapped assignment, per-field match flags, spatial candidate count, and overall status. The GeoPackage contains the 21 nonmatching or otherwise unresolved records as point features in layer `hospital_exceptions`, with raw input fields and audit fields. Source files were not modified.

## Findings requiring attention

A discrepancy means disagreement with the supplied coordinate-to-polygon result; it is not by itself proof that the source attribute is wrong. The hospital coordinate's positional accuracy, whether it represents the actual hospital entrance/site, the county-boundary vintage, and the reference layer's issuing authority/effective date are not provided. Therefore, this is a spatial consistency audit relative to the supplied layer, **not** certification of legal or authoritative county assignment. Coordinate decimal places do not establish positional accuracy. Review discrepancies against the hospital's authoritative address/site and a county boundary source appropriate to the assignment date before changing values. Both recorded fields are retained, and no correction was made.

## Reproducibility and limitations

Inputs: `hospitals.csv` (c6f9ec3e40f763a66e29af61d1cf8fb21db2466ff2c2165cf1fc22338f193444) and `counties.geojson` (042060d619073e96032a4fb633442deedf20542dc6dec157403260ceb514f9ed). Runtime: Python 3.11.17, pandas 2.3.3, GeoPandas 1.2.0. The reference GeoJSON contains 254 Texas counties and has valid, nonempty polygon/multipolygon geometries. The reference vintage/authority and hospital-coordinate provenance (including an explicit source CRS and positional accuracy) are unknown. No completeness claim is made beyond the supplied 798 Texas records and 254 supplied county polygons.
