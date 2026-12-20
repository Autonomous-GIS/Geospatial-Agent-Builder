# Spatial Autocorrelation Analysis with Python GIS

## Purpose

Use this skill to plan, implement, interpret, and verify spatial autocorrelation analyses in Python. It covers global and local statistics for polygon, point, and raster-derived data, with an emphasis on defensible spatial weights, reproducible inference, and careful interpretation.

Spatial autocorrelation measures whether values at nearby locations are more alike or more different than expected under a stated null model. It is **not** evidence of causation, and its results depend on the spatial units, variable, weights, and inference procedure used.

---

## 1. Choose the analysis

| Question | Suitable method | Typical interpretation |
|---|---|---|
| Are values globally clustered or dispersed? | Global Moran’s I | Positive values generally indicate similarity among neighbors; negative values indicate dissimilarity. |
| Is local similarity or dissimilarity present at specific locations? | Local Moran’s I (LISA) | Identifies high–high and low–low clusters, plus high–low and low–high spatial outliers. |
| Where are high or low values concentrated? | Local Getis–Ord Gi* | Identifies local concentrations of high or low values. |
| Is spatial association sensitive to distance? | Spatial correlogram or repeated analyses with alternative weights | Shows how results vary across neighborhood definitions or distance scales. |
| Are model errors spatially patterned? | Moran’s I on model residuals | Diagnoses remaining spatial structure; it does not by itself specify the correct model. |

Use **global** statistics for an overall pattern and **local** statistics to locate patterns. A global statistic can be weak even when strong local clusters exist, or strong while local patterns vary in direction.

### Important distinctions

- **Moran’s I** measures association between values and spatially lagged values.
- **Geary’s C** is another global measure, more sensitive to local differences. Values below 1 usually indicate positive autocorrelation; values above 1 usually indicate negative autocorrelation.
- **Getis–Ord Gi*** focuses on local concentrations of high or low values. It does not produce the same cluster/outlier classification as Local Moran’s I.
- For counts, rates, or model outcomes, assess whether the raw variable is appropriate. Counts often reflect population or exposure; analyze suitable rates or model residuals when appropriate.

---

## 2. Plan the analysis before coding

### Define the observational units and variable

Confirm that each row represents the intended spatial unit and that the analyzed variable is meaningful at that unit. Check:

- Stable, unique identifiers.
- Missing, non-finite, or suppressed values.
- Whether the variable is a count, rate, proportion, continuous measure, or model residual.
- Extreme values, skew, and possible data errors.
- Whether spatial units vary substantially in area or population.

Do not treat a rate as equally reliable across areas when denominators differ greatly without considering stabilization, modeling, or uncertainty. Do not interpret autocorrelation of raw counts as spatial dependence if counts mainly reflect exposure or population size.

### Choose spatial weights to match the process

Weights formalize which locations are considered neighbors. There is no universally correct weight matrix; justify it substantively and test reasonable alternatives.

- **Queen contiguity:** polygons sharing an edge or vertex. Common for areal data.
- **Rook contiguity:** polygons sharing an edge. Excludes vertex-only neighbors.
- **Distance band:** locations within a specified distance. Use a defensible distance and a projected coordinate system.
- **k-nearest neighbors (KNN):** each location is connected to a fixed number of nearest locations. Useful when distance bands create isolated observations, but can connect locations across barriers or at very different distances.
- **Network or barrier-based weights:** prefer these when travel, flow, coastlines, mountain ranges, or other barriers define meaningful proximity.

Consider whether weights should be binary, row-standardized, or otherwise transformed. Row-standardization gives each non-island location a row sum of one, so neighboring values contribute as an average. Binary weights retain raw neighbor counts. Transformation can affect the statistic and should be reported.

For point distances, confirm the CRS uses appropriate linear units. Do not calculate Euclidean distances directly from longitude and latitude. For polygon contiguity, inspect geometry validity, topology, and the definition of shared boundaries.

---

## 3. Core Python workflow

Typical packages:

```bash
pip install geopandas libpysal esda
```

