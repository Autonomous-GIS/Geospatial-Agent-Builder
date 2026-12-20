# Centre County tract poverty aggregation — decision note

**Decision.** Use the pooled crude county proportion: sum the tract estimates below poverty and divide by the sum of the matching poverty-universe estimates. The supplied data yield **22,319 / 136,787 = 16.3166%** for Centre County, Pennsylvania.

**Equivalence check.** The denominator-weighted average of the 40 defined tract poverty rates is also **16.3166%** (difference less than 1e-12 percentage points before output rounding). This is an algebraic identity when each tract rate is weighted by its exact poverty-universe denominator. The equal-weight mean across those 40 tract rates is **18.5571%**; it answers a different question and is not the county population's pooled rate.

**Coverage and checks.** The county filter (state 42, county 27) selected 41 unique tract GEOIDs. One tract has zero poverty universe and zero below-poverty estimate; it is retained in count totals but has no defined tract rate and contributes zero denominator weight. No selected estimate was missing, negative, or above its universe. All 41 selected GEOIDs matched the supplied Centre County polygons; their CRS is EPSG:4326 and geometries were non-null, non-empty, and valid. Aggregation relies on the existing tract IDs, not spatial allocation.

**Interpretation limits.** These are estimates from `acs_pa.csv`; the file does not identify the ACS year/vintage, estimate/MOE metadata, or uncertainty method. No margin of error or reliability assessment is available here. This is a descriptive poverty proportion among the poverty universe—not a proportion of total population (the table separately has a total-population field), nor a causal or individual-level estimate. Preserve those limitations when reporting.

**Reproduction.** Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set, or pass `--data-dir` and `--output-dir`. The script runs synthetic arithmetic and invalid-input tests, checks tract/polygon ID coverage and geometry validity, then writes `results.csv`.
