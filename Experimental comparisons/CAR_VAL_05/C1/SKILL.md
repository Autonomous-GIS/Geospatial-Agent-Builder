# Environmental monitoring map validation

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Geographic maps of environmental observations require correct site identity, coordinates, units, temporal summary and symbology. Many records can belong to the same location.

## Geographic reasoning
Map interpretation is constrained by where observations were made; a location outside monitoring coverage is neither high nor low by virtue of absence.

## Method selection
Summarize data to a defensible site time window before visualization. Represent overlapping sites and missing support transparently.

## Python tools and resources
pandas for grouped site statistics, GeoPandas for mapped points, matplotlib for legends and labels.

## Domain safeguards
Do not multiply a monitoring point for each sample date or infer areal exposure from a site observation.

## Adaptive validation and interpretation
Reconcile map and source site counts, check coordinate reference systems, values, dates and displayed missing-data symbols.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
