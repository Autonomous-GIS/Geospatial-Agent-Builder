# Hospital facility identity and capacity-data completeness

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
A row, licensed hospital and mapped location may not be one-to-one. Bed-capacity fields can contain recorded zero, missing, or positive values.

## Geographic reasoning
Counting records, unique institutions or geographic sites answers different questions. Deduplication is a substantive identity decision rather than a formatting step.

## Method selection
Keep source records and derive transparent identity groups. Compare counts and bed summaries under reasonable duplicate rules while retaining incomplete capacities.

## Python tools and resources
pandas supports nullable capacity values and group audits; GeoPandas supports facility mapping and county comparison.

## Domain safeguards
Never assume colocated hospitals are identical or unknown beds equal zero. Do not discard conflicting source records silently.

## Adaptive validation and interpretation
Reconcile original and prepared counts, assess uncertainty of duplicate groups and report unknown-capacity counts separately.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
