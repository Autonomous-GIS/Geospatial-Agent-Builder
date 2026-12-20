from pathlib import Path
import os
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Travis County tract poverty clustering: robustness assessment

## Bottom line

The broad conclusion of **positive geographic clustering** is robust to both definitions of nearby tracts: global Moran’s I is positive and the permutation pseudo-p-value is at the simulation floor (`0.0001`) for both Queen contiguity and six-nearest-neighbor (KNN) weights. The local **high–high** pattern is fairly stable but not identical: all 6 Queen high–high tracts also appear under KNN, which identifies 2 additional high–high tracts (Jaccard overlap 6/8 = 0.75). Thus the high-poverty concentration has a consistent core, while its exact edge depends on the neighborhood rule. Low–low clusters are less stable (14 shared; Jaccard 14/30 = 0.47).

## Data and measure

Inputs were `acs_tx.csv` and the `tracts` layer of `tracts_tx.gpkg`. Records were joined on tract GEOID and restricted to Texas county FIPS 453 (Travis County). Poverty rate was computed as `below_poverty_est / poverty_universe_est`; the CSV includes both counts, the fraction, and percentage. Of 290 county tracts, 289 had a finite rate. GEOID `48453980000` was excluded because its poverty-universe denominator is zero. No other tract was missing either input count. Rates are tract-level estimates; this analysis does not propagate their sampling uncertainty.

## Methods

- **Queen contiguity:** polygon neighbors share an edge or vertex. Weights were row-standardized. The 289-observation graph had no islands, one connected component, and 2–12 neighbors per tract.
- **KNN-6:** each tract’s polygon centroid was projected to UTM zone 14N (EPSG:32614); its six nearest centroids defined its neighbors. Weights were row-standardized; each tract has six neighbors. This is a fixed-neighbor alternative to boundary-based adjacency (and KNN links need not be reciprocal).
- Global Moran’s I tested overall spatial autocorrelation. Local Moran’s I classified local high–high, low–low, high–low, and low–high patterns using PySAL quadrant coding. Each definition used 9,999 permutations; pseudo-p-values of `0.0001` are the minimum resolvable value at this permutation count, not zero. Local pseudo-p-values were adjusted separately within each weights definition using Benjamini–Hochberg FDR at 0.05. Only FDR-significant quadrants are given a `local_cluster_fdr_05` cluster label; the quadrant field is also retained for every tract regardless of significance.
- Both definitions use the same 289 observations and poverty-rate variable. This assesses sensitivity to the neighborhood graph, not sensitivity to the ACS estimates, tract boundaries, or alternative poverty measures.

## Results

| Nearby-tract definition | Global Moran’s I | Global permutation pseudo-p | Significant high–high | Significant low–low | Significant high–low | Significant low–high |
|---|---:|---:|---:|---:|---:|---:|
| Queen contiguity | 0.3255 | 0.0001* | 6 | 23 | 0 | 1 |
| KNN-6 centroid | 0.3578 | 0.0001* | 8 | 21 | 0 | 2 |

\* Minimum resolvable pseudo-p with 9,999 permutations. Both positive global statistics support an overall spatially clustered pattern relative to the permutation reference; they do not imply that every local cluster is significant.

The six high–high tracts found under both definitions are Census Tracts 2.04 (`48453000204`), 6.01 (`48453000601`), 6.06 (`48453000606`), 6.07 (`48453000607`), 6.08 (`48453000608`), and 7 (`48453000700`). KNN additionally classifies Census Tract 5 (`48453000500`) and 6.05 (`48453000605`) as significant high–high. Exact local delineation therefore has some neighborhood-definition sensitivity, despite the shared core. The significant low–low sets overlap less, so claims about the precise low-poverty pattern are more sensitive.

## Deliverable details and cautions

`travis_clustering_robustness.csv` is a long-format table with two rows per analyzed tract (one for each definition; 578 rows total). It includes the GEOID, rate and input counts, neighbor count, local Moran statistic/quadrant and raw/FDR-adjusted pseudo-p-values, FDR-screened local classification, and the global Moran result (repeated for each tract in that definition). It is suitable for joining back to the tract geometry by GEOID. Cluster labels describe spatial association, not causation or an independently validated “hot spot.” Results depend on spatial support and estimated rates; they should not be read as person-level patterns or as accounting for uncertainty in the ACS estimates.

Analysis used GeoPandas 1.2.0, libpysal 4.14.1, esda 2.9.0, and statsmodels 0.15.0. Fixed random seeds were used for permutation runs.
'''
p=out/'interpretation.md'; p.write_text(text,encoding='utf-8')
print(p, p.stat().st_size)
