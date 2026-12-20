# Air-quality and land-use spatial relationships

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Observed concentrations at fixed monitors and surrounding developed land have different spatial supports. A spatial association is not evidence of pollution caused by that land cover.

## Geographic reasoning
Monitor siting, time, nearby sources and land-cover neighborhood size can affect patterns. Several daily readings at one site do not increase the number of independent geographic sites.

## Method selection
Summarize site concentrations consistently and compare against an explicit surrounding land-cover measure. Explore association strength and influential sites; refrain from causal language.

## Python tools and resources
pandas, GeoPandas and Rasterio for site summaries and land-cover context; scipy for descriptive statistical associations.

## Domain safeguards
Do not treat unmonitored places as low concentration or apply bilinear resampling to categorical land cover.

## Adaptive validation and interpretation
Check site count, temporal support, neighborhood definition, missing raster coverage and sensitivity to outlying locations.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
