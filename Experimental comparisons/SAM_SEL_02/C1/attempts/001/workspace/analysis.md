# Road concentration and estimated population density: Centre County, Pennsylvania

## Findings

The analysis covers **41 census tracts**. Tracts with greater mapped road length per unit of land generally also have higher estimated population per unit of land: the same-tract association is **Pearson r = 0.775** and **Spearman ρ = 0.917**. These are descriptive coefficients; ordinary correlation p-values are not used because tract observations are spatially dependent.

The association is strongly spatially structured as well. With row-standardized Queen-contiguity weights, global Moran's I is **0.532** for road density and **0.547** for population density (each expected I = -0.025; permutation pseudo-p = 0.0001 and 0.0001, respectively). Directional bivariate Moran statistics are **0.521** for road density at a tract against population density in neighboring tracts (permutation pseudo-p = 0.0001) and **0.539** for population density at a tract against neighboring road density (pseudo-p = 0.0001). With 9,999 random permutations, the smallest attainable reported pseudo-p is 0.0001; these results are thus **p ≤ 0.0001**, not p = 0.

**Important scale caveat:** both density measures divide by the same tract land area. As a sensitivity check, the partial correlation between log road length and log population estimate, controlling linearly for log land area, is only **r = 0.127**. This suggests the strong density-to-density pattern should not be read as a strong relationship between the underlying tract totals independent of tract size; compact urban tracts and their shared denominator can drive much of the apparent density association. The spatial test also remains conditional on these density definitions and the chosen weights. Overall, the results support a strong geographic co-patterning of the two mapped/estimated density surfaces, but are not causal evidence.

## Measures and processing

- **Population:** `total_population_est` from the supplied `acs_pa.csv`, joined to Census tract polygons by 11-digit `GEOID`. Density is estimated persons divided by Census `ALAND` (land area) in square kilometres. The source table does not specify its estimate vintage or uncertainty in the provided fields; the values should be treated as estimates, not exact counts.
- **Road concentration:** total mapped road-line length inside each tract divided by Census land area, in **km of mapped line per km²**. All road features intersecting the Centre County tract footprint were included without a road-class filter. Linework was projected from EPSG:4326 to **EPSG:26918 (UTM 18N)**, then geometrically unioned before clipping to avoid counting coincident duplicate mapped lines more than once. Census `ALAND`, rather than polygon area including water, is the denominator for both measures.
- The tract-level road lengths sum to **4,854.2 km**; the unique linework within the county footprint is about **4,757.6 km**. A road coincident with a shared tract boundary can be counted in each adjoining tract's intersection, so the tract sums need not equal the unique county network total. This is retained because boundary roads are part of the mapped network for both adjoining tracts.
- The output CSV contains one row per tract and includes estimated population, land area, population density, clipped road length, and road density. Density ranges in this sample are **0.97–28.79 km/km²** for roads (median 4.54) and **6.25–8,145.60 persons/km²** for population (median 388.18).

## Spatial association method

Contiguity was defined by **Queen neighbors** (shared edge or vertex), row-standardized; all 41 tracts were retained, there were **0 islands** and **1 connected component**. Arrays and weights used the same GEOID-sorted tract order. Global univariate Moran's I was assessed with 9,999 random permutations. Bivariate Moran's I used standardized variables and the directional form `z(focal)ᵀ W z(other) / n`; the neighboring variable was permuted across tracts for its randomization test. Seed: `202503`. Bivariate results are reported in both directions because the focal and spatially lagged variables are not interchangeable.

## Limitations and interpretation

These are tract-level ecological patterns; they do not establish that roads cause population concentration or vice versa. Results can change with tract boundaries (the modifiable areal unit problem), the road inventory and completeness, the population-estimate vintage, land-area denominator, boundary handling, and weights definition. Queen contiguity describes adjacency, not travel access or distance. Local cluster/hotspot tests were not run, so the global results do not identify specific significant tracts. The positive bivariate spatial statistics show cross-tract spatial co-patterning under the stated weights, not a causal effect.

## Reproducibility

Inputs: `tracts_pa.gpkg`, `roads_pa.gpkg`, and `acs_pa.csv` from the provided data directory. Processing used GeoPandas 1.2.0, Shapely 2.2.0, libpysal 4.14.1, and esda 2.9.0. The CSV was re-read and checked for 41 unique GEOIDs and finite non-missing measures.
