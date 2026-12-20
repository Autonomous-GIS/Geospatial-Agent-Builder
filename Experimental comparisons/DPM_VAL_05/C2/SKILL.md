# Geographic and demographic data completeness

> C2 research-supported, reusable GIScience knowledge. Specialty: geographic and demographic data completeness. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
An ACS estimate is associated with a specific geography, period, universe and margin of error. A spatial polygon vintage and a census table vintage may not align even when identifiers look compatible. Missing values, suppression, and unavailable estimates differ from valid zero values.

## 2. Geographic reasoning
A successful join does not guarantee scientifically representative coverage. Coverage should be assessed across both number of geographic units and people/land represented, and it may have a spatial pattern associated with the phenomenon under study. Discarding tracts lacking income estimates may systematically bias county narratives.

## 3. Method selection
Use stable full-length tract codes preserved as strings; validate one-to-one joins and retain unmatched keys with reason codes. For different geographic vintages, seek official crosswalks or transparent boundary comparison instead of copying demographic values based on proximity. Compare the geographic and demographic composition of included and excluded units.

## 4. Tools and resources
pandas `merge(validate=...)` and typed CSV fields, GeoPandas geometry overlays, Census ACS metadata and MOE documentation; clear tables of eligible/excluded population and areas.

## 5. Domain safeguards
Do not treat sentinel income values or null estimates as zero. Do not compute rates by naively averaging tract percentages when denominators are available, and do not infer individuals from area-level estimates. MOEs describe sampling uncertainty, not missing geography.

## 6. Adaptive verification and interpretation
Reconcile source and joined row counts, geometry overlap, missing and duplicate codes, units and denominator consistency; compute excluded-population proportion, excluded-land fraction, and geography of missingness. State whether countywide claims survive these limits.

## Research provenance
- Peer-reviewed: [Openshaw (1984), ecological fallacies of areal summaries](https://doi.org/10.1068/a160017)
- Peer-reviewed: [Wickham (2014), explicit observation units](https://doi.org/10.18637/jss.v059.i10)
- GitHub implementation: [pandas validated joins](https://github.com/pandas-dev/pandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Different geographic boundaries require transparent allocation rules](https://gis.stackexchange.com/questions/336891/joining-attributes-of-census-tracts-with-neighborhoods-in-arcgis-when-the-bounda)
- Authoritative data reference: [US Census, ACS margins of error](https://www.census.gov/help/topics/faq.do-i-need-to-consider-the-margins-of-error-when-comparing-acs-estimates.html)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
