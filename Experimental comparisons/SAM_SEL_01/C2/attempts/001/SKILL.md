# Python spatial autocorrelation analysis

## Capability and boundaries

Use this guide to plan exploratory global and local spatial autocorrelation analyses for spatially indexed attributes in Python. It applies to points and areal units when each observation represents a meaningful spatial unit and a defensible neighbor relation can be defined. It does not prescribe a study-specific scale or weights matrix. It is not a spatial regression recipe, causal design, point-process analysis, or spatiotemporal autocorrelation workflow; for those, use methods designed for the data-generating process. Analyses of regression residuals are diagnostics and require a correctly specified model and residual-specific interpretation.

Typical stack: GeoPandas, `libpysal` for spatial weights, and `esda` for exploratory statistics. Check installed versions and exact APIs: PySAL classes, signatures, p-value fields, and RNG behavior can change. The snippets below follow the documented `esda.Moran` and `esda.Moran_Local` interfaces; adapt after checking the installed docs.

## Geographic reasoning before testing spatial autocorrelation

**Spatial autocorrelation is an empirical relationship among geographic observations under a hypothesized pattern of interaction.** Do not select Moran's I, Gi*, neighborhood size or the permutation scheme simply because a library provides them. Define the phenomenon, the spatial process that might connect places, and the measurement support first.

1. **Identify the geographic object and value.** Ask whether the data are individual points, zones, rates, exposure counts, sampled environmental fields or modeled residuals. Determine whether the population at risk, temporal support, uncertainty or sampling design makes values comparable. Repeated observations at one location do not automatically imply independent spatial units.
2. **State the expected interaction mechanism.** Border contact can represent adjacency, Euclidean distance can approximate spatial influence in some continuous processes, and roads, rivers or migration networks may define more meaningful neighbor relations in others. Do not assume near-in-coordinate-space means connected in the relevant process.
3. **Specify the alternative scientific explanations.** Like-with-like patterns may reflect real diffusion, shared environmental conditions, socioeconomic stratification, an unmeasured covariate, data collection footprints or administrative aggregation. The statistic tests association conditional on the weights and null; it does not identify a cause.
4. **Choose the inferential question.** Use global Moran/Geary for overall neighbor similarity, local Moran for local association/outliers, Gi* for concentration of high/low values and appropriate categorical tests for nonnumeric data. Distinguish descriptive map patterns from inferential evidence and align permutation/adjustment choices with the sampling process.
5. **Predefine scale and sensitivity.** Choose candidate weights, thresholds, transformations and spatial units from substantive knowledge or a declared sensitivity range, not by hunting a low p-value. Check heterogeneity and MAUP, especially where administrative polygons differ in area or population.

**Required decision record:** phenomenon and observed unit, geographic interaction mechanism, weights/scale, variable and denominator, statistical target/null, spatially plausible confounders, and interpretive limits.

## Concepts and choosing a method

Spatial autocorrelation asks whether values at locations related by a specified spatial weights structure tend to be similar or dissimilar. It is a property of an attribute **relative to a chosen set of spatial units, weights, and scale**, not a universal property of a variable.

- **Global Moran's I**: broad signed summary of similarity among neighbors. Positive values indicate more like-with-like association than the null expectation; negative values indicate neighboring dissimilarity. Its magnitude and null expectation depend on weights and data; do not treat its range as universally limited to [-1, 1]. A global result can conceal local contrasts.
- **Geary's C**: based more directly on differences between neighboring values; useful when local dissimilarities are the focus. Its direction is opposite to Moran's I's intuitive direction: values below its null/reference indicate positive similarity.
- **Getis-Ord G / Gi\***: use when the question concerns concentration of high or low values (hot/cold spots), rather than general similarity or high-low outliers. Know whether the variant includes the focal unit.
- **Local Moran (LISA)**: identifies local association and can classify high-high and low-low clusters and high-low / low-high spatial outliers. Local indicators are not simply a map of the global statistic.
- **Join counts / local join counts**: use for binary or categorical data; numeric Moran on arbitrary category codes is generally meaningless. For multiple categories, select an appropriate category-specific or multivariate method.
- For rates, counts with unequal exposure, marked point patterns, multivariate association, heteroskedasticity, or space-time processes, choose a method respecting denominators, sampling model, and data type. Do not analyze raw counts as though they had equal exposure without justification.

