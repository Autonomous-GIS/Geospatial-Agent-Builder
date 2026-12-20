# Geographic and demographic data completeness

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
ACS tabular estimates and census polygons may differ in geographic vintage or missingness. Missing values, suppressed estimates and real zeros are not equivalent.

## Geographic reasoning
Usable-data coverage must be evaluated by geography and population, not just the number of joined rows. Missing tracts may cluster in meaningful places.

## Method selection
Join with stable geographic keys as strings, preserve unmatched records, and report eligible versus excluded units and their population and area.

## Python tools and resources
pandas merge validation; GeoPandas for geographic geometry checks; Census variable documentation for estimate definitions.

## Domain safeguards
Do not average percentages without understanding denominators, or claim a complete county estimate when whole areas lack usable observations.

## Adaptive validation and interpretation
Check join cardinality, code vintages, missingness, implausible rates and geographic patterns of exclusion.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
