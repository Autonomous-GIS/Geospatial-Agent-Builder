# Cross-scale geographic infrastructure and service evaluation

> C2 research-supported, reusable GIScience knowledge. Specialty: cross-scale geographic infrastructure and service evaluation. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A county's road-centerline length and residents' proximity to healthcare describe different dimensions: territorial infrastructure stock and spatial opportunities. Aggregated counts/rates conceal within-county heterogeneity; an administrative border is not necessarily a barrier to road travel or hospital access.

## 2. Geographic reasoning
Differences between counties in road provision cannot causally explain the spatial distribution of healthcare access without a model of travel, services, need and relevant constraints. Large rural tracts may inflate distances from centroid proxies while an urban road-rich place may still lack relevant hospital services.

## 3. Method selection
Develop parallel county infrastructure and tract service geography summaries using aligned vintages, but resist collapsing them into a causal single index. Use clipped length for territorial road stock and, when only point facilities are available, name straight-line proximity as a screen. Compare within-county distributions, population weighting, and cross-border candidates.

## 4. Tools and resources
GeoPandas projected overlays and nearest facility measurement, pandas for rate denominators and tract-weighted summaries, OSMnx/NetworkX only with a complete routable network.

## 5. Domain safeguards
Do not infer hospital access from road density or equate facility count with capacity. Do not count cross-boundary roads twice in the territorial metric or exclude nearby out-of-county hospitals by administrative convention.

## 6. Adaptive verification and interpretation
Reconcile county segment lengths, tract-population aggregates and site coverage. Inspect tails, variation within counties, measurement-unit and origin location effects, and state whether apparent county contrasts also hold at tract scale.

## Research provenance
- Peer-reviewed: [Boeing (2025), road network measures and limitations](https://doi.org/10.1111/gean.70009)
- Peer-reviewed: [Openshaw (1984), inference from aggregate census data](https://doi.org/10.1068/a160017)
- GitHub implementation: [GeoPandas vector spatial analysis](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Whole intersecting road lengths versus clipped territorial length](https://gis.stackexchange.com/questions/460955/adding-up-line-length-for-lines-that-pass-through-polygon-in-qgis)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
