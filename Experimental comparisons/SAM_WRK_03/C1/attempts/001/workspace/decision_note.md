# Centre County tract poverty clusters — field-review recommendation

## Finding

The tract-level estimated poverty rate is `below_poverty_est / poverty_universe_est`. Among 40 Centre County tracts with a positive poverty universe (out of 41 total), the 75th-percentile cutoff is **17.1551%** (pandas linear-interpolated quantile); tracts at or above the cutoff qualify. This yields **10 qualifying tracts** in **3 contiguous group(s)**.

Recommend **G02** for field review: it covers an estimated total population of **32,686** across 8 tracts (GEOIDs: 42027011301, 42027011503, 42027011504, 42027012000, 42027012100, 42027012400, 42027012500, 42027012600).

## Method and interpretation

Centre County was selected using Pennsylvania state/county FIPS 42/027, and tract attributes were matched to `tracts_pa.gpkg` by 11-digit GEOID. Contiguity means sharing a boundary segment longer than 1 cm (rook adjacency); point-only contacts do not connect groups. Length was evaluated after projecting to UTM zone 18N (EPSG:32618, metres). Group coverage is the sum of `total_population_est` for member tracts, not the sum of the poverty universe. `results.csv` includes all county tracts; nonqualifying tracts have no group ID. A tract with a zero poverty-universe estimate has an undefined rate and is excluded from the percentile and qualification. The recommended group is the qualifying component with the greatest estimated total population; ties resolve to the component with the smallest GEOID.

These are estimates and tract-level screening results, not evidence of individual poverty or a causal explanation. Field review should verify current conditions and access. The input files do not identify the estimate vintage or uncertainty, and no uncertainty intervals were available for ranking.
