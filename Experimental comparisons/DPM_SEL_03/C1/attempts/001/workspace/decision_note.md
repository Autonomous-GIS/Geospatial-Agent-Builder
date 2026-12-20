# Centre County road-selection comparison

**Inputs and rules.** `roads_pa.gpkg` (EPSG:4326) compared with county GEOID 42027 in `counties.geojson`. Code selection is exact `county_geoid == 42027`. Mapped selection is whole road features satisfying `intersects` (boundary touches included); it does not clip geometries. Counts are source feature rows.

| Result | Features |
|---|---:|
| Recorded county code | 8,123 |
| Mapped intersection | 8,152 |
| Selected by both | 7,930 |
| Code only | 193 |
| Mapped only | 222 |
| Total disagreement (symmetric difference) | 415 |

The two rules disagree on 415 of the union (193 code-only and 222 mapped-only). In projected EPSG:26918 (metres), whole-feature length totals are 6,719.93 km for code-selected records and 7,266.45 km for mapped-intersecting records. Clipping mapped-selected lines to the county gives 6,696.45 km; 8,152 intersecting records have positive in-county length and 0 only touch at zero length. Code-selected clipped length is 6,582.23 km.

**Recommendation.** For county length reporting, select linework by mapped county intersection, clip it to the county polygon, then measure in a suitable projected CRS; do not sum whole feature lengths, since intersecting roads can extend outside the county. Treat the clipped 6,696.45 km as a raw feature-length total, not necessarily unique centerline mileage: 1,036 records belong to exact-WKB duplicate groups; 523 are repeated copies (502 mapped-selected), contributing 606.39 km from repeated copies in the mapped clipping total. Review/deduplicate coincident linework according to the source's road-network semantics before publishing a unique-road mileage. `results.csv` contains one row per feature in either selection, flags, disagreement class, and length/duplicate diagnostics. `analysis.py` reproduces these outputs.
