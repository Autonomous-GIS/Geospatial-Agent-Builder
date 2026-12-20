# Environmental monitoring and land-cover cartography

> C2 research-supported, reusable GIScience knowledge. Specialty: environmental monitoring and land-cover cartography. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A monitor point depicts a sampled instrument location, while land-cover pixels depict categorical ground-surface classification; these sources have different spatial supports, time scales and uncertainties. Empty space between sites is not evidence of clean air. Environmental thematic maps must distinguish measured from modeled geography.

## 2. Geographic reasoning
Use coordinated maps to show where monitors are, how dense or sparse their coverage is, and what land-use settings they sample. A buffer around a site shows a descriptive neighborhood, not a physically valid pollution dispersion field; display land-cover context rather than imply a causal relation between measured concentrations and developed land.

## 3. Method selection
Map points and their summarized measured values directly where observation support is adequate. If interpolating, require a documented spatial process, sufficient monitor coverage and validation; otherwise leave unobserved regions unestimated. For categorical land cover use qualitative colors/legends, and for PM2.5 point values use a perceptually ordered scale with honest units and time period.

## 4. Tools and resources
GeoPandas/matplotlib for measured monitoring points, rasterio for categorical land-cover display, pandas for site-year counts and monitoring completeness; optionally colorbrewer palettes.

## 5. Domain safeguards
Do not duplicate points for daily records or separate channels without explaining symbol interpretation. Do not resample categorical land cover with bilinear interpolation, portray data gaps as low values, or silently replace NoData with water.

## 6. Adaptive verification and interpretation
Verify map marker count against unique physical sites, point coordinates against recorded location, valid raster classes against legend and grid metadata, and enough temporal observation support for each displayed summary. Include source/time units.

## Research provenance
- Peer-reviewed: [Jerrett & Finkelstein (2005), exposure versus mapped observations](https://doi.org/10.1080/15287390590936085)
- Peer-reviewed: [Harrower & Brewer (2003), cartographic color selection](https://doi.org/10.1179/000870403235002042)
- GitHub implementation: [Rasterio raster display and masking](https://github.com/rasterio/rasterio)
- GIS Stack Exchange practice discussion (non-authoritative): [Overlapping point symbols can hide sites](https://gis.stackexchange.com/questions/308139/displaying-overlapping-points-in-qgis/308141)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
