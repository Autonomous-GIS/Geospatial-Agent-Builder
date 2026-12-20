# Comparative infrastructure cartography

> C2 research-supported, reusable GIScience knowledge. Specialty: comparative infrastructure cartography. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A choropleth of total infrastructure length encodes an extensive quantity whose magnitude often tracks geographic size. Road length per land area, per resident, and within a relevant built-up footprint are intensive measures with different policy meanings. A map is an argument about which denominator makes places comparable.

## 2. Geographic reasoning
For questions of relative physical coverage, normalize by suitable area; for population service provision, normalize by relevant population, but acknowledge that highways and settlement patterns complicate interpretation. Roads at administrative boundaries must be measured consistently. Small-count and small-denominator counties can be visually extreme.

## 3. Method selection
Favor a choropleth for a genuinely comparable rate or density, and proportional symbols for raw totals when that is the actual question. Choose sequential colors for ordered magnitudes; use a diverging palette only when a substantive reference value is defined. Compare classification strategies and avoid a legend that suggests precision absent in the data.

## 4. Tools and resources
GeoPandas and matplotlib for classification and plotting; pandas for denominator checks; mapclassify and ColorBrewer palettes for controlled classes. Retain actual numeric indicators in mapped supporting data.

## 5. Domain safeguards
Never call a road-density map a connectivity map. Do not interpret darker large counties as objectively underserved, suppress missing denominators, or use unnormalized absolute counts to rank 'provision' by default.

## 6. Adaptive verification and interpretation
Reconcile map colors to exact county values and class boundaries; show missing/no data distinctly from legitimate zero. Check projection, area and units; verify how maps and rankings change under a second scientifically meaningful denominator.

## Research provenance
- Peer-reviewed: [Harrower & Brewer (2003), choosing thematic colors](https://doi.org/10.1179/000870403235002042)
- Peer-reviewed: [Brewer & Pickle (2002), choropleth classification comparisons](https://doi.org/10.1111/1467-8306.00310)
- GitHub implementation: [GeoPandas plotting API](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Normalize count/area data for choropleth display](https://gis.stackexchange.com/questions/86668/should-i-use-a-discrete-or-continuous-scale-for-coloring-a-chloropleth)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