Use global analysis for an overall test/summary; use local analysis when the question asks where association occurs. Choose method from the substantive question and variable type, not from which map looks most interesting.

### Test the neighborhood model against geography

Before computing statistics, view a small representative subset of edges on a map and explain why they should correspond to influence. In a mountain valley, Euclidean nearest neighbors across a ridge might not interact; administrative neighbors may share a border without meaningful movement; KNN can link isolated rural sites across great distances. Inspect connectivity, directedness, islands and edge lengths in the original geographic setting, and verify the neighbor graph is consistent with the hypothesized process.

When weights are ambiguous, compare predeclared credible alternatives (e.g., edge adjacency versus k-nearest neighbors, or a process-based distance band) and report how effect size, local patterns and inference change. Do not silently tune weights to produce significance. If substantial conclusions depend on the weight construction, report that they are *conditional on a spatial interaction model*, not a geographic property established independently of scale.

## Weights are the spatial hypothesis

Weights encode which observations influence each other and how strongly. Common choices:

- **Contiguity** for areal units: Queen includes shared vertices; Rook requires shared edges. Useful when contact between regions is meaningful.
- **Distance band** for a defined interaction range; use coordinates in a suitable projected CRS with meaningful linear units, not degrees.
- **K-nearest neighbors** for point or irregularly distributed units when every observation should have neighbors. KNN may be asymmetric; symmetrize only if the scientific definition requires it.
- **Network, travel-time, or other domain graph** when interaction follows roads, rivers, flows, administrative links, or accessibility rather than Euclidean proximity.

Choose scale from theory, process knowledge, sampling design, or a predeclared sensitivity plan. Do not select a threshold solely to obtain significance. Row standardization makes weighted lags comparable to a weighted neighbor average but changes the weighting interpretation; binary weights represent equal edge weights, not equal total influence for units with differing neighbor counts. Report the coding/standardization used.

Inspect neighbor count distribution, islands (units with no neighbors), connected components, symmetry/direction, and map of edges. Sliver polygons, invalid geometries, multipart features, coastal units, and topology precision can change contiguity. Do not silently drop islands: diagnose them and decide whether to revise weights, use a justified alternative, model separately, or retain them with an explicit supported convention. A zero-lag island convention is not equivalent to having meaningful neighbors.

## Data preparation and implementation

1. Define the observational unit, variable, hypothesis/null, and analysis scale. Check whether aggregation, uneven area, population/exposure, spatial trend, or the modifiable areal unit problem may dominate interpretation.
2. Work from one analysis table with a stable unique ID. Explicitly handle missing/nonfinite values **before** building weights. Apply identical filtering and row order to geometry, attribute, and weights. Do not allow a join or sort to silently reorder one of them.
3. Check geometry validity/emptiness and CRS. Reproject before metric distance weights. Review duplicate/coincident geometries and topology repairs; retain and report the decisions.
4. Build weights and audit their IDs, islands, connectivity, cardinalities, and mapped edges. Justify the weights and compare plausible alternatives as sensitivity analysis.
5. Validate that the attribute is finite and nonconstant. Decide how to handle zero variance and missing data; these are not routine reasons to force a statistic.
6. Compute statistic and inference with documented assumptions, permutation count, alternative/tail, and reproducibility settings.

Illustrative workflow for a cleaned polygon GeoDataFrame `gdf` with one row per unit and numeric column `value` (choose a weights object appropriate to the study; Queen is only an example):

```python
import numpy as np
from libpysal.weights import Queen
from esda import Moran, Moran_Local

# Establish deterministic row order before both weights and y.
gdf = gdf.reset_index(drop=True).copy()
assert gdf.geometry.notna().all() and (~gdf.geometry.is_empty).all()
assert gdf["unit_id"].notna().all() and gdf["unit_id"].is_unique

# Apply the same complete-case policy to geometry and attribute before weights.
keep = np.isfinite(gdf["value"].to_numpy(dtype=float))
gdf = gdf.loc[keep].reset_index(drop=True)
y = gdf["value"].to_numpy(dtype=float)
if len(y) < 2 or np.all(y == y[0]):
    raise ValueError("Need at least two nonconstant finite observations")

w = Queen.from_dataframe(gdf)  # example only; confirm API/ID behavior for installed version
print("n, islands:", w.n, w.islands)
print("neighbor counts:", w.cardinalities)
assert w.n == len(y)
# Confirm the weights ID order matches the table order using the installed API.
# E.g., inspect w.id_order and compare to the IDs used when constructing w.

# Global Moran: seed support/RNG behavior differs among versions; inspect the API.
mi = Moran(y, w, transformation="r", permutations=999)
print("I, EI, permutation p:", mi.I, mi.EI, mi.p_sim)

# Local Moran uses conditional local permutations; documented API has seed.
local = Moran_Local(
    y, w, transformation="r", permutations=999,
    seed=2025, geoda_quads=True
)
gdf["local_I"] = local.Is
gdf["local_p_sim"] = local.p_sim
# Verify quadrant convention before assigning labels from local.q.
gdf["quadrant_code"] = local.q
```

