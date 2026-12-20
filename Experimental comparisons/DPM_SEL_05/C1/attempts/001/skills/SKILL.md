# Air-quality monitoring data models

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
A physical monitoring site, monitoring instrument/channel and daily observation are different entities. Repeated readings are not repeated facilities, and location identifiers may have multiple components.

## Geographic reasoning
Select a data model based on what must be uniquely counted. Preserve source identity and dates; a single site may support many observations and even several channels.

## Method selection
Keep a site table with stable identity and geometry and an observation table referencing that identity. Explicitly handle location conflicts, duplicates and unavailable metadata.

## Python tools and resources
pandas for typed IDs, grouping and validated joins; GeoPandas for location records and administrative assignment.

## Domain safeguards
Do not convert leading-zero geographic codes to integers or drop repeated rows without checking observation keys.

## Adaptive validation and interpretation
Validate one-to-many relationships, count distinct sites and site-days, examine inconsistent coordinates and retain traceability to raw input.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
