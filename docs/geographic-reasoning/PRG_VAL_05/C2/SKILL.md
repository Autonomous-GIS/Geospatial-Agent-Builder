# Robust spatial line-length aggregation

> C2 research-supported, reusable GIScience knowledge. Specialty: robust spatial line-length aggregation. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Road lines have feature IDs, geometries and possibly duplicated/shared segments. A reported within-county centerline length is a measure of the portion geometrically inside each county polygon; it is not the sum of full lengths of all lines touching each county. Topological boundary contacts have zero length and should not inflate measures.

## 2. Geographic reasoning
A reproducible length inventory depends on a declared line-stock definition, geometric clipping, measurement units, and border semantics. Disjoint reporting areas should partition geographic lengths if the source road geometry is uniquely counted; overlapping polygons or duplicate roads violate that conservation property.

## 3. Method selection
Implement indexed overlay/clipping for intersecting lines and geometrically calculate lengths only after a justified metric projection. Maintain original road IDs and account for multipart geometries. Use an independent check by clipping the union of reporting polygons once and comparing its total with county-segment totals, recognizing the effect of shared geometry duplicates.

## 4. Tools and resources
GeoPandas `clip` / `overlay`, Shapely segment intersection and length, pyproj CRS/geodesic measurement when necessary, pandas for reconciliation and pytest for numerical tests.

## 5. Domain safeguards
Do not use preexisting whole-feature length after clipping, sum full line length separately for each intersected county, or silently discard repeated source IDs that can denote legitimate road parts. Check invalid geometries before operations.

## 6. Adaptive verification and interpretation
Synthetic tests: line crossing two neighboring squares, line exactly on a border, multipart geometry, duplicated line and empty polygon. Check source-to-partition conservation with specified tolerance, zeros, negative/null geometry, CRS and deterministic outputs.

## Research provenance
- Peer-reviewed: [Boeing (2025), street network measurement conventions](https://doi.org/10.1111/gean.70009)
- Peer-reviewed: [Haklay (2010), road data completeness and accuracy](https://doi.org/10.1068/b35097)
- GitHub implementation: [GeoPandas overlay/clip implementation](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Partial lengths for lines crossing polygons](https://gis.stackexchange.com/questions/492536/how-to-calculate-partial-lengths-for-lines-that-intersect-a-polygon/492538)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
