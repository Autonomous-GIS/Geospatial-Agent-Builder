# Python GIS Skill: Spatial Association Analysis

## Purpose and scope
Help a GIS analyst choose, compute, map, interpret, and verify spatial association statistics in Python. Here, *spatial association* means spatial autocorrelation/clustering of one or more mapped variables—not causal identification. Distinguish exploratory spatial data analysis (ESDA) from spatial regression: association statistics diagnose spatial pattern; spatial lag/error or other spatial models estimate relationships under explicit model assumptions.

## Core concepts
- **Spatial weights** `W=(w_ij)`: encode which observations are neighbors and how strongly. They are a substantive modeling choice, not a neutral default. Common choices: polygon Queen (shared vertex), Rook (shared edge), k-nearest neighbors, fixed distance band, distance-decay weights, and network weights.
- **Global statistic**: one summary for the study region; can hide local pockets or offsetting patterns.
- **Local statistic/LISA**: observation-specific evidence of local association; creates many simultaneous tests.
- **Positive autocorrelation**: similar values are near one another; negative autocorrelation: dissimilar values are near one another; near-zero global value means little evidence of the tested pattern under the chosen weights/null, not proof of spatial independence.
- **Spatial lag**: weighted neighbor value `Wy`; in a row-standardized weights matrix it is a weighted neighbor average.
- Results depend on scale, zoning, weights, variable definition, and null model. Report these, and test plausible alternative weights/scale choices.

## Geographic interaction defines the statistical question

**Spatial association is a hypothesis about how a phenomenon varies across meaningful places, not an intrinsic property created by a weights matrix.** Before computing Moran's I, local indicators, Getis–Ord, or bivariate statistics, establish what the observations represent, the mechanism connecting geographic units, and the null model against which the observed pattern is surprising.

Start with the geographic entity and support: census regions, monitoring sites, habitat patches, and network locations have different adjacency, sampling bias, and uncertainty. Confirm that rates use appropriate denominators and that observation vintages and spatial units are compatible. A high count in an urban county may result from its larger population; a low observation density in rural areas may arise from monitoring gaps. Neither directly proves geographic risk or process interaction.

Choose **W** from a substantive neighborhood hypothesis—shared administrative borders, travel/commuting flows, hydrological connections, or physically plausible spatial influence—not simply because Queen, KNN or a distance-band function is available. A KNN link across an impassable mountain range may be mathematically valid but scientifically wrong. Inspect islands, disconnected components, anisotropy, distance units, and sensitivity to alternative geographic scales. The variable and null must reflect spatial trend and observation effort where these affect interpretation.

**Decide which scientific question needs a statistic:** global autocorrelation summarizes regional similarity; Local Moran considers localized resemblance/outliers; Gi* concerns local high/low concentration; bivariate Moran tests directional association between a focal value and its neighbors' values. None alone identifies a mechanism or proves a causal relationship.

**Required decision record:** phenomenon and source universe, population/denominator, study support/vintage, hypothesized geographic interaction, candidate W/null/scale, inferential safeguards, geographic counterexamples, and claims the statistic cannot support.

## Select a method by question
1. **Does the geographic hypothesis concern global similarity or dissimilarity of comparable values across meaningful neighbors?** First establish the population, spatial support and process-relevant weights, then use Global Moran's I (`esda.Moran`) when that is the requested test. Positive I indicates similar values tend to be adjacent; negative I indicates dissimilar values. Use permutation inference where practical.
2. **Where are local clusters/outliers?** Local Moran's I (`esda.Moran_Local`). Quadrants: high-high (HH), low-low (LL), high-low (HL), low-high (LH). HH/LL are local clusters; HL/LH are spatial outliers relative to neighbors. Map only with an explicit significance/multiple-testing policy.
3. **Are high or low raw values concentrated?** Getis–Ord global G or local G/G* (`esda.G`, `esda.G_Local`). Prefer for hotspot/coldspot questions about concentrations of high/low values rather than Moran's similarity around the mean. G* includes the focal observation; verify the package's self-weight convention and weights transformation.
4. **Are neighboring observations locally similar in pairwise differences?** Geary's C (`esda.Geary`, `esda.Geary_Local` where supported). C is distance/difference-oriented; approximately 1 is the randomization reference, <1 positive autocorrelation and >1 negative. Its sensitivity to local contrasts differs from Moran's I.
5. **Are two attributes spatially cross-associated?** Bivariate Moran (`esda.Moran_BV`, `Moran_Local_BV`) tests association between a value at one location and a spatial lag of another attribute. It is directional/asymmetric: define which variable is at the focal location and which is lagged; verify the installed API/docstring and interpretation before reporting. Do not call it an ordinary Pearson correlation or causal effect.
6. **Are categorical values adjacent more often than expected?** Join-count statistics (`esda.Join_Counts`) for binary/categorical adjacency patterns. Define categories and weights carefully; for multilevel categories consider appropriate join-count or permutation approaches.
7. **Are point events clustered by distance/scale?** Consider point-pattern methods such as Ripley's K/L or pair-correlation functions (e.g., `pointpats`), rather than forcing polygon Moran statistics onto event coordinates. Account for study-area boundaries and inhomogeneous intensity.
8. **Is the relationship among variables the target?** Use a spatial regression/model when appropriate, then diagnose residual spatial autocorrelation. A bivariate Moran statistic alone does not estimate a conditional relationship.

