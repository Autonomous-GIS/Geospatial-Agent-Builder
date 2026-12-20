# Spatial autocorrelation and neighborhood sensitivity

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Spatial autocorrelation describes similarity of neighboring geographic observations. Moran's I depends on the spatial weights and null hypothesis.

## Geographic reasoning
Contiguity, nearest-neighbor and distance-band weights encode different neighborhood relations. Spatially significant patterns may reflect zoning, processes or shared measurement limitations.

## Method selection
Choose a defensible spatial-weights rule and evaluate overall association; compare one alternative rule when neighborhood uncertainty matters.

## Python tools and resources
PySAL `libpysal` for weights and `esda` for spatial statistics; GeoPandas for tract geometry alignment.

## Domain safeguards
Do not infer causation from significant clustering or confuse global Moran's I with a map of statistically significant local hotspots.

## Adaptive validation and interpretation
Check weights ordering, disconnected regions, missing values, permutation reproducibility and sensitivity to neighborhood definitions.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
