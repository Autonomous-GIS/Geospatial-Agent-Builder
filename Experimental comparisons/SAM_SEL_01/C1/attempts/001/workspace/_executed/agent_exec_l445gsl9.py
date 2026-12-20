import os, json
ws=os.environ['AGENT_WORKSPACE']
text='''# Methods: King County tract poverty-rate spatial pattern

## Question and data

The analysis tests whether estimated poverty rates vary spatially among Census tracts in King County, Washington, beyond what would be expected if the observed tract rates were randomly assigned to the same spatial units. Inputs were `acs_wa.csv` and the Washington tract polygons in `tracts_wa.gpkg`. Tracts were selected by GEOID prefix `53033` (King County, Washington) and matched one-to-one by 11-digit GEOID. All 495 King County polygon records matched an ACS table record.

The tract poverty-rate estimate is calculated as `below_poverty_est / poverty_universe_est`. One tract (GEOID `53033990100`, Census Tract 9901) has a zero poverty-universe estimate and zero below-poverty estimate, so its rate is undefined. It is retained in `tract_spatial_context.csv` with a null rate and explicitly marked excluded; weights are constructed only after this exclusion. The analysis therefore uses 494 tracts. No other missing/nonfinite poverty rates were found. The included King County geometries are nonempty and valid. Polygon weights are topology based, so no distance calculation or projected CRS is needed; the source layer is EPSG:4326.

The inputs identify values as estimates, but do not supply the estimation vintage, standard errors, margins of error, or replicate estimates. Rates are therefore treated as fixed observed values for spatial randomization; sampling uncertainty is not propagated.

## Global test (primary evidence)

Global Moran's I was used because the outcome is numeric and the question concerns overall similarity of neighboring values. Primary spatial weights are Queen contiguity: two polygons are neighbors if they share an edge or a vertex. Weights are row-standardized (`R`), so each tract's neighboring values contribute with weights summing to one. The 494-observation weights have no zero-neighbor tracts and have two connected components (one component of 492 tracts and one of 2 tracts); both components were retained without artificial links. Neighbor counts range from 1 to 12 (median 6). Data rows were kept in the exact order used to build the weights and calculate the statistics.

The observed Queen-weighted Moran's I is **0.43075**, versus a randomization expectation of **-0.00203**. Inference used 9,999 permutations (seed `20250308`), randomly reassigning the observed tract rates among the fixed tract locations. The permutation pseudo-p is **0.0001**, the smallest attainable value with 9,999 permutations and the plus-one correction (zero simulated statistics as or more extreme in the selected tail). Thus the result is reported as **p <= 0.0001 at this permutation resolution**, not as a p-value of zero. It is strong evidence of positive global spatial autocorrelation under this null and weights definition.

As a weights sensitivity check, Rook contiguity (shared edge only), also row-standardized, gives Moran's I **0.47243** and permutation pseudo-p **0.0001** (9,999 permutations; same seed and rate values). The positive global conclusion is not dependent on counting vertex-only contact as adjacency. This alternative changes the statistic, as expected when the neighborhood graph changes.

## Local exploratory context

Local Moran's I (LISA) was calculated with Queen weights and 9,999 conditional random permutations (seed `20250308`). Local pattern labels use the sign of a tract's standardized poverty rate and the sign of its row-standardized spatial lag: high-high, low-low, high-low, and low-high. A pattern label alone is not a significance claim. The tract CSV reports each local pseudo-p, plus Benjamini-Hochberg adjusted p-values across all 494 tracts (FDR alpha 0.05). There are 114 tracts with unadjusted local pseudo-p < 0.05 and 21 after BH-FDR adjustment. The adjusted significant patterns are 12 high-high, 8 low-low, and 1 high-low; no low-high patterns pass the BH threshold. Local testing is exploratory; FDR adjustment does not account for ACS estimation error.

## Interpretation and limits

The global result supports the conclusion that similar estimated poverty rates are geographically clustered among King County tracts, relative to spatial randomization of these tract values. It does not mean every tract belongs to a significant cluster, and it does not establish why the pattern exists or support a causal claim. Results are conditional on this tract geography, county boundary, chosen contiguity rule, row standardization, and values supplied. Tract aggregation and boundary choices (MAUP), broad spatial trends, unequal rate precision, and uncertainty in the underlying estimates may affect conclusions. The global result should be distinguished from the local cluster classifications.

## Reproduction and outputs

The workflow used GeoPandas, libpysal, esda, NumPy, pandas, and statsmodels (installed versions recorded in `king_spatial_pattern.json`). Queen and Rook weights were rebuilt after removing the undefined-rate observation. Global Moran tests used `esda.Moran(..., transformation='r', permutations=9999)` with NumPy RNG seeded to `20250308`; local tests used `esda.Moran_Local(..., transformation='r', permutations=9999, seed=20250308, n_jobs=1)`. Local p-values were adjusted with statsmodels `multipletests(..., method='fdr_bh', alpha=0.05)`. The CSV is keyed by GEOID and contains rate inputs, calculated rate, Queen neighborhood context, local statistic, unadjusted and adjusted local inference, pattern, and inclusion status. The JSON contains the global and sensitivity results, local summary, assumptions, and limitations.
'''
with open(ws+'/methods.md','w') as f:f.write(text)
# Verify artifacts parse, rows, core required values, and no accidental NaN JSON.
r=json.load(open(ws+'/king_spatial_pattern.json'))
import pandas as pd, geopandas as gpd
c=pd.read_csv(ws+'/tract_spatial_context.csv',dtype={'GEOID':str})
assert len(c)==495 and c.GEOID.nunique()==495
assert (c.analysis_status=='included').sum()==494
assert r['primary_global_test']['observed_I']>0.4 and r['primary_global_test']['permutation_pseudo_p']<=0.0001
assert len(text)>1000
geom=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/tracts_wa.gpkg')
kg=geom[geom.GEOID.str.startswith('53033')]
print('validated artifacts',len(c),c.analysis_status.value_counts().to_dict(),'geometry valid',kg.geometry.is_valid.all(),'nonempty',(~kg.geometry.is_empty).all())
print('files',[(x,os.path.getsize(ws+'/'+x)) for x in ['king_spatial_pattern.json','tract_spatial_context.csv','methods.md']])