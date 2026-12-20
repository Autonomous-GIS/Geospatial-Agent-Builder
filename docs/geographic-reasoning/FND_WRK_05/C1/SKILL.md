# Comparative geographic infrastructure and healthcare indicators

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Recorded hospitals and mapped roads measure different infrastructure stocks. Absolute totals increase with area or population; relative rates need meaningful denominators.

## Geographic reasoning
County comparison should distinguish physical geography, settlement pattern and service demand. High road length is not proof of effective transport access or healthcare provision.

## Method selection
Construct interpretable separate measures such as road density, facilities per population and recorded bed rates when data support them. Compare what changes under alternate denominators.

## Python tools and resources
GeoPandas for line/polygon intersections and facility geography; pandas for grouped indicators, checks and joins.

## Domain safeguards
Use only line lengths inside geographic units for within-unit stock. Do not silently treat unknown bed counts as zero or mix records from different dates without comment.

## Adaptive validation and interpretation
Reconcile county totals, inspect cross-border roads and facility-location assignments, and state the distinct conclusions supported by each measure.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
