# Nearest-facility computation and spatial testing

> C2 research-supported, reusable GIScience knowledge. Specialty: nearest-facility computation and spatial testing. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Distance-to-nearest is defined by a geometry model, eligible destination universe, cost metric, and origin choice. A nearest-geometry search returns a result for candidate geometries, not necessarily a unique institution. Geographic CRS units, coordinate order and tie handling can silently cause plausible but incorrect results.

## 2. Geographic reasoning
When implementations disagree, ask whether they used distinct origin proxies, planar versus geodesic distance, different projections, missing cross-border facilities, or different filters. Computational differences may therefore represent conceptual differences, not only coding bugs. An apparently stable nearest-site rank can conceal low geographic validity.

## 3. Method selection
Separate candidate generation from exact distance evaluation, keeping stable source facility IDs; only use index results as sufficient after verifying nearest semantics. Compare indexed distances to a small direct calculation under the same CRS and candidate set. If planar distortion is material, use a suitable projection or geodesic method; routed travel requires network data.

## 4. Tools and resources
GeoPandas `sjoin_nearest`, Shapely STRtree and `nearest_points`, PyProj Transformer/Geod, pytest parameterized fixtures, NumPy for numeric tolerances.

## 5. Domain safeguards
Do not assign a CRS in place of a coordinate transformation, assume first row returned by a tied nearest join is the canonical facility, or treat missing results as infinite geometric distance without assessing search bounds.

## 6. Adaptive verification and interpretation
Test inside/outside-boundary origins, duplicate and equidistant destinations, known short distances, empty facility sets and degrees-versus-meters failure. Audit stable key multiplicity, coordinate extents and the distribution of residual distance discrepancies.

## Research provenance
- Peer-reviewed: [Guttman (1984), spatial index behavior](https://doi.org/10.1145/602259.602266)
- Peer-reviewed: [Luo & Wang (2003), differing accessibility estimands](https://doi.org/10.1068/b29120)
- GitHub implementation: [GeoPandas nearest-join implementation and tie semantics](https://github.com/geopandas/geopandas/blob/main/geopandas/tools/sjoin.py)
- GIS Stack Exchange practice discussion (non-authoritative): [GeoPandas nearest examples and projection](https://gis.stackexchange.com/questions/222315/finding-nearest-point-in-other-geodataframe-using-geopandas/301935)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
