# King County tract poverty-rate spatial autocorrelation

## Finding

The supplied tract poverty-rate estimates show strong positive geographic autocorrelation under a tract-contiguity model. Global Moran’s I is **0.431** with row-standardized Queen weights, compared with the randomization expectation **-0.0020**. In 9,999 random permutations, none produced an I at least as large as observed; the Monte Carlo pseudo-p-value is therefore at its minimum resolution (**0.0001; report as ≤ 0.0001**). Rook weights give the same conclusion (I = **0.472**, p ≤ 0.0001). This is evidence of like-with-like tract-rate patterning beyond the specified randomization null, not evidence about why the pattern exists.

## Inputs, population, and rate

Inputs were `tracts_wa.gpkg` and `acs_wa.csv` from the assigned read-only directory. King County was selected using Washington state FIPS 53 and county FIPS 033, and joined one-to-one by 11-character tract GEOID. All 495 King County polygons matched an estimate record; IDs were unique. The polygons are EPSG:4326, nonempty and valid. The files do not establish the estimate vintage or provide margins of error.

The analysis outcome is `100 × below_poverty_est / poverty_universe_est`, in percent. One tract (GEOID 53033990100, tract 9901) had a zero poverty universe and 0/0 estimates, so its rate is undefined and it was excluded before weights were built. This leaves 494 finite, nonconstant tract rates. Each tract is treated equally; the statistic is not population weighted.

## Weights and global inference

Primary weights are Queen contiguity: two tracts are neighbors if their polygons touch at an edge or vertex. This is a defensible exploratory contact-based hypothesis for areal tracts, not a claim that poverty or people interact only by boundary contact. Weights were row-standardized. IDs and row order were checked against the rate table. There are no islands; the graph has two components (492 and 2 tracts). The binary neighbor relation is symmetric, while row-standardization gives a generally asymmetric numeric weights matrix when neighbor counts differ. The two-tract disconnected component comprises GEOIDs 53033027701, 53033027702; it was retained rather than silently dropped. A map-based edge review found the Queen links follow tract topology; representative-point connectors are long in the large eastern/rural tracts, and are only a visualization of adjacency, not distance weights.

Global Moran’s I was calculated with `esda` using 9,999 permutations, a fixed random seed (20250620), and the `p_sim` permutation pseudo-p convention. Under the null, observed tract rates are exchangeable over a fixed weights graph. The observed I is positive and exceeds all simulated values; the reported floor is 1/(M+1). A companion weights sensitivity used Rook contiguity (shared edges only), same outcome, row standardization, permutation count and seed. The direction and strong inference persisted, though the effect size differed.

## Local context

A conditional-permutation Local Moran analysis was also run with Queen weights and 9,999 permutations per tract; local `p_sim` uses the one-sided conditional permutation convention. Quadrant labels use the sign of each tract’s centered rate and its standardized Queen lag: high-high and low-low are like-with-like patterns; high-low and low-high indicate potential local outliers. Software quadrant codes were cross-checked against these signs. Benjamini–Hochberg FDR was applied to all 494 local permutation p-values; 21 tracts meet adjusted q ≤ 0.05 (12 high-high, 8 low-low, 1 high-low; none low-high). These are not Gi* hot/cold spots, and local results are conditional on the selected weights and multiple-testing procedure. All tracts, not only significant ones, are in `tract_spatial_context.csv`.

## Limits

The source vintage and ACS uncertainty are unavailable in the provided inputs. Permutation p-values condition on the observed rates as fixed and do not account for survey sampling error, denominator-related precision differences, spatial trend, or covariates. Some estimated poverty-universe denominators are small. The result concerns tract-level rates for one unspecified vintage and chosen spatial support; it cannot establish causal mechanism, individual-level association, or a universal scale-independent property.
