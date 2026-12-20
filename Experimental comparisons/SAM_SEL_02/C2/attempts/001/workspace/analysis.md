# Centre County tract roads and population: spatial-association assessment

## Finding

Across the **41 Centre County census tracts**, tracts with more mapped road length per unit land area also tend to have higher estimated population density. The tract-level association is strong: Pearson correlation **r = 0.761** (p = 7.55 × 10⁻⁹), Spearman rank correlation **ρ = 0.905** (p = 4.31 × 10⁻¹⁶), and Pearson correlation of the log-transformed densities **r = 0.932** (p = 8.62 × 10⁻¹⁹). The strong rank and log-scale associations indicate the result is not just a linear-scale artifact of a few large-density values. These are descriptive, unweighted tract-level associations, not estimates of a causal effect. The displayed Pearson/Spearman p-values are conventional tests that do not adjust for spatial dependence between tracts; treat them as nominal rather than as spatially valid significance tests. The permutation-based spatial statistics below provide the spatial-inference evidence.

Both quantities are also spatially clustered, and tracts with high road concentration tend to be adjacent to tracts with high population density (and vice versa). This supports a county-scale spatial association under the stated contiguity definitions; it does **not** mean every tract pair follows the pattern or identify why it occurs.

## Inputs and measures

- `tracts_pa.gpkg`: selected Pennsylvania Census tract polygons where state FIPS is `42` and county FIPS is `027` (Centre County); 41 unique GEOIDs. All geometries were present and valid.
- `acs_pa.csv`: 41 rows matching those GEOIDs, using `total_population_est` and the provided tract name. The file does not identify the estimate vintage or provide margins of error, so neither is inferred here.
- `roads_pa.gpkg`: selected 8,123 Centre County-tagged line features (`county_geoid = 42027`; 8,123 unique LINEARIDs), clipped by intersection to each tract. Lines were measured in **EPSG:26918 (UTM zone 18N; metres)**. The source does not identify its vintage.

Measures in `tract_roads_population.csv`:

1. **Estimated population density** = `total_population_est / (ALAND / 1,000,000)`, people per km². `ALAND` is the tract source's land area in m²; water area is not included in the denominator.
2. **Road concentration** = total length of mapped road-layer lines inside each tract / land area, km of line per km². All MTFCC classes present in the selected road layer were retained. The data include 12 `S1710` features; excluding those features reduces total clipped length by 0.388% and leaves the correlation essentially unchanged (Pearson r = 0.761; log-density Pearson r = 0.932). The CSV includes both the all-feature metric and the S1710-excluded sensitivity fields.

Road lengths were calculated after exact line–polygon intersections, not by assigning an entire road feature to its centroid or to a single tract. A feature lying exactly on a shared tract boundary can contribute to both tracts; this is a potential small boundary-related duplication. Every tract had positive road length and a matched population estimate.

## Statistics and spatial specification

| Test | Result | Interpretation |
|---|---:|---|
| Within-tract Pearson correlation, road concentration vs population density | r = 0.761; p = 7.55 × 10⁻⁹ | Strong positive linear association on the original scales. |
| Within-tract Spearman correlation | ρ = 0.905; p = 4.31 × 10⁻¹⁶ | Strong positive rank/monotonic association. |
| Pearson correlation of log road concentration vs log population density | r = 0.932; p = 8.62 × 10⁻¹⁹ | Strong positive association after reducing right-skew; not a regression slope. |
| Global Moran's I, road concentration; Queen | I = 0.503; expected I = −0.025; p_sim = 0.0001 | Road concentration is positively autocorrelated under tract contiguity. |
| Global Moran's I, population density; Queen | I = 0.547; expected I = −0.025; p_sim = 0.0001 | Population density is positively autocorrelated under tract contiguity. |
| Bivariate Moran, focal road concentration × neighboring population density; Queen | I = 0.509; p_sim = 0.0001 | Higher road concentration tends to be near higher population density. |
| Bivariate Moran, focal population density × neighboring road concentration; Queen | I = 0.530; p_sim = 0.0001 | Higher population density tends to be near higher road concentration. |

Queen weights define neighbors as tracts sharing an edge **or a vertex**, with row-standardized weights. The 41-tract graph was aligned to GEOID order, symmetric, connected (one component), and had no islands. A plausible contiguity sensitivity—Rook neighbors, requiring a shared edge—gave bivariate Moran I = **0.530** for focal road concentration / neighboring population density and **0.567** for the reverse direction; both had `p_sim = 0.0001`. Excluding S1710 lines also left the Queen bivariate statistics virtually unchanged (I = 0.509 and 0.530). Thus the positive spatial association is not sensitive to the tested Queen/Rook choice or the small S1710 line contribution.

Permutation results use 9,999 draws with fixed seeds. `p_sim = 0.0001` is the smallest reported resolution in this run, not a zero probability. The global and bivariate tests assess spatial pattern under the selected weights/randomization setup; they do not establish independent local hotspots. No tract-specific Local Moran claims are made, so no local multiple-testing map is reported.

## Geographic reading and limitations

The tract with the highest road concentration is **42027012500** (37.42 km/km²); the highest population density is **42027012100** (8,145.60 people/km²). Tract **42027012500** is also among the densest (8,086.30 people/km²), but it is very small (0.341 km²). A useful rural counterexample is tract **42027010200**: the largest tract (448.21 km²), with 6.25 people/km² and 1.47 road-km/km². These examples reflect the urban–rural contrast and common area denominator, not a causal effect. Influence checks show positive correlations persist: leave-one-tract-out Pearson r ranges from **0.664 to 0.843** and Spearman ρ from **0.898 to 0.920**; excluding the three smallest-area tracts gives Pearson r = **0.601** and Spearman ρ = **0.902**. Thus the raw-scale Pearson value is sensitive to the composition of very small/dense tracts, while the rank association remains high.

Interpret the correlation cautiously. Both measures use the same land-area denominator, so denominator structure can contribute to their association. Population density and road concentration may also both reflect broad urban–rural gradients. The tract-level result is sensitive in principle to tract boundaries and scale (the modifiable areal unit problem); no alternate geography was supplied. A road network or barrier/travel data were not supplied to test whether geographically close tracts are functionally disconnected. Population figures are estimates with unavailable vintage/uncertainty metadata, and mapped line completeness, classification, and temporal alignment cannot be independently verified from these inputs. Road concentration measures mapped line length, not traffic, capacity, access, or travel behavior. Spatial association is not causal evidence.

## Deliverables and reproducibility

- `tract_roads_population.csv`: one row per Centre County tract, GEOID-ordered, with population estimate, land area, both densities, clipped road length, feature count, S1710-excluded sensitivity fields, and WGS84 tract-centroid coordinates for mapping.
- Analysis used Python with GeoPandas, pandas, NumPy, SciPy, libpysal, and esda; observed versions: GeoPandas **1.2.0**, esda **2.9.0**, libpysal **4.14.1**. Global and bivariate Moran statistics used Queen/Rook contiguity as specified, row-standardized weights, 9,999 permutations, and fixed NumPy seeds. Correlation p-values are conventional SciPy Pearson/Spearman tests across the 41 tracts and do not adjust for spatial dependence.
