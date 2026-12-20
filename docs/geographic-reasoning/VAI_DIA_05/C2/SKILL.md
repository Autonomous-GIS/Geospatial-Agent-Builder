# Geographically uneven environmental monitoring evidence

> C2 research-supported, reusable GIScience knowledge. Specialty: geographically uneven environmental monitoring evidence. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Unequal monitoring-site density, spatial placement, sampling cadence and measurement method make county PM2.5 comparisons susceptible to selection effects. A county with sparse monitors can have an apparently precise site average that poorly samples its true spatial variability. Site-weighted and observation-weighted estimates address different descriptive questions.

## 2. Geographic reasoning
A difference between two county monitoring means may be genuine for their observed sites yet unsupported as a countywide resident contrast. Coastal, rural, roadside and urban sites can sample different environments. Missing monitors do not imply clean air; unequal records can also result from monitoring schedules.

## 3. Method selection
Assess monitor-year/site-day support before estimating contrasts. Use common temporal coverage or alternative site-weighted summaries when credible, and examine whether rank is driven by one site or exceptional event. Report a bounded monitored-site conclusion if inference to unsampled geography is not defensible.

## 4. Tools and resources
pandas per-site/per-day audits, EPA AQS monitoring identity and validity fields, GeoPandas for site spatial distributions and recorded-vs-mapped county checks.

## 5. Domain safeguards
Do not assume all daily observations are independent geographic replicates, attribute regional differences to causal sources without transport models, or generate spatial interpolations over unmonitored gaps without validation.

## 6. Adaptive verification and interpretation
Publish sample counts, site distribution, instrument distinctions, coverage and comparison-window sensitivity. Show whether the sign and magnitude persist with a second legitimate summary; distinguish observed monitor facts from modeled or unsupported countywide exposure.

## Research provenance
- Peer-reviewed: [Jerrett & Finkelstein (2005), geography of risk and observation support](https://doi.org/10.1080/15287390590936085)
- Peer-reviewed: [Kwan (2012), geographic context and inference limits](https://doi.org/10.1080/00045608.2012.687349)
- GitHub implementation: [pandas site-level reproducible summaries](https://github.com/pandas-dev/pandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Point geometry versus area-based inference assumptions](https://gis.stackexchange.com/questions/342433/calculating-distance-from-polygon-to-point-with-python)
- Authoritative data reference: [EPA AQS site and monitor fields](https://aqs.epa.gov/aqsweb/documents/AQS_Reports_Guide.html)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
