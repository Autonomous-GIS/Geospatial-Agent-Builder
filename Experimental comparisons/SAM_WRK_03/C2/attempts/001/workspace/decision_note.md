# Centre County poverty-rate tract groups

**Recommendation:** Field-review group **G02**, the largest contiguous qualifying group: **8 tracts** with a summed estimated total population of **32,686**. Its GEOIDs are 42027011301, 42027011503, 42027011504, 42027012000, 42027012100, 42027012400, 42027012500, and 42027012600.

Poverty rate was calculated as `below_poverty_est / poverty_universe_est`. The cutoff is the linearly interpolated 75th percentile across the **40** Centre County tracts with a defined rate: **0.17155085 (17.1551%)**. Ten tracts meet or exceed it and form three connected groups: G01 (1 tract; population 2,982), G02 (8; 32,686), and G03 (1; 3,979). “Covered population” is the sum of `total_population_est` for tracts in each group, not the poverty-universe or below-poverty count.

Groups use Queen polygon contiguity (sharing an edge or vertex). A Rook edge-only check produced the same three qualifying components. Tracts were joined by GEOID; all 41 county records matched valid tract geometries. This is a descriptive selection, not a statistical hotspot test or evidence of elevated individual risk.

**Field-review caveat:** tract 42027012100 is in G02 and has an estimated poverty universe of just **20** (20 below poverty; calculated rate 100%), while estimated total population is 7,817. This very small denominator can make the tract rate unstable and materially contributes to the population coverage tally; verify its source estimates before prioritizing service deployment. Tract 42027011202 has a zero poverty-universe estimate, so its rate is undefined and it was excluded from the percentile and qualifying groups. The supplied files do not identify an ACS vintage/reference period; confirm currency and estimate reliability before operational use.

See `results.csv` for tract-level values, flags, and group assignment. Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to reproduce it.
