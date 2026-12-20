# Spatial scale and neighborhood effects in socioeconomic analysis

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Spatial variables can be measured inside administrative polygons or around them. Changing their geographic support can change an observed relationship.

## Geographic reasoning
Road proximity around residents differs from total road length inside a tract. Density, tract area and spatial dependence may affect socioeconomic associations.

## Method selection
Compare within-area and neighborhood measures on a matched tract set, using rates and distances suited to the question. Treat correlation as descriptive unless assumptions for inference are met.

## Python tools and resources
GeoPandas and Shapely for overlays, pandas for matched ACS values, scipy for association summaries.

## Domain safeguards
Do not compute line length in angular units, assume tract centroid is every resident's location or count overlapping neighborhoods as independent territory.

## Adaptive validation and interpretation
Inspect small tracts, missing socioeconomic values, alternative neighborhood sizes and whether observed relationships remain stable.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
