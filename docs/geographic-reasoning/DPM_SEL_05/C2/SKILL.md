# Air-quality monitoring data models

> C2 research-supported, reusable GIScience knowledge. Specialty: air-quality monitoring data models. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Air monitoring data have several grains: physical site, pollutant-specific monitor/instrument channel, and dated observation. EPA AQS distinguishes state-county-site ID from parameter and Parameter Occurrence Code (POC); multiple POCs may measure the same pollutant at one site. A row in a daily extract need not correspond to a unique physical site or a unique day.

## 2. Geographic reasoning
Define identity at the geographic entity needed by the analysis. A site table answers where instruments are physically located, whereas a monitor/channel table documents how observations were collected. Distinct geographic coordinates can arise from site moves, rounding, versioned metadata, or erroneous records; uncritically collapsing them destroys provenance.

## 3. Method selection
Use relational tables with validated stable keys and explicit one-to-many site-monitor-observation links. Deduplicate only within the intended key and time window. For county comparisons, distinguish recorded county identifiers from spatially derived county assignment and quarantine unresolved conflicts instead of overriding source labels invisibly.

## 4. Tools and resources
EPA AQS report/coding documentation (site identifier, parameter and POC); pandas typed string IDs and merge validation; GeoPandas for site geometry and county assignment. Keep observation units, method, averaging duration, completeness, and date with each record.

## 5. Domain safeguards
Do not equate shared coordinates to a single monitor, sum repeated daily channels as extra sites, parse FIPS as integers without preserving zeros, or silently select the first conflicting row. Dates, units, and measurement methods are part of observational identity.

## 6. Adaptive verification and interpretation
Audit unique sites, unique monitor keys, duplicated site-days, missing coordinates, inconsistent locations, and unmatched counties. Report both physical-site and observation counts; ensure relational joins produce expected cardinality and protect the original evidence.

## Research provenance
- Peer-reviewed: [Wickham (2014), tidy observation units](https://doi.org/10.18637/jss.v059.i10)
- Peer-reviewed: [Jerrett & Finkelstein (2005), geography of measurement and risk](https://doi.org/10.1080/15287390590936085)
- GitHub implementation: [pandas table/merge implementation](https://github.com/pandas-dev/pandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Geometric duplicates versus distinct point records](https://gis.stackexchange.com/questions/376147/postgis-identify-duplicate-points-from-polygons-linestrings)
- Authoritative data reference: [EPA AQS site and POC semantics](https://aqs.epa.gov/aqsweb/documents/AQS_Reports_Guide.html)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
