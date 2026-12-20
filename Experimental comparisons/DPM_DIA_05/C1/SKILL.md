# Road geometry and feature-quality assessment

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Vector road extracts can contain repeated geometries, disconnected segments, multipart features and nonstandard attribute IDs. A crossing of mapped lines is not always a navigable junction.

## Geographic reasoning
Assess quality for the intended inventory or network use. Length requires valid line representation; connected routing requires additional topology and access evidence.

## Method selection
Diagnose duplicate rows and geometries separately; preserve original identifiers and add review flags. Treat repairs as documented hypotheses, not automatic cleaning.

## Python tools and resources
Shapely and GeoPandas for geometry checks and comparisons, pandas for source attributes, NetworkX only for verified graph data.

## Domain safeguards
Do not snap every nearby endpoint, erase repeated records based solely on an ID or equate line intersections with true intersections.

## Adaptive validation and interpretation
Compare raw and reviewed counts/lengths, inspect boundary effects, and distinguish unresolved geometry problems from confirmed errors.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