Pin and record package versions for reproducibility. APIs can differ between releases; consult the installed version’s documentation if constructor or permutation options differ.

### Prepare data and create polygon-contiguity weights

This example assumes a GeoDataFrame with a unique ID column and a numeric variable. It drops records with missing or non-finite values **before** constructing weights so that observations and weights stay aligned.

```python
import numpy as np
import geopandas as gpd
from libpysal.weights import Queen
from esda import Moran, Moran_Local, Geary

id_col = "area_id"
value_col = "rate"

gdf = gpd.read_file("areas.gpkg")

# Require unique, non-null IDs and make them the index used by the weights.
if gdf[id_col].isna().any() or not gdf[id_col].is_unique:
    raise ValueError("Area IDs must be non-null and unique.")

gdf = gdf.set_index(id_col, drop=False)

# Keep only valid observations before building the weights.
values = gdf[value_col].to_numpy(dtype=float)
valid = np.isfinite(values)
gdf = gdf.loc[valid].copy()

if len(gdf) < 3:
    raise ValueError("Too few valid observations for spatial autocorrelation analysis.")

# Repair or investigate invalid geometries rather than silently ignoring them.
if (~gdf.geometry.is_valid).any():
    raise ValueError("Invalid geometries found; repair or investigate them first.")

# Queen contiguity. use_index=True makes the GeoDataFrame index the weight IDs
# in current libpysal versions.
w = Queen.from_dataframe(gdf, use_index=True)

# Align values explicitly to the weights' ordering.
y = gdf.loc[w.id_order, value_col].to_numpy(dtype=float)

# Inspect connectivity before proceeding.
print("Observations:", len(y))
print("Weight IDs:", w.n)
print("Islands:", w.islands)
print("Components:", w.n_components)
print("Neighbor counts:", {
    "min": min(w.cardinalities.values()),
    "max": max(w.cardinalities.values()),
})

# Row-standardize for an average-neighbor interpretation.
w.transform = "r"

# Set a seed for reproducibility. Exact reproducibility can also depend on
# package version and parallelization settings.
np.random.seed(2025)

mi = Moran(y, w, permutations=999)
geary = Geary(y, w, permutations=999)

print("Moran I:", mi.I)
print("Moran expectation:", mi.EI)
print("Moran permutation p:", mi.p_sim)
print("Geary C:", geary.C)
print("Geary permutation p:", geary.p_sim)
```

**Alignment rule:** the value vector must follow `w.id_order`, not an assumed row order. A mismatch can produce plausible-looking but invalid results.

If `use_index=True` is unavailable in the installed version, use that version’s documented ID argument or create weights from a GeoDataFrame indexed by the intended IDs. Always verify `w.id_order` and align the data explicitly.

### Local Moran’s I (LISA)

```python
local = Moran_Local(y, w, permutations=999)

# Assign results in exactly the same ID order as the weights.
gdf.loc[w.id_order, "local_I"] = local.Is
gdf.loc[w.id_order, "local_p_sim"] = local.p_sim
gdf.loc[w.id_order, "local_quadrant"] = local.q

# Example labels for the common PySAL quadrant convention:
# 1 = high-high, 2 = low-high, 3 = low-low, 4 = high-low.
# Check the installed version's documentation before relying on this mapping.
quadrant_labels = {
    1: "high-high",
    2: "low-high",
    3: "low-low",
    4: "high-low",
}
gdf["local_pattern"] = gdf["local_quadrant"].map(quadrant_labels)

alpha = 0.05
gdf["local_significant"] = gdf["local_p_sim"] <= alpha

# Only report a cluster/outlier label where the chosen significance rule passes.
gdf["reported_pattern"] = np.where(
    gdf["local_significant"],
    gdf["local_pattern"],
    "not significant",
)
```

A quadrant indicates the direction of a local association, not whether it is statistically significant. A common map displays only locations passing a stated significance rule, while retaining the underlying statistic and p-value in the output.

### Local Getis–Ord Gi*

