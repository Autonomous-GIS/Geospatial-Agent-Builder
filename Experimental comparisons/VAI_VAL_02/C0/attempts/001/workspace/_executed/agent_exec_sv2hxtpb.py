import os
W=os.environ['AGENT_WORKSPACE']
text='''# Travis County tract-poverty clustering robustness

## Result

The positive geographic clustering pattern is **robust to the two definitions of nearby tracts tested**. Global Moran’s I is 0.3255 under Queen contiguity and 0.3189 under an 8-nearest-centroid graph. Both are far above the randomization expectation (−0.00347), and neither produced a permutation statistic as large as observed in 9,999 simulations (add-one upper-tail permutation p = 0.0001 for each). The estimated autocorrelation differs by only 0.0065 between definitions. This supports a strong, statistically detectable tendency for tracts with similar poverty rates—high or low—to be near one another, and does not depend materially on choosing shared-boundary versus fixed-neighbor proximity.

## Method

- **Inputs:** `acs_tx.csv` and `tracts_tx.gpkg` from the supplied data. Travis County was selected using Texas state FIPS 48 and county FIPS 453; ACS rows and tract geometries were joined by GEOID.
- **Outcome:** each tract’s poverty rate is `below_poverty_est / poverty_universe_est`. The rate is calculated from the supplied estimates, without smoothing or population weighting; each tract has equal weight in the global statistic. Of the 290 county tracts, one had a zero poverty-universe estimate, so its undefined rate was excluded; 289 tracts were analyzed.
- **Nearby definitions:** (1) Queen contiguity, where tracts are neighbors if their polygons touch at an edge or vertex; (2) each tract’s eight nearest tract centroids, measured in projected EPSG:26914 coordinates. Weights were row-standardized for both graphs. Queen neighbors averaged 6.19 per tract (range 2–12); the KNN graph has eight outgoing neighbors per tract.
- **Statistic and test:** global Moran’s I, tested against random permutations of the observed tract rates over the fixed spatial weights; 9,999 permutations, seed 202501. The reported permutation p-value is one-sided for positive spatial autocorrelation, with the add-one correction. The value 0.0001 is the smallest possible corrected p-value here (zero simulated statistics were at least as large as observed), not a claim that the probability is literally zero.

## Interpretation and caveats

The similar positive Moran’s I values and strong permutation evidence make the conclusion robust to these two reasonable neighborhood choices. This is a **global** test: it does not identify particular high- or low-poverty clusters, establish that every neighboring pair is similar, or imply causation. It also treats the supplied tract point estimates as fixed and does not incorporate their sampling uncertainty; small poverty-universe denominators can make individual tract rates noisy. The result is specific to the chosen tract geography, rate definition, and neighborhood scales (especially K=8), so other scales or local cluster analyses could yield different detail.
'''
p=os.path.join(W,'interpretation.md')
with open(p,'w') as f:f.write(text)
print(p,os.path.getsize(p),'bytes')
print('files',[(x,os.path.getsize(os.path.join(W,x))) for x in ['travis_clustering_robustness.csv','interpretation.md']])