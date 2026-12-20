# Robust spatial line-length aggregation

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Line lengths aggregated to polygons describe segments physically contained in each geographic area; whole road features can cross borders.

## Geographic reasoning
Define the target measure and compare it with an independently calculated regional total. A correct partition conserves length except for overlaps, duplicate segments or numerical precision.

## Method selection
Use a reliable line-polygon intersection to compute within-zone lengths and a separate aggregate regional length for reconciliation.

## Python tools and resources
GeoPandas/ Shapely for overlay and geometric measures, PyProj for linear units, pytest for test fixtures.

## Domain safeguards
Do not allocate full line length to every intersected county or calculate road length in a latitude-longitude CRS.

## Adaptive validation and interpretation
Test an artificial line crossing adjacent counties, border-aligned line, multipart shape and duplicate segment; check reconciliation tolerance.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
