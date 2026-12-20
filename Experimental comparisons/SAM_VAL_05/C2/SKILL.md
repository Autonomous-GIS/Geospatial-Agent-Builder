# Spatial autocorrelation and neighborhood sensitivity

> C2 research-supported, reusable GIScience knowledge. Specialty: spatial autocorrelation and neighborhood sensitivity. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Global Moran's I tests overall spatial association of an attribute under specified spatial weights and an appropriate null model; local indicators address location-specific association and require care with multiple tests. A geographic variable's observed autocorrelation depends on zoning, spatial scale and the neighborhood graph; discontiguous areas and islands affect weights.

## 2. Geographic reasoning
Contiguity is meaningful for shared-border processes; distance-band or k-nearest weights may better represent geographic interaction where polygons differ greatly in size. Neither is universally correct, and a statistically significant global statistic does not reveal which tracts form meaningful hotspots.

## 3. Method selection
Choose a weight matrix as part of the scientific model, decide binary or row-standardized weights and island policy, and use permutation-based inference where appropriate. Compare a reasonable alternative weight rule and report effect sizes and null distributions, not p-values alone.

## 4. Tools and resources
PySAL `libpysal` for Queen/Rook/KNN and distance weights, `esda` for Moran and Local Moran, geopandas for aligned spatial indices, NumPy/pandas for valid raster-derived tract rates.

## 5. Domain safeguards
A Moran statistic computed with wrong row order is invalid despite apparently plausible values. Do not treat multiple local tests without adjustment as definitive. A non-significant result is not evidence of spatial independence when sample size/power is low.

## 6. Adaptive verification and interpretation
Check geometry IDs and weights index alignment, self-neighbors, row normalization and disconnected units; repeat with second weights and permutation seed. Distinguish uncertainty of measured land cover from sampling variability of the spatial test.

## Research provenance
- Peer-reviewed: [Anselin (1995), local indicators of spatial association](https://doi.org/10.1111/j.1538-4632.1995.tb00338.x)
- Peer-reviewed: [Rey & Anselin (2007), PySAL methods](https://doi.org/10.52324/001c.8285)
- GitHub implementation: [PySAL esda and global/local statistics](https://github.com/pysal/esda)
- GIS Stack Exchange practice discussion (non-authoritative): [Moran's I weights and normalization examples](https://gis.stackexchange.com/questions/414680/morans-i-statistical-significance-with-spdep-mc-moran-function)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
