# Air-quality monitoring summaries and geographic rankings

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Air-quality monitoring records vary across days and locations. A maximum reported day differs from a typical concentration, and a county with fewer sites offers less spatial evidence.

## Geographic reasoning
Different rankings may reflect outliers, site placement, sampling frequency or a genuine difference between peak and typical conditions.

## Method selection
Compare explicit site-level and county-level summaries, keeping the time window and meaning of the statistic stable. Inspect the influence of extreme observations and sparse sites.

## Python tools and resources
pandas supports grouped concentration summaries and date checks; GeoPandas helps examine monitoring-site geography.

## Domain safeguards
Do not treat multiple daily observations as separate monitors or infer that a county average is a population exposure estimate.

## Adaptive validation and interpretation
Recompute site and county observation counts, examine extreme values and coverage, and identify which rankings remain stable.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