This is an API-oriented sketch, not a turnkey data-cleaning or inference solution. `Queen.from_dataframe` ID defaults and seed/RNG behavior can vary with installed `libpysal`/`esda`; consult their installed documentation and explicitly establish/verify IDs. If filtered rows are excluded, construct geometry, y, and weights from precisely that filtered table. Do not use a raw field index after filtering unless the alignment is revalidated.

A small optional, dependency-free preflight helper is provided in [`autocorr_checks.py`](autocorr_checks.py). `audit_inputs(ids, values, weights_ids)` checks duplicate IDs, value finiteness/constant values, lengths, and order; it does not establish valid geometries, correct statistical assumptions, CRS suitability, or correctness of a weights graph. Its self-authored cases are in `autocorr_checks_cases.json`.

For global Moran's I inspect `I`, `EI`, and the actual inferential p-value field. In current documented `esda.Moran`, `p_sim` is permutation-based and one-tailed; analytical p-values use other fields and the analytical `two_tailed` option. Do not conflate them. For local Moran, inspect `Is`, `q`, and `p_sim`; current documentation describes local permutation p-values as one-sided and documents `geoda_quads` because quadrant labels may differ. Confirm installed-version semantics instead of assuming fields or tails.

Permutation inference compares the observed statistic to a simulated null distribution. More permutations improve p-value resolution but cost time; with M permutations, the usual Monte Carlo floor is approximately 1/(M+1). Choose M based on desired resolution and report it. Fix the RNG seed for reproducibility where the API allows; global and local classes may expose different seed mechanisms. State whether the null is spatial randomness/randomization or another design-specific null. Analytical normal approximations can be fast but depend on assumptions; do not report a z-score or p-value without identifying the inference used and its sidedness.

### Geographic interpretation beyond significance

Interpret local high-high and low-low patterns in terms of the actual variable, population and geography, not as automatic causal hotspots. A statistically significant area can arise from a tiny but precise contrast, a shared background factor, a boundary artifact or an unusually dense sampling region; significance is not synonymous with substantive magnitude. For prominent local findings, inspect the raw value, its neighbors, local data quality, meaningful contextual layers and alternative weight specifications. Note whether geographic heterogeneity or spatial confounding makes a simple narrative doubtful.

When reporting map results, distinguish: observed pattern, statistic under stated weights, evidence against its null, and a potential domain explanation that has *not* been causally tested. Never say the test proves diffusion, discrimination, pollution transfer or another mechanism merely because adjacent areas are correlated.

## Local inference and interpretation

A Local Moran quadrant is defined by the focal value relative to its center and the spatial lag relative to its center. With the familiar convention: high-high and low-low indicate like-with-like local association; high-low and low-high indicate potential spatial outliers. Software quadrant codes are not universal; inspect the installed documentation and verify by plotting/cross-checking the scatterplot before labeling maps. A high-high label is not synonymous with a statistically significant hotspot. For hotspot concentration use a suitable Getis-Ord statistic.

Local analysis tests many locations, often with dependent tests. At nominal alpha, some apparent discoveries are expected by chance. Predefine a multiplicity approach suited to the purpose (e.g. false-discovery-rate control or family-wise error control), report whether p-values are adjusted, and avoid presenting unadjusted significance as definitive. Conditional local permutations preserve the focal observation while evaluating its neighborhood; do not substitute global shuffling without checking the null design. Local results are often sensitive to weights, scale, sparse neighborhoods, and multiple-testing choices. Show uncertainty and sensitivity, not only a categorical cluster map.