```python
from esda import G_Local

# For Gi*, the self-neighbor convention matters. Specify it deliberately.
gi_star = G_Local(y, w, transform="B", star=True, permutations=999)

gdf.loc[w.id_order, "gi_star_z"] = gi_star.Zs
gdf.loc[w.id_order, "gi_star_p_sim"] = gi_star.p_sim
```

Check the installed `esda` documentation for the statistic’s weight-transform and self-inclusion conventions. Report those choices. A high positive Gi* z-score indicates a local concentration of high values under the chosen setup; a strongly negative z-score indicates a local concentration of low values. Do not interpret Gi* as a Local Moran quadrant classification.

---

## 4. Handling weights and problematic observations

### Islands and disconnected components

An **island** has no neighbors. Islands can occur with contiguity weights when polygons are separated, invalid, or genuinely isolated. Disconnected components can also occur without individual islands.

Before analysis:

1. Inspect the affected features on a map.
2. Check for geometry or topology problems.
3. Decide whether the chosen neighborhood definition is substantively appropriate.
4. If needed, compare with a justified alternative, such as KNN or a distance band.
5. Document any retained, excluded, or reassigned observations.

Do not silently add arbitrary links merely to eliminate islands. Row-standardization does not give an island a meaningful neighborhood average. Some statistics or software versions may warn about islands, handle them specially, or produce different behavior.

### Distance and KNN weights

For distance-based weights:

- Reproject to a suitable projected CRS before measuring distances.
- Check the units and choose a threshold with substantive justification.
- Inspect degree distributions and islands.
- Test nearby plausible thresholds.

For KNN weights:

- Check whether nearest-neighbor distances are reasonable.
- Assess whether links cross physical, political, or network barriers.
- Note that KNN weights are often asymmetric. If symmetry is required by the analysis, symmetrize deliberately and report the choice.

### Weight transformations

Weights may be binary, row-standardized, or transformed in other ways. The transformation affects the spatial lag and can affect statistics and inference. Use the same intended weights and transformation consistently across compared analyses, and record both. PySAL weights objects are mutable; setting `w.transform` changes the object’s active transformation.

---

## 5. Inference and interpretation

### Null hypothesis

A typical global test asks whether the observed spatial arrangement is more autocorrelated than expected under a specified randomization or permutation null, given the chosen weights. A significant result does not establish why the pattern exists.

For permutation inference:

- Use enough permutations for the precision required. A few hundred can be exploratory; thousands or more may be appropriate for final reporting, especially for small p-values or many local tests.
- Record the random seed, permutation count, package versions, and any parallelization settings.
- Report the package’s p-value convention and the tail being tested. Do not assume every reported permutation p-value is two-sided.
- A permutation p-value cannot resolve all modeling or sampling assumptions; it is conditional on the observed values and chosen weights.

Global analytical approximations and permutation results can differ, especially for small samples, unusual distributions, or nonstandard weights. Explain which inference method supports the conclusion.

### Local inference and multiple testing

Local statistics test many locations at once. Unadjusted local p-values can yield false positives across a map. Decide in advance whether to:

- Present unadjusted results as exploratory and label them accordingly.
- Apply a multiple-testing procedure such as Benjamini–Hochberg false-discovery-rate control.
- Use a more conservative family-wise error procedure when the use case warrants it.

Report the number of tests, the adjustment method, the significance threshold, and whether mapped patterns use adjusted or unadjusted p-values. Local significance does not imply a large or practically important effect; show the statistic and relevant values alongside p-values.

### Interpretation boundaries

- Positive global Moran’s I indicates greater similarity among linked observations than expected under the stated null; negative values indicate greater dissimilarity. The value is not a percentage of variance explained.
- A high–high Local Moran pattern means a high observation is surrounded, under the chosen weights, by high values. Low–low is analogous. High–low and low–high identify potential spatial outliers.
- Results are conditional on the spatial scale, boundaries, variable, and weights. Changing these can change results (the modifiable areal unit problem).
- Spatial autocorrelation alone does not establish causal influence, spillovers, or a mechanism.
- When analyzing model residuals, significant residual autocorrelation indicates remaining spatial structure; it does not uniquely identify the required model.

