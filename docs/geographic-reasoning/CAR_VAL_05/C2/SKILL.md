# Environmental monitoring map validation

> C2 research-supported, reusable GIScience knowledge. Specialty: environmental monitoring map validation. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A plotted site is not an independent daily record; site, monitoring channel and sample date are distinct observational units. Visual symbol overlap can conceal separate sites, while repeated rows can create spurious multiple markers. Map accuracy requires agreement among recorded coordinates, geography and the exact summary measure represented.

## 2. Geographic reasoning
A monitoring map should tell the reader where measured values are supported, not imply a continuous concentration surface or countywide population exposure. A site-year average differs from a maximum recorded day and their reference period and coverage must be stated.

## 3. Method selection
Define a site-level statistic and the observation-selection policy, document count/completeness and method where known. Match site identities to geographic points while retaining AQS channel identifiers where available, and audit recorded jurisdiction against point location. Use cluster or count labels where overlapping sites conceal multiplicity, without moving observations in the underlying data.

## 4. Tools and resources
pandas groupby at site/day/channel grain; GeoPandas for coordinate conversion and spatial assignment; matplotlib for mapped symbols, legends and missingness; EPA AQS definitions for site and POC fields.

## 5. Domain safeguards
Do not classify a map as fully validated based on visual appeal. Do not place points using an unexplained CRS, overcount monitoring locations via POCs, fabricate values for gaps or call monitor values measured individual exposures.

## 6. Adaptive verification and interpretation
Recompute site-year table from daily input; assert source-to-map site count, keys, coordinates, units and category thresholds. Inspect point symbol occlusion and sample support; report any sites with insufficient geographic or temporal reliability.

## Research provenance
- Peer-reviewed: [Jerrett & Finkelstein (2005), exposure geography](https://doi.org/10.1080/15287390590936085)
- Peer-reviewed: [Harrower & Brewer (2003), accurate map symbology](https://doi.org/10.1179/000870403235002042)
- GitHub implementation: [GeoPandas vector plotting and table auditing](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Overlapping points, clustering and displacement in GIS](https://gis.stackexchange.com/questions/308139/displaying-overlapping-points-in-qgis/308141)
- Authoritative data reference: [EPA AQS physical site and POC fields](https://aqs.epa.gov/aqsweb/documents/AQS_Reports_Guide.html)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