## Assumptions and choices to make explicit
- Observations have valid, stable geometry/IDs and one analysis row per spatial unit; variable values align exactly with weights IDs/order.
- The spatial-weights graph represents the hypothesized interaction. Queen vs Rook, distance threshold, k, directionality, and islands can change findings. Distances require a suitable projected CRS (or geodesic method); do not measure degrees as planar distances.
- Row standardization (`transform='r'`) gives each non-island row total one and estimates neighbor averages; binary (`'b'`) preserves neighbor counts. The transformation can affect statistic and interpretation. State it, and do not assume all statistics/packages have identical transformation defaults.
- Permutation p-values test the specified spatial-randomness/randomization null, not all conceivable nulls. They are approximate and depend on permutations; choose a sufficiently large count for final inference, record seed, and avoid interpreting a p-value as effect size.
- Local testing entails multiplicity and spatial dependence among tests. Consider a stated family-wise or false-discovery adjustment (e.g., Holm or Benjamini–Hochberg), alongside the raw permutation inference; note that standard corrections' assumptions and exploratory intent matter. Avoid presenting unadjusted 0.05 maps as definitive discoveries.
- Rates/counts: raw counts may reflect population at risk or exposure. Consider appropriate rates, variance stabilization, or count/rate-specific methods; avoid arbitrary denominator choices and inspect small denominators.
- Missing values, invalid geometries, duplicate units, islands, disconnected components, and nonuniform polygons can materially alter results. Decide how to handle them rather than silently dropping/altering units.

## Operational Python workflow
1. **Inspect and define**: load with GeoPandas; confirm geometry type/validity, unique ID, numeric attribute, missingness, outliers, study extent, and analytical unit. Fix geometry only with documented justification.
2. **Choose weights from the process**: e.g. Queen/Rook for areal adjacency, KNN to guarantee a minimum neighbor count, distance band for plausible interaction radius, network weights for travel connectivity. Check `n`, IDs, islands, connected components, degree distribution, symmetry, and sparsity. For distance weights, verify CRS/units and threshold rationale.
3. **Lock alignment**: construct weights from the same ordered GeoDataFrame used for values, or explicitly align by IDs. Never rely on an accidental row order after sorting, filtering, joins, or dropping missing records. Rebuild weights after changing sample membership.
4. **Compute and infer**: choose the statistic and weights transformation; use reproducible permutations/seed. Record package versions, statistic, weights definition, transformation, permutation count, seed, and null hypothesis.
5. **Inspect output**: report estimate, expectation/reference, p-value type, and uncertainty/significance; create a Moran scatterplot or appropriate diagnostic and map local clusters with a clear legend. A significant global statistic does not establish that every area clusters.
6. **Sensitivity and communicate**: rerun plausible weights/thresholds/scales, examine outlier influence and missing-data handling, and report stable versus fragile conclusions. Describe patterns as associations, not mechanisms or causal effects.

### Minimal reproducible pattern (areal data)
```python
import geopandas as gpd
import numpy as np
from libpysal.weights import Queen
from esda import Moran, Moran_Local

# gdf must contain one row per polygon and unique stable IDs.
gdf = gpd.read_file("areas.gpkg").reset_index(drop=True)
assert gdf.geometry.notna().all()
assert gdf["area_id"].is_unique

# Check invalid geometry deliberately; do not silently discard rows.
print("invalid:", (~gdf.geometry.is_valid).sum())

w = Queen.from_dataframe(gdf)       # Queen: share at least one vertex
print("islands:", w.islands)
print("components:", w.n_components)
w.transform = "r"                 # row-standardized; state and justify

x = gdf["value"].to_numpy(dtype=float)
assert len(x) == w.n and np.isfinite(x).all()

mi = Moran(x, w, permutations=9999, seed=2025)
local = Moran_Local(x, w, permutations=9999, seed=2025)
print({"I": mi.I, "EI": mi.EI, "p_sim": mi.p_sim})
gdf["local_I"] = local.Is
gdf["local_p"] = local.p_sim
# local.q encodes quadrant; verify coding convention for the installed version.
```
For current PySAL versions, `Queen.from_dataframe` and `Moran(..., seed=...)` APIs may vary. Check installed versions/docstrings and use a lockfile/environment for reproducibility. `local.p_sim` is a permutation-based pseudo-p-value; inspect the installed documentation for its tail convention. If using `Moran_Local`, quadrant codes are commonly 1=HH, 2=LH, 3=LL, 4=HL unless the GeoDa convention option changes the coding—prefer explicit sign-based labels or verify the selected convention. Use a multiple-testing adjustment explicitly if inferential local claims are made.