---

## 6. Common errors to prevent

1. **Misaligned data and weights:** the most dangerous silent error. Always align observations to `w.id_order`.
2. **Duplicate or null identifiers:** can corrupt indexing or weight construction. Validate IDs first.
3. **Building weights before handling missing observations:** may leave the weights and values out of sync. Decide on the analysis sample first.
4. **Using longitude/latitude for planar distance calculations:** reproject or use an appropriate geodesic method.
5. **Ignoring islands or disconnected components:** inspect and document them rather than silently accepting defaults.
6. **Choosing a weight definition only because it gives significance:** define plausible weights before inspecting results and report sensitivity analyses.
7. **Interpreting a p-value as effect size:** report the statistic, direction, uncertainty or inference method, and practical context.
8. **Calling a quadrant a significant cluster without checking local inference:** quadrant labels and significance are separate.
9. **Ignoring multiple local tests:** disclose the testing strategy and adjust or qualify conclusions.
10. **Interpreting autocorrelation as causation:** describe association, not mechanism, unless a separate causal design supports it.
11. **Using raw counts when exposure varies:** consider rates, denominators, or model-based analysis.
12. **Using invalid or unsuitable geometries:** check geometry validity, boundary topology, CRS, and spatial scale.
13. **Changing weights or transforms without recording them:** preserve the exact specification used for each result.
14. **Treating a non-significant global result as proof of no local pattern:** inspect local results only with appropriate inference and multiplicity controls.

---

## 7. Verification checklist

Before trusting or publishing results, verify the following.

### Data and alignment

- [ ] Each analysis row represents one intended spatial unit.
- [ ] IDs are unique and non-null.
- [ ] The analysis sample and weights contain the same units.
- [ ] Values are finite and in the intended order.
- [ ] Geometry validity, CRS, and spatial scale have been checked.
- [ ] Missing-value handling is documented.

### Weights

- [ ] The neighbor definition is substantively justified.
- [ ] CRS and units are appropriate for distance calculations.
- [ ] `w.n` matches the analysis sample size.
- [ ] `w.id_order` matches the IDs used to align the data.
- [ ] Islands, components, and neighbor counts have been inspected.
- [ ] Weight symmetry and transformation are known and documented.

### Results and inference

- [ ] Statistic, expectation or reference value, inference method, p-value convention, and number of permutations are recorded.
- [ ] Local quadrants are interpreted using the installed package’s convention.
- [ ] Local maps distinguish direction from significance.
- [ ] Multiple testing is addressed or results are explicitly exploratory.
- [ ] Conclusions are conditional on the stated weights and spatial scale.
- [ ] No causal claim is inferred from autocorrelation alone.

### Reproducibility and reasonableness checks

- [ ] Save package versions, seed, analysis code, input identifiers, and weight specification.
- [ ] Repeat permutations with a different seed as a stability check where practical; small numerical changes are expected.
- [ ] Run plausible alternative weights and compare substantive conclusions.
- [ ] Map the variable, weights, and results to catch obvious spatial or alignment errors.
- [ ] Where possible, test the workflow on synthetic data with known structure: an intentionally clustered pattern should generally show positive association; a checkerboard-like pattern should tend toward negative association.
- [ ] Independently recompute or compare a result with another trusted implementation when the analysis is high stakes.

---

## 8. Expected deliverables

A complete analysis should produce:

1. A concise methods description specifying the variable, spatial units, sample, weights, transformation, and inference procedure.
2. A global results table containing the statistic, reference expectation where available, permutation count, p-value convention, and conclusion.
3. A local results layer containing the statistic, p-value, direction or quadrant, and significance decision.
4. A map showing the variable and the statistically supported patterns, with an explicit legend and significance note.
5. A limitations statement covering weights, scale, islands or disconnected components, multiple testing, and non-causal interpretation.
6. Reproducibility information: code, software versions, seed, and the exact inputs or stable identifiers.

A defensible conclusion should state what was found **under the specified weights and null model**, how uncertain or exploratory the result is, and what alternative specifications were checked.