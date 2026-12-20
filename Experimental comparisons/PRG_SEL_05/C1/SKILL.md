# Efficient vector proximity analysis

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Nearest vector-feature distance depends on the objects being compared and the distance metric. A road line's nearest point may lie between its vertices.

## Geographic reasoning
Choose tract location representation and projected distance scale intentionally; spatial indexing can improve performance without changing a measurement's meaning.

## Method selection
Use an indexed nearest geometry search suitable for the data size and independently compute exact distances on a small reference subset.

## Python tools and resources
GeoPandas nearest joins and Shapely spatial indexes, PyProj for CRS transforms, pytest for verification.

## Domain safeguards
Do not confuse distance to a line with shortest road-network travel, or compute meter thresholds directly in degrees.

## Adaptive validation and interpretation
Verify small known geometries, ties, missing features, spatial-index accuracy and origin multiplicity.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
