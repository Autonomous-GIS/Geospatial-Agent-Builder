# Choropleth classification and uncertainty

> C2 research-supported, reusable GIScience knowledge. Specialty: choropleth classification and uncertainty. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Choropleths aggregate statistics over polygons; they do not reveal individual conditions inside polygons. Class boundaries, the number of classes and distribution shape can make nearly equal areas appear different or obscure genuine disparities. ACS estimates have sampling error; missing and suppressed observations are not zero.

## 2. Geographic reasoning
Choose classification to answer a map-reading question: fixed policy breaks for externally meaningful thresholds, quantiles for within-map rank, natural breaks for within-sample groups, common breaks for map-to-map comparison. Changing class definitions changes visual categories but not original observed values.

## 3. Method selection
Inspect raw rate distribution, ties, extreme values and eligible denominators before classing. Two defensible class schemes can reveal classification sensitivity; keep category labels and precision consistent. A sequential color scheme suits ordered rates; communicate MOE or low reliability when available.

## 4. Tools and resources
GeoPandas with matplotlib/mapclassify, `missing_kwds` as supported by library versions, ColorBrewer palettes and optional ACS margin-of-error tables. Save class edges and assigned values alongside rendered maps.

## 5. Domain safeguards
Do not claim that every dark polygon represents a statistically higher poverty prevalence than every lighter one. Do not use different category thresholds in comparative panels without announcing the change. Avoid arbitrary rounding before binning, especially at class edges.

## 6. Adaptive verification and interpretation
Verify finite numerical rates, exact bin membership, class boundary semantics and unchanged source values. Distinguish no-data visually; compare map conclusions under alternative justifiable classes rather than announcing a unique best map.

## Research provenance
- Peer-reviewed: [Brewer & Pickle (2002), classification effects](https://doi.org/10.1111/1467-8306.00310)
- Peer-reviewed: [Harrower & Brewer (2003), map color choice](https://doi.org/10.1179/000870403235002042)
- GitHub implementation: [GeoPandas thematic map rendering](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Comparing thematic maps with different class breaks](https://gis.stackexchange.com/questions/68225/which-classification-should-i-use-for-census-data)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
