# Geographic scale and hospital-access assessment

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
A facility count attached to a county is not a measure of every resident's proximity. Geographic variation within reporting areas can be large.

## Geographic reasoning
Check whether aggregate supply claims match the distribution of tract-level proximity. Nearby facilities just outside a border may matter to residents inside it.

## Method selection
Use a recorded county summary for an inventory claim and a tract-origin-to-facility measure for a local proximity claim. Consider population-weighted distribution when supported.

## Python tools and resources
GeoPandas and PyProj for tract representatives and nearest sites; pandas for population groups and summary statistics.

## Domain safeguards
Do not infer individual outcomes from area statistics or equate straight-line distance with actual care access.

## Adaptive validation and interpretation
Compare average and poorly served tracts, examine origin-location assumptions, and document when the county aggregate hides important exceptions.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
