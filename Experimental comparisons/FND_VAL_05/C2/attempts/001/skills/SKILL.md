# Geographic scale and hospital-access assessment

> C2 research-supported, reusable GIScience knowledge. Specialty: geographic scale and hospital-access assessment. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
An administrative count of facilities is an aggregate summary, while proximity is a spatially varying origin-to-destination relationship. Ecological fallacy and the modifiable areal unit problem arise when within-area variation is hidden by administrative aggregation. Census tracts represent geographic supports, not uniform individual travel experiences.

## 2. Geographic reasoning
The validity of a county-level statistic depends on the claim. It can describe recorded facilities attributed to that county but cannot establish equitable spatial reachability or service sufficiency within it. A small county facility count may coexist with nearby cross-border services; an apparently well supplied county can retain isolated tracts.

## 3. Method selection
Compare an explicit county count with a distribution of tract-level nearest eligible facility distances, optionally weighted by population. Choose point representation carefully; distances from a polygon edge, centroid or population-weighted origin answer different questions. If route travel is unsupported, name the result geometric proximity.

## 4. Tools and resources
GeoPandas/PyProj with appropriate CRS and a nearest-neighbor spatial index, Pandas for quantiles and weighted summaries, conditional OSMnx when valid routing data are available.

## 5. Domain safeguards
Do not infer individual access from county counts, treat county borders as travel barriers, or double-count population after spatial joins. Report tracts with no eligible origin attributes separately.

## 6. Adaptive verification and interpretation
Reconcile administrative site count, check cross-border candidates and survey coverage; show tails as well as averages, examine location proxy sensitivity and record whether output demonstrates geometry only or true access.

## Research provenance
- Peer-reviewed: [Openshaw (1984), ecological fallacy in areal census data](https://doi.org/10.1068/a160017)
- Peer-reviewed: [Luo & Wang (2003), healthcare access](https://doi.org/10.1068/b29120)
- GitHub implementation: [GeoPandas nearest joins](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Nearest-point projection and tie behavior](https://gis.stackexchange.com/questions/222315/finding-nearest-point-in-other-geodataframe-using-geopandas/301935)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