Interpret results conditionally: name the variable, units, time (if relevant), weights and scale, statistic, sign/magnitude, null and inferential method, permutation count/seed, islands and missingness, and multiplicity handling. Statistical significance is not practical importance. A nonsignificant result is lack of evidence under the specified method, not proof of spatial independence. Association does not explain a mechanism or establish causation. Global and local findings can differ without contradiction. Avoid causal language unless supported by a separate causal design.

## Common failure modes and checks

- **Wrong CRS / distance units**: degree-based thresholds mistaken for meters, or distorted distances. Verify CRS units and project appropriately.
- **Misaligned rows and weights**: statistic runs but analyzes wrong attributes against neighbors. Assert IDs/order and dimensions immediately before computation; test a known hand-calculated small example where feasible.
- **Silent missing-value behavior**: NaNs, dropped rows, or imputation change data or invalidate weights. Report affected observations and apply one consistent policy.
- **Unnoticed islands / disconnected graph**: result may treat islands specially or omit interactions. Inspect and map; never conceal the handling.
- **Topology artifacts**: slivers or invalid geometries create unexpected links. Inspect neighbor edges and source geometry; document fixes.
- **Wrong statistic for variable/question**: categorical codes passed to continuous Moran, raw rates/counts ignored, or Gi* used to infer outliers. Select statistic according to scale and target.
- **Overclaiming a p-value**: unknown null, tail, analytical/permutation field, low Monte Carlo resolution, or many local tests. Report these explicitly and account for multiplicity.
- **Quadrant/map mismatch**: custom row order or differing software quadrant conventions creates incorrect cluster colors. Compare quadrant codes to scatterplot and geometry IDs.
- **Scale fishing / MAUP**: conclusions depend on aggregation and weights. Prejustify alternatives, compare them, and describe instability.
- **Treating significance as cause**: these statistics summarize spatial association; they do not identify why it occurs.

A useful verification record includes data/table and stable-ID provenance; CRS and geometry checks; versions; weights definition and diagnostics; observations/islands; statistic, weight transform, null, inference/tail and permutations; result fields; multiple-testing procedure; and sensitivity outcomes. Verify no output has been reordered before joining it back to geometries.

## Evidence and validation status

The guidance is grounded in the official current PySAL `esda` API/tutorial and `libpysal` weights documentation linked in the build references. The local Moran paper record was inaccessible at the publisher, so no claim depends on inspecting its full text. API availability and extracted documentation were checked, but this package has no executed end-to-end data test or independent evaluation cases. Treat code as a version-aware template and validate it on a small known dataset before analysis.

## Decision rules and supporting evidence

### select-and-audit-weights

When: Before any autocorrelation statistic, when neighborhood relation is not already dictated by a network/design.

Action: Choose contiguity for areal contact (Rook for shared edges, Queen including shared vertices), distance/kNN for proximity or point data, or a domain-specific graph when interactions follow networks; justify scale and standardization. Audit islands, components, degree distribution, IDs/order, symmetry and mapped links; compare plausible alternatives as sensitivity checks.

Limits: No weights definition is universally correct. Project coordinates for metric distances. Do not silently remove islands or assume row-standardization repairs an unsuitable graph; KNN can be asymmetric, and islands need explicit treatment.

Check: Confirm weights ID order equals analysis row order, inspect w.n, w.islands, cardinalities and plot edges over geometry; test row sums when row-standardized and report graph connectivity/symmetry.

