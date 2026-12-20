# Cartographic normalization for geographic comparisons

> C2 research-supported, reusable GIScience knowledge. Specialty: cartographic normalization for geographic comparisons. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Raw road length is an extensive measure of a county's mapped stock, not a directly comparable measure of provision or need. Choropleth classing, color scales, map projections and geographical unit size can visually emphasize different places. Normalizing by population, area, developed land or road network role entails different substantive assumptions.

## 2. Geographic reasoning
Diagnose the intended claim and the mismatch between it and displayed indicator. The same county may rank differently by total road length, length per land area and length per person, without any error: they answer distinct questions. Regional geography and settlement patterns may be the dominant drivers.

## 3. Method selection
Preserve the original measure as an audited comparison, then select an alternative representation based on the target inference. Use a common legend if contrasting normalized maps. If no single denominator answers the planning question, display paired indicators instead of disguising the choice in a composite score.

## 4. Tools and resources
GeoPandas/matplotlib for maps and geometry, pandas for normalizations, mapclassify for defensible bins; consult source road feature definition and denominator vintages.

## 5. Domain safeguards
Do not imply access, public-service quality, or transport capacity from centerline length; do not calculate line lengths in a geographic CRS. Distinguish unobserved data from absent roads. Avoid using an area-based rate to make claims about equitable population access.

## 6. Adaptive verification and interpretation
Compare map ranking changes to source-value table, check boundary accounting and denominator consistency, verify legends/zero/missing categories, and provide a concise diagnosis of why the representation changes interpretation.

## Research provenance
- Peer-reviewed: [Brewer & Pickle (2002), map classification comparison](https://doi.org/10.1111/1467-8306.00310)
- Peer-reviewed: [Boeing (2025), substantive street-network measures](https://doi.org/10.1111/gean.70009)
- GitHub implementation: [GeoPandas thematic cartography](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Choropleth normalization versus raw totals](https://gis.stackexchange.com/questions/86668/should-i-use-a-discrete-or-continuous-scale-for-coloring-a-chloropleth)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
