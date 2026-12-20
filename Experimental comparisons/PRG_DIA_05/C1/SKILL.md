# Nearest-facility computation and spatial testing

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Nearest-facility assignment is sensitive to location representation, projection, eligibility rules and ties. Indexing and brute-force calculations should agree under a shared metric.

## Geographic reasoning
A disagreement may reflect different geographic assumptions rather than faulty arithmetic. Locate the source of differences before patching code.

## Method selection
Use a deterministic distance function with explicit CRS and source IDs, compare with an independent small calculation and keep ambiguous ties inspectable.

## Python tools and resources
GeoPandas and Shapely for candidate nearest features, PyProj for transforms, pytest for focused geometry fixtures.

## Domain safeguards
Do not label distances in degrees as kilometers, assume one unique winner when equidistant or drop facilities across an arbitrary administrative boundary.

## Adaptive validation and interpretation
Test co-located points, ties, empty destinations, boundary origins and independent distance comparisons.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
