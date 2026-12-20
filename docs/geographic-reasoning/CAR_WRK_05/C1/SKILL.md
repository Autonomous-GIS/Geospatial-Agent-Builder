# Environmental monitoring and land-cover cartography

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Monitor points denote places where pollution is observed; land-cover pixels denote categories of surface condition. Neither is a continuous measurement of air quality between monitor locations.

## Geographic reasoning
Map the geographic distribution of observations and surrounding context without implying unsampled areas have measured concentrations.

## Method selection
Use coordinated map extents and legends to show monitoring sites and categorical land cover. Site-level summaries must have a declared time period and support.

## Python tools and resources
GeoPandas and matplotlib for monitors, Rasterio for land cover, pandas for valid site summaries and counts.

## Domain safeguards
Do not interpolate sparse site values without a supported model, display NoData as a land-cover category or treat duplicate channels as extra locations.

## Adaptive validation and interpretation
Compare mapped unique site IDs with source sites and confirm class legend, coordinate system and unmonitored areas.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
