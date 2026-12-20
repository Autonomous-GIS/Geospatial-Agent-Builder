# Harris County tract coverage validation

## Decision
**High, but not complete, descriptive coverage.** The matched records are suitable for countywide *descriptive screening/comparison* of tract estimates with explicit caveats, not for an unqualified claim that observed tracts represent the county without bias. Do not describe this as a formal statistical inference: ACS period/vintage and margins of error are absent, and missing income may be selective.

## Evidence
- Tract geometries: **1,115**; Harris ACS rows: **1,115**; one-to-one matched: **1,115**; unmatched geometry: **0**; ACS-only keys: **0**. GEOID joins are full 11-character string keys; no unmatched keys here.
- Jointly usable for income and poverty: **1,102/1,115 (98.83%)**. The other **13** tracts lack a nonnegative income estimate (**13**); **5** also have a zero/nonpositive poverty universe, so a poverty rate is undefined there. Null income was not recoded to zero. Poverty rates are below-poverty estimate / poverty universe, not averaged tract percentages.
- Usable records represent **4,816,961/4,838,303 population (99.56%)**, **4,772,719/4,786,324 poverty-universe people (99.72%)**, and **4,300.33/4,421.85 km² of tract ALAND (97.25%)**. Excluded records account for **21,342 estimated residents** and **121.52 km²**. Thus population coverage is excellent, while land coverage is lower; the exclusions are not negligible for land-based interpretations.
- Geometries are valid. In EPSG:5070 the union of tract polygons overlaps **98.10%** of the supplied Harris county-outline area and extends **26.94 km²** beyond it. This polygon-area check is not the land-coverage denominator (outline includes water and vintages are unspecified); no clipping or demographic allocation was performed.

## Limits and use
All Harris tract keys match one-to-one, and population/ALAND are complete. But all missing income estimates remove tracts rather than random portions of tracts; the input provides no reason, ACS vintage, MOEs, or boundary vintages/crosswalk. Treat mapped tract values as estimates for their stated (but unspecified) ACS support. Countywide narratives are defensible only as qualified descriptions of covered estimates; validate source vintages and MOEs and examine the excluded locations before policy or causal claims. `coverage_audit.csv` preserves tract-level status/reasons and inputs; `validated_tracts.gpkg` retains every Harris tract geometry and nulls/flags.
