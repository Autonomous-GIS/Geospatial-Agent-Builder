# Spatial integration for county infrastructure inventories

> C2 research-supported, reusable GIScience knowledge. Specialty: spatial integration for county infrastructure inventories. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
County road stock, population and transport accessibility have different geographic supports and dates. Road centerlines are linear objects crossing borders; county polygons are reporting zones. Polygon-intersecting records are not the same measure as length physically inside each zone. Population-derived denominators affect interpretation.

## 2. Geographic reasoning
Define geographic ownership of each measure: clipping partitions territorial centerline lengths; assigning complete features to a county instead answers administrative attribution. For comparability, distinguish land area, population, developed area and route-network service; high road density does not prove high accessibility.

## 3. Method selection
Build independently auditable county summaries at a consistent geographic vintage. Keep unique road records and original line identifiers through spatial overlay, then recalculate intersection-segment lengths in a measurement-appropriate CRS. Join county populations by stable, versioned geographic keys; distinguish unavailable denominator from zero.

## 4. Tools and resources
GeoPandas clip/overlay, pyproj for metric CRS, pandas with merge validation, stored GeoPackage and CSV schemas. Use chunked geometry reads or spatial indexing when the dataset size requires it.

## 5. Domain safeguards
Avoid assigning all of a road to every county it intersects, double counting coincident duplicate centerlines, dividing by total land-and-water area without declaring it, or merging on names when stable geographic identifiers exist.

## 6. Adaptive verification and interpretation
For a nonoverlapping county partition, compare summed segment lengths with an independently clipped region-wide length, tolerating only documented numerical/edge effects. Check population key cardinality, missingness, road geometry quality and extreme ratios.

## Research provenance
- Peer-reviewed: [Boeing (2025), meaning of street-density indicators](https://doi.org/10.1111/gean.70009)
- Peer-reviewed: [Haklay (2010), volunteered road data accuracy/completeness](https://doi.org/10.1068/b35097)
- GitHub implementation: [GeoPandas overlay and file IO](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Whole intersecting line versus portion inside polygon](https://gis.stackexchange.com/questions/460955/adding-up-line-length-for-lines-that-pass-through-polygon-in-qgis)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
