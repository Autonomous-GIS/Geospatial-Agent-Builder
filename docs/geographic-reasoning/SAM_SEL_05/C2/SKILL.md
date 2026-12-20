# Air-quality and land-use spatial relationships

> C2 research-supported, reusable GIScience knowledge. Specialty: air-quality and land-use spatial relationships. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Air-quality monitors sample concentrations at selected locations and times; surrounding land cover is a spatial covariate, not an exposure history or a direct emission measure. Site siting, roadway proximity, meteorology, terrain, local source mix and seasonal timing affect observed concentrations. Developed-cover classification has mapping uncertainty and depends on neighborhood size.

## 2. Geographic reasoning
A monitor-level association is ecological and observational. Increasing the number of monitor-days does not create independent monitoring sites; observations are temporally correlated. The study's inferential unit is a site or site-period, not every daily row as a separate geographic replicate. Sparse and strategically placed monitors create selection bias.

## 3. Method selection
For geometric site context, summarize developed share within a defensible neighborhood and compare several plausible scales; where routing/transport processes matter, pure circles are insufficient. Contrast site-level descriptive associations with models controlling temporal or spatial structure when data support them. Avoid spatial interpolation from too few sites or using site averages as area-wide values.

## 4. Tools and resources
pandas for site-year summaries and observation completeness, GeoPandas for monitor geometry, Rasterio/exactextract for categorical land-cover fractions, scipy/PySAL for sensitivity diagnostics. EPA AQS identifies site and channel distinctions.

## 5. Domain safeguards
Do not infer causation from a cross-sectional scatterplot or equate proximity to urban land with emission source attribution. Validate temporal comparability and avoid pseudo-replication by site-day. An unmeasured county has unknown monitored value, not zero pollution.

## 6. Adaptive verification and interpretation
Inspect site coverage, leverage and geographic distribution; document grid/NoData handling and neighborhood radii, report uncertainty and any scale dependence. Check results when low-coverage sites or influential sites are excluded.

## Research provenance
- Peer-reviewed: [Jerrett & Finkelstein (2005), exposure geography](https://doi.org/10.1080/15287390590936085)
- Peer-reviewed: [Kwan (2012), uncertain geographic context](https://doi.org/10.1080/00045608.2012.687349)
- GitHub implementation: [exactextract, coverage-weighted raster summaries](https://github.com/isciences/exactextract)
- GIS Stack Exchange practice discussion (non-authoritative): [Raster boundary-cell selection changes land-cover fractions](https://gis.stackexchange.com/questions/411410/how-rasterstats-function-works/411435)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
