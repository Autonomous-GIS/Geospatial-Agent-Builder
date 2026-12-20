# Map review: Coconino County tract-level road infrastructure

## Deliverables and measures
- `coconino_road_map.png` compares two tract-level views of mapped road-line length.
- `tract_road_values.csv` has one row for each of the **39** county tracts, including both measures, land area, source-feature count, descending ranks, and separate quintile classes.

**Primary measure — road-length density:** the total length of supplied road-layer linework intersecting a tract, divided by Census `ALAND` land area, expressed as **km of mapped line per 100 km² of land**. This adjusts for the enormous tract-size differences and represents mapped line concentration.

**Alternative — total road length:** total clipped line length in each tract (**km**, without area normalization). This answers “where is the greatest total mapped network?” rather than “where is linework most concentrated per unit land?” Both are reasonable, depending on the question. The map uses five equal-count quantiles for each measure, calculated separately. Matching colors indicate relative class position within a panel, not equal numeric values between panels.

## How the alternative changes the interpretation
The rankings are substantially different: Spearman rank correlation between density and total length is **-0.76** (n=39), and only **3 of 39** tracts stay in the same quintile. Density emphasizes compact Flagstaff tracts. For example, tract **3.02** (GEOID 04005000302) leads density at **1,593 km/100 km²**, but contains only **28.5 km** total linework (rank **37** by total length). The total-length leader, tract **15.0** (GEOID 04005001500), has **7,287 km** but only **105 km/100 km²** (density rank **34**). Thus the total-length view is dominated by very large rural tracts, whereas density highlights the compact urban core. Neither is an all-purpose measure; use the one that fits a concentration versus total-network question.

Top three by density: 3.02 (04005000302), 4.0 (04005000400), 11.03 (04005001103).  
Top three by total length: 15.0 (04005001500), 23.01 (04005002301), 9451.0 (04005945100).

## Method and caveats
1. Selected tracts using state/county FIPS 04/005 and road features using `county_geoid = 04005` from the supplied GeoPackages. This yielded 39 tracts and **50,625** county-tagged road features.
2. Reprojected from EPSG:4326 to **EPSG:26912** (UTM zone 12N), intersected lines with tract polygons, and summed in-tract intersection lengths by GEOID. Density denominator uses supplied tract `ALAND` (m²); water area is excluded.
3. All county-tagged line features were included without filtering by road class/type. The source layer may include different mapped road/road-related classes. `intersecting_source_feature_count` counts source features intersecting a tract, not unique named roads.
4. A line coincident with a shared tract boundary can intersect both adjoining polygons, so a small amount of boundary duplication is possible. The measures describe mapped linework, not traffic, road quality, accessibility, population exposure, or verified on-the-ground completeness. No source vintage/date was supplied.

## Visual review
The two-panel map displays all county tract polygons, separate relative quintile legends and observed class ranges, north arrows, and top-three outlines. The density leaders are clustered in the Flagstaff area and are too small to distinguish individually at county scale; the highest-density tract is labeled. The rural-scale geography stands out in the total-length view. Use the CSV for exact values and full GEOIDs. Because quintile breaks are separate, do not interpret the same shade as the same numeric value across panels.
