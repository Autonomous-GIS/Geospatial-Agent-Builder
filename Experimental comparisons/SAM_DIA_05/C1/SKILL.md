# Road density and spatial outlier diagnostics

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Road density is length relative to area, and unusual values can result from genuine street concentration or small/incorrect denominators.

## Geographic reasoning
Tract boundaries, duplicate segments and road types can change measures. Numeric outliers deserve geographic investigation, not automatic deletion.

## Method selection
Compute a comparable measure with consistent clipping and inspect numerator and denominator separately for extremes. Describe how alternative representations change interpretations.

## Python tools and resources
GeoPandas and Shapely for line clipping and area; pandas and matplotlib for diagnostic distributions.

## Domain safeguards
Do not use unprojected length or assume a high centerline density proves road access, traffic speed or network connectivity.

## Adaptive validation and interpretation
Reconcile lengths, inspect very small/invalid tracts and duplicate features, and retain traceable anomaly flags.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
