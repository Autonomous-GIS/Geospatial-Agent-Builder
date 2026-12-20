# Scientific comparability of air-quality measurements

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Air-quality monitoring records represent observed concentrations in particular places and times. A county mean is not automatically representative of residents across that county.

## Geographic reasoning
Choose what is being compared: typical readings across physical sites, all observed days, peak events or population exposure. Unequal site coverage matters.

## Method selection
Summarize by comparable observation period and physical site; contrast credible weighting and eligibility choices before making county comparisons.

## Python tools and resources
pandas and GeoPandas to check observation counts, site locations, dates and grouped summaries.

## Domain safeguards
Do not treat daily samples at one monitor as distinct geographic sites or use unequal observation frequency as an unacknowledged weighting scheme.

## Adaptive validation and interpretation
Check site coverage, missing periods, channel duplicates and influence of site selection; state how narrow an inference is justified.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
