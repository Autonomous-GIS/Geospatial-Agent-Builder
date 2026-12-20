# Evaluating population-exposure claims from environmental monitoring

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Monitor concentrations, regional ambient conditions and residents' personal exposure are distinct concepts. People move, buildings modify concentrations, and monitors only observe their measured locations.

## Geographic reasoning
Geographic proximity to a site measures sampling context rather than demonstrated exposure. An ACS tract population total does not locate individuals inside the tract.

## Method selection
Analyze monitoring coverage relative to population geography and land cover as descriptive context; use exposure models only when they are justified and validated.

## Python tools and resources
GeoPandas for site/tract geography, pandas for observations and population, Rasterio for surrounding land cover.

## Domain safeguards
Do not claim personal dose or health effects from geometric proximity and avoid assigning a site's reading to all nearby people without evidence.

## Adaptive validation and interpretation
Check physical-site identity, observation completeness, polygon sampling assumptions, coverage and claims that exceed the available measurements.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
