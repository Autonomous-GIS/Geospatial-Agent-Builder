# Scientific comparability of air-quality measurements

> C2 research-supported, reusable GIScience knowledge. Specialty: scientific comparability of air-quality measurements. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Observed daily PM2.5 data are samples of monitored locations and times, not necessarily a representative geographic sample. County means can refer to pooled monitor-days, average of physical-site means, matched-time site comparisons or modeled population exposures; these are different estimands. Sampling frequency, monitor type and daily completeness affect the result.

## 2. Geographic reasoning
A scientifically defensible indicator requires a target: monitored-site conditions, exceptional episodes, within-site change or countywide ambient exposure. If sites are unevenly distributed or sampled, equally weighting records can give heavy weight to more frequently sampled sites, not more affected residents.

## 3. Method selection
Define temporal support and site eligibility. Compare plausible site-weighted versus record-weighted summaries and, if adequate overlapping observations exist, calendar-matched comparisons. Select a summary only after inspecting site geography, data completeness, instrument channels and method comparability. If county inference is not identifiable, explicitly restrict the finding to monitored sites.

## 4. Tools and resources
EPA AQS field specifications for site, pollutant, POC and sample duration; pandas for site/day/year aggregation, GeoPandas for map of coverage and source-versus-geometric county codes.

## 5. Domain safeguards
Do not treat a daily maximum, regulatory PM2.5 design value, annual site mean and individual exposure as interchangeable. Retain missing or incomplete sites, zero readings and repeated channels distinctly.

## 6. Adaptive verification and interpretation
Report site counts, site-days, observation periods, excluded records, geographic gaps and confidence in rank direction. Verify each county summary by reconstructing it from eligible site-year data and a second weighting policy.

## Research provenance
- Peer-reviewed: [Jerrett & Finkelstein (2005), spatial exposure study design](https://doi.org/10.1080/15287390590936085)
- Peer-reviewed: [Kwan (2012), uncertain exposure contexts](https://doi.org/10.1080/00045608.2012.687349)
- GitHub implementation: [pandas aggregation and grouping](https://github.com/pandas-dev/pandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Mapped points cannot stand for full polygon observations](https://gis.stackexchange.com/questions/342433/calculating-distance-from-polygon-to-point-with-python)
- Authoritative data reference: [EPA AQS monitor channel semantics](https://aqs.epa.gov/aqsweb/documents/AQS_Reports_Guide.html)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
