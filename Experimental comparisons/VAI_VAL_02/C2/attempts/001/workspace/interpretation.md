# Robustness of Travis County tract poverty-rate clustering

## Bottom line

The broad conclusion of positive spatial clustering is robust to both tested definitions of nearby tracts: global Moran’s I is positive and strong for both Queen contiguity (I = 0.325) and the symmetrized 4-nearest-centroid graph (I = 0.372); each has a 9,999-permutation p-value of 0.0001 (the Monte Carlo lower-resolution bound, i.e. p ≤ 0.0001). The *specific local pattern* is only partly robust. Of 33 tracts FDR-significant under at least one graph, 16 (48.5%) are significant under both and have the same Local Moran quadrant: 5 high-high (HH), 10 low-low (LL), and 1 low-high (LH) outlier. Thus, the core HH and LL groupings persist, but tract-by-tract significance and especially the extent of LL classification depend on the neighborhood definition.

## Data and operational definition

- Unit: Texas census tracts in Travis County (county FIPS 48453), joined by 11-digit GEOID; input includes 290 tracts. All 290 geometries matched one-to-one to the ACS estimates.
- Response: `below_poverty_est / poverty_universe_est`, a tract poverty rate among the ACS poverty universe (not a count and not divided by total population). One tract, GEOID 48453980000, has a zero poverty-universe denominator, so its rate is undefined; it is excluded from both graphs and the Moran analyses and retained in the CSV with an explicit exclusion flag. Analysis n = 289.
- The supplied files do not identify the ACS estimate vintage or tract-boundary vintage. No external vintage or source verification was available. ACS sampling uncertainty was not modeled.
- Target: local and global spatial autocorrelation of tract rates. HH/LL are local same-direction associations; LH/HL are local spatial outliers. This is not a test of causal mechanisms, individual poverty, or population-adjusted risk.

## Neighborhood definitions and analysis

1. **Queen contiguity:** polygons are neighbors if they share an edge or vertex. County-only polygons were used; the resulting graph has 289 nodes, 894 undirected edges, no isolates, one connected component, and degree range 2–12 (median 6).
2. **Symmetric 4-nearest-centroid union:** centroid distances computed after projection to EPSG:26914 (metres); every tract connects to its four closest centroids, with the neighbor links symmetrized by taking the union. Edge lengths in this undirected graph range from 0.44 to 11.05 km (median 1.89 km). The graph has 289 nodes, 719 edges, no isolates, one component, and degree range 4–7 (median 5). This is straight-line centroid proximity, not road/network or barrier-aware distance.

Weights are row-standardized for both analyses. Global Moran permutation tests use 9,999 permutations; Local Moran uses 9,999 conditional permutations with fixed seeds (711 and 712). Local p-values are PySAL permutation pseudo-p-values, adjusted separately for each graph over all 289 tracts using Benjamini–Hochberg FDR at q = 0.05. Quadrants are HH/LH/LL/HL. The overall test and local tests answer different questions; global association does not establish that each local tract is a cluster. Local Moran identifies spatial association, not a Gi* hot spot.

## Results

| Nearby definition | Global Moran’s I | Permutation p | FDR-significant local tracts (q < 0.05) | By quadrant |
|---|---:|---:|---:|---|
| Queen contiguity | 0.3255 | ≤ 0.0001 | 30 | 23 LL, 6 HH, 1 LH |
| Symmetric 4-nearest-centroid union | 0.3718 | ≤ 0.0001 | 19 | 10 LL, 7 HH, 2 LH |

Of the 16 tracts significant in both graphs, all 16 retain the same quadrant (5 HH, 10 LL, 1 LH; no tract was significant in both as HL). Queen-only FDR-significant cases: 14; KNN-union-only: 3. The larger Queen LL count (23 versus 10) is the clearest scale/graph sensitivity. This supports robust overall clustering and several persistent local groupings, not an invariant boundary or complete map of poverty clusters.

## Limitations and artifacts

Poverty rates are estimates with differing denominators; the analysis treats the supplied point estimates equally, without ACS margins of error or denominator-based rate modeling. Centroid KNN can link tracts across barriers and its effective distances vary; Queen and KNN encode different geographic concepts. County-edge truncation and tract scale (MAUP) remain, and no alternative county buffer, distance threshold, or time vintage was supplied. No causal or individual-level inference follows. The tract-by-tract results and exact statistics for both graphs are in `travis_clustering_robustness.csv`.
