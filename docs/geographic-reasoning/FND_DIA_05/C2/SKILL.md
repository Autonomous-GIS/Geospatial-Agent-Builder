# Air-quality monitoring summaries and geographic rankings

> C2 research-supported, reusable GIScience knowledge. Specialty: air-quality monitoring summaries and geographic rankings. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A maximum daily concentration, mean sampled-day concentration, annual monitor mean, and population exposure are different statistics. Daily PM2.5 observations can vary by sampling schedule, multiple instrument channels, monitor type, temporal support and method. The administrative location of a monitor is not equivalent to the air-quality distribution of the entire county.

## 2. Geographic reasoning
Extreme-value rankings may be driven by exceptional events, sparse sampling, one atypical monitor or genuine high-concentration episodes; typical-concentration rankings depend on how sites and days are weighted. Treat divergent rankings as a clue about sampling and geography, not necessarily a computational mistake.

## 3. Method selection
Choose monitor-year summaries for statements about observed sites and day-matched comparisons where the scientific question requires common temporal support. Use the extreme daily metric only for questions about recorded episodes. Evaluate the sensitivity of county conclusions to uneven site count, observation completeness and influence of individual sites.

## 4. Tools and resources
Pandas groupby and diagnostic tables; EPA AQS parameter/site/POC metadata; GeoPandas for county intersection audits where point coordinates are available. Retain a stable physical-site identifier distinct from parameter/POC measurement channels.

## 5. Domain safeguards
Avoid averaging across duplicate POC channels without justification, labeling an arithmetic maximum as a regulatory design value, or describing monitor means as countywide exposure. A numeric zero reading is not a missing observation.

## 6. Adaptive verification and interpretation
Reconcile raw records to site-days, site-year support and county summaries; inspect percentiles and outliers and geographic coverage. Report sensitivity of ranks under an alternative valid statistic and explicitly limit inference to available monitored locations.

## Research provenance
- Peer-reviewed: [Jerrett & Finkelstein (2005), geography of air-pollution exposure](https://doi.org/10.1080/15287390590936085)
- Peer-reviewed: [Kwan (2012), geographic context problem](https://doi.org/10.1080/00045608.2012.687349)
- GitHub implementation: [pandas aggregation and audit](https://github.com/pandas-dev/pandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Avoid interpreting point measurements as area-wide values](https://gis.stackexchange.com/questions/342433/calculating-distance-from-polygon-to-point-with-python)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
