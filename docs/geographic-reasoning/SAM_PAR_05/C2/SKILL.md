# Spatial scale and neighborhood effects in socioeconomic analysis

> C2 research-supported, reusable GIScience knowledge. Specialty: spatial scale and neighborhood effects in socioeconomic analysis. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Census socioeconomic indicators and road density have areal support, subject to the modifiable areal unit problem (MAUP). Road length within a tract and road context around its residents are different geographic variables. Poverty-rate precision and road measurement error vary across units.

## 2. Geographic reasoning
A correlation between poverty and road concentration may arise from settlement density, tract geometry or urban-rural structure rather than direct infrastructure inequality. Neighborhood extents express assumptions about the process; adjacent tracts may share buffered road segments, producing dependence in indicators.

## 3. Method selection
Compare within-polygon road density with a consistently defined surrounding-context indicator; choose distance or neighborhood rules from a plausible travel, exposure or planning scale and examine alternatives. If inference is needed, compare non-spatial descriptive associations to spatially robust or locally varying alternatives only with adequate data, not merely Pearson p-values.

## 4. Tools and resources
GeoPandas overlay and projected buffers, pandas for aligned tract estimates, scipy for descriptive association, PySAL for exploratory spatial residual autocorrelation and weights where justified.

## 5. Domain safeguards
Avoid dividing road length by a polygon area in angular units, interpreting shared buffered segments as unique regional road stock, or treating equally weighted tracts as a population-weighted claim. Keep numerator and denominator support consistent.

## 6. Adaptive verification and interpretation
Inspect high-leverage small-area tracts and spatial residual patterns, show results across at least two neighborhood meanings, and state when apparent associations change sign or magnitude. Association is not a causal estimate.

## Research provenance
- Peer-reviewed: [Openshaw (1984), ecological and areal aggregation concerns](https://doi.org/10.1068/a160017)
- Peer-reviewed: [Kwan (2012), uncertain geographic contexts](https://doi.org/10.1080/00045608.2012.687349)
- GitHub implementation: [PySAL spatial dependence methods](https://github.com/pysal/esda)
- GIS Stack Exchange practice discussion (non-authoritative): [Spatial weights and neighbor meanings](https://gis.stackexchange.com/questions/421403/using-weight-component-in-moran-i-calculation/421554)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