Useful packages: `geopandas`, `libpysal` (weights), `esda` (ESDA statistics), `splot` (diagnostic plots), `statsmodels` (e.g. p-value adjustment), and `pointpats` for point patterns. Use the official docs for installed versions.

## Common errors and remedies
- **Weights/data misalignment**: statistics run but refer to the wrong areas. Preserve/order by stable IDs; assert `w.id_order` matches data IDs before calculation.
- **Unprojected geometry for metric distances**: threshold is in degrees or distorted units. Reproject to a suitable local projected CRS or use geodesic distances.
- **Islands or disconnected components ignored**: some areas have no neighbors and local statistics/lag behavior can be undefined or implementation-specific. Report islands, choose defensible KNN/threshold/fuzzy contiguity if suitable, or state explicit handling; do not invent neighbors silently.
- **Queen/Rook misconception**: Queen treats a shared vertex as adjacency; Rook requires shared edge. Select according to the process, not convenience.
- **Default weights/transformation or quadrant coding assumed**: print/inspect them and document exact settings.
- **Global significance interpreted as local map evidence**: use local methods, permutation inference, and multiplicity policy for location claims.
- **Unadjusted local p-values or too few permutations**: increase permutations for final analysis, set a seed, and apply/discuss multiple-testing control.
- **Spatial autocorrelation called a causal effect**: it is evidence about pattern under a null and weights definition; use a suitable design/model for causal claims.
- **Counts/rates confounded by population/exposure**: model the denominator/exposure or use suitable rate methods; inspect denominator uncertainty.
- **Testing many weights then reporting only the significant one**: disclose exploration and conduct sensitivity analysis; avoid selective inference.

### Geographic falsification before interpreting significance

Inspect an isolated/edge area, a sparsely populated polygon with an unstable rate, two near but functionally disconnected locations, and a changing geographic boundary when such cases exist. Ask whether observed clusters persist under credible interaction weights, denominators and source/area support. Compare a local HH/LL label against the raw variable and spatial lag, permutation null and multiplicity adjustment. If the pattern is explained by a broad spatial gradient, missing reporting areas or arbitrary neighbors, report that rather than declaring a substantive hotspot.

## Verification and expected outcomes
- **Data/graph checks**: IDs unique; `len(y)==w.n`; finite values; IDs/order match; CRS and units verified; islands/components/degree distribution examined. Inspect a map of the weights graph or neighbor links on a sample.
- **Simple structural tests**: for symmetric contiguity weights verify adjacency symmetry where expected; verify row-standardized non-island rows sum to approximately 1; inspect `w.s0`, `w.n`, `w.islands`, and components. Remember islands need not sum to one.
- **Reproducibility**: rerun with same data, weights, package versions, permutation count, and seed; results should match within implementation/version constraints. Use more permutations and/or independent seeds to check p-value stability near a decision threshold.
- **Sanity checks**: constant input has no meaningful variance and should not be interpreted; shuffled values should usually yield no compelling pattern beyond chance; a synthetic smooth field should tend toward positive Moran's I, while checkerboard-like alternation should tend negative. Simulations are checks, not proof.
- **Cross-check**: compare statistic/p-value and plots with a trusted implementation or manual small example; ensure plotted Moran scatter slope corresponds to the reported global Moran statistic under matching standardization/weights.
- **Interpret expected outputs correctly**: global Moran I is typically near its null expectation (often `-1/(n-1)` under standard assumptions), but exact inference depends on null/weights. Positive/negative estimates describe association direction, not strength on a universal scale. Local outputs include local statistic, quadrant, and pseudo-p-value; only supported, properly adjusted locations warrant local claims. Getis–Ord outputs are hotspot z-scores/p-values under method-specific assumptions, not Moran quadrant labels.

## Evidence and references
- PySAL `esda` manuals: Moran and Local Moran, including permutation inference and bivariate variants: https://pysal.org/esda/stable/generated/esda.Moran_Local.html ; https://pysal.org/esda/stable/generated/esda.Moran_Local_BV.html
- PySAL local spatial autocorrelation guide: https://pysal.org/esda/stable/user-guide/local_spatial_autocorrelation.html
- PySAL Getis–Ord global/local guides: https://pysal.org/esda/stable/user-guide/getisord.html ; https://pysal.org/esda/stable/user-guide/local_getisord.html
- `libpysal` weights guides and Queen/DistanceBand API: https://pysal.org/libpysal/stable/user-guide/weights/weights.html ; https://pysal.org/libpysal/stable/generated/libpysal.weights.Queen.html ; https://pysal.org/libpysal/stable/generated/libpysal.weights.DistanceBand.html
- Implementation/visualization example (PySAL `splot`): https://github.com/pysal/splot/blob/b8361cb5f4685d0945e08cbf9172ba701ce57c44/splot/_viz_esda_mpl.py

Treat software APIs and statistical conventions as versioned: verify against the installed package documentation before execution or publication.