Sources: [Spatial Weights — libpysal v4.14.1 Manual](https://pysal.org/libpysal/v4.14.1/user-guide/weights/weights.html), [Spatial Weights — libpysal v4.14.1 Manual](https://pysal.org/libpysal/v4.14.1/user-guide/weights/weights.html)

### choose-global-statistic-inference

When: When testing whether a numeric attribute has overall spatial association, after defining units, outcome, null and weights.

Action: Use global Moran's I as a broad, signed summary of neighboring similarity; Geary's C emphasizes local differences, while Getis-Ord G tests concentration of high or low values and join-count statistics suit categorical attributes. Use a clearly stated analytical reference or permutation reference with a documented permutation count; choose one-/two-sided alternative from the hypothesis, not after seeing results. For reproducibility, check whether the installed global API supports a seed or requires an explicit library RNG setup.

Limits: I is not restricted to -1..1 under every weights configuration, and it is not a measure of mechanism. The null and inference (normality/free sampling vs randomization; permutation scheme) affect p-values. Permutation p-values have finite resolution; multiple weights/outcomes constitute analytical flexibility.

Check: Check package documentation for actual tail convention, seed API and p-value field; report I, null expectation/reference, p and inference type, permutation count; compare plausible justified weights and inspect scatterplot.

Sources: [esda](https://pysal.org/esda/stable/generated/esda.Moran.html), [https://pysal.org/esda/stable/user-guide/global_morans_i.html](https://pysal.org/esda/stable/user-guide/global_morans_i.html)

### interpret-local-statistics

When: When question requires locating clusters/outliers or local variation rather than only an overall summary.

Action: Use local Moran for similar high-high/low-low clusters and dissimilar high-low/low-high spatial outliers; use Getis-Ord Gi* for local high/low concentration, local join counts for binary categories, or local Geary when local dissimilarity is the target. Use the intended local permutation null, map only interpretable results and account for many correlated tests with an explicit multiplicity strategy (e.g. FDR or conservative family-wise control).

Limits: Local statistics are not equivalent to the global test, local significance does not establish mechanism, and quadrant coding differs across software options. Do not label all significant positive local Moran values 'hotspots'; verify the high/low quadrant and field conventions.

Check: Cross-check quadrant IDs using documented geoda_quads setting, compare output length/order to geometry, map significant classes and adjusted p-values; rerun seed and plausible weights and note classification stability.

Sources: [https://pysal.org/esda/stable/user-guide/local_spatial_autocorrelation.html](https://pysal.org/esda/stable/user-guide/local_spatial_autocorrelation.html), [https://pysal.org/esda/stable/user-guide/local_spatial_autocorrelation.html](https://pysal.org/esda/stable/user-guide/local_spatial_autocorrelation.html)

### data-alignment-validity

When: When preparing GeoDataFrame attributes and spatial weights for inference.

Action: Create one analysis table with unique stable IDs, explicitly handle missing/nonfinite values before constructing weights, apply identical row filtering/order to geometry, y and weights; verify CRS and valid/nonempty geometries before contiguity construction. Record PySAL versions and set a local permutation seed; inspect exact installed API and result fields before production use.

Limits: Dropping missing rows after creating weights invalidates alignment; arbitrary imputation changes the estimand. Coordinate reprojection is required for distance weights with metric thresholds. Coincident/duplicate geometries and slivers can alter topology; report repairs and ensure IDs are retained.

Check: Assert unique row IDs; len(y)==w.n==len(geometry); compare w.id_order to IDs where supported; assert finite nonconstant y and inspect all dropped rows/islands. Test row-standardized lag scale and reproducibility under fixed seed.

Sources: [esda](https://pysal.org/esda/stable/generated/esda.Moran_Local.html), [esda](https://pysal.org/esda/stable/generated/esda.Moran.html)

### bounded-interpretation

When: When presenting results, whether significant or not.

Action: State the attribute and spatial units, weights relationship/standardization/scale, statistic and observed magnitude, null/permutation or analytical inference, p-value and multiplicity handling, islands/missingness, and sensitivity. Describe evidence for positive/negative/weak association as an attribute pattern at the chosen scale; distinguish no evidence from proof of no association and avoid causal or mechanistic claims.

Limits: A p-value is not effect size or practical importance. Aggregation, spatial scale, uneven areal size/rates, spatial trends and the modifiable areal unit problem can drive patterns. Global null result can coexist with localized patterns; map-based exploration may be post hoc.

Check: Audit each sentence against recorded analysis choices and confirm it does not infer causes, universal scale-invariant patterns, or certainty from nonsignificance; include sensitivity and a plain-language magnitude summary.

Sources: [https://pysal.org/esda/stable/user-guide/global_morans_i.html](https://pysal.org/esda/stable/user-guide/global_morans_i.html), [https://pysal.org/esda/stable/user-guide/local_spatial_autocorrelation.html](https://pysal.org/esda/stable/user-guide/local_spatial_autocorrelation.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independent reference suite or user dataset was supplied; the only executable checks were four self-authored cases for the dependency-free preflight helper, not validation of PySAL statistics.
- The GeoPandas/libpysal/esda analysis snippet was not executed end-to-end in a pinned environment. Verify installed API signatures, quadrant coding, weight ID semantics, and random-number behavior before use.
- Guidance is scoped to exploratory spatial autocorrelation for spatially indexed attributes; specialized point-process, causal, spatial regression, network, and spatiotemporal analyses require additional methods.
