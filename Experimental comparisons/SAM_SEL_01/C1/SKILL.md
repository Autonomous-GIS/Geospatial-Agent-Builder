# Spatial Autocorrelation Analysis in Python GIS

## Purpose

Use this skill to plan, implement, interpret, and verify spatial autocorrelation analyses on geographic data in Python. It covers global and local statistics, spatial-weights construction, inference, common GIS pitfalls, and reproducible reporting.

Spatial autocorrelation measures whether nearby observations tend to have similar or dissimilar values under a specified definition of “nearby.” Results depend on the data, spatial scale, weights matrix, and statistical assumptions. They do not establish causation.

## When to Use This Skill

Apply this skill when asked to:

- Test whether a variable is spatially clustered or dispersed.
- Identify local clusters, spatial outliers, or hot and cold spots.
- Compare alternative definitions of spatial neighborhoods.
- Diagnose spatial dependence before or after modeling.
- Build a reproducible Python workflow for spatial autocorrelation.

First clarify the analysis unit, target variable, geographic extent, intended spatial scale, and whether the goal is global inference, local detection, or both.

## Core Concepts

### Spatial weights

A spatial-weights matrix \(W\) encodes which observations are neighbors and how strongly they interact. It is a modeling choice, not a neutral property of the data.

Common definitions:

- **Contiguity:** neighbors share a boundary or vertex. Common for polygons.
  - **Queen:** share an edge or vertex.
  - **Rook:** share an edge.
- **Distance band:** observations within a chosen distance are neighbors.
- **K-nearest neighbors (KNN):** each observation is connected to its \(k\) nearest observations. Useful when distance bands would leave many units isolated.
- **Distance decay:** all or selected neighbors contribute with weights that decline with distance.
- **Network weights:** neighbors are connected on a transport, utility, or other network rather than through Euclidean proximity.

The same dataset can produce different results under different weights. Choose a method that reflects the substantive process, and test whether important conclusions are robust to plausible alternatives.

### Global versus local analysis

- **Global statistics** summarize overall spatial structure across the study area.
- **Local statistics** identify locations whose values and neighborhoods contribute to local clusters or outliers. They involve many simultaneous tests and require careful interpretation.

A significant global result does not imply that every area is clustered. A nonsignificant global result does not rule out localized clusters.

## Method Selection

| Question | Recommended method | Notes |
|---|---|---|
| Are similar numerical values near one another overall? | Global Moran’s \(I\) | Common general-purpose global test. |
| Are neighboring values more dissimilar than expected? | Geary’s \(C\) | More sensitive to local differences; interpretation is inverse to Moran’s \(I\). |
| Where are high- or low-value clusters and spatial outliers? | Local Moran’s \(I\) (LISA) | Classifies high-high, low-low, high-low, and low-high relationships. |
| Where are statistically notable high or low concentrations? | Getis–Ord \(G_i^*\) | A local hot-spot statistic; specify whether the focal observation is included. |
| Is a binary or categorical attribute clustered? | Join-count statistics | Use weights and tests appropriate to categorical data. |
| Does a variable associate with a neighboring variable? | Bivariate Moran’s \(I\) or a suitable spatial regression | State the direction and definition of the spatial lag explicitly. |

Do not select a statistic solely because it is available in a library. Match the statistic to the question, variable type, spatial scale, and inferential goal.

## Statistical Interpretation

### Global Moran’s \(I\)

A common form is:

\[
I = \frac{n}{S_0}
\frac{\sum_i\sum_j w_{ij}(x_i-\bar{x})(x_j-\bar{x})}
{\sum_i(x_i-\bar{x})^2},
\qquad
S_0 = \sum_i\sum_j w_{ij}.
\]

Under a typical randomization null, positive values indicate that similar values tend to be near each other; negative values indicate that dissimilar values tend to be near each other. Values near the null expectation indicate little evidence of global autocorrelation under the specified weights and null model. The exact expectation and inference depend on the test implementation and assumptions.

A positive statistic is not automatically significant. Report the statistic and an inferential result, such as a permutation-based pseudo-p-value.

### Geary’s \(C\)

Geary’s \(C\) is based on squared differences between neighboring observations. Under the usual interpretation:

- \(C < 1\): positive spatial autocorrelation.
- \(C \approx 1\): little evidence of spatial autocorrelation.
- \(C > 1\): negative spatial autocorrelation.

Use the package’s inferential output and document the weights and test method.

### Local Moran’s \(I\)

Local Moran’s \(I\) assesses the relationship between an observation and its spatial lag. Common map classes are:

- **High-high (HH):** high value surrounded by high values.
- **Low-low (LL):** low value surrounded by low values.
- **High-low (HL):** high value surrounded by low values; a spatial outlier pattern.
- **Low-high (LH):** low value surrounded by high values; a spatial outlier pattern.

The sign, quadrant, and significance of a local statistic are distinct pieces of information. A quadrant label alone does not establish statistical significance.

### Getis–Ord \(G_i^*\)

\(G_i^*\) identifies locations with unusually high or low concentrations of values relative to the defined neighborhood. Positive significant scores are commonly interpreted as hot spots and negative significant scores as cold spots. Confirm whether the statistic includes the focal observation; in PySAL this is commonly controlled by the `star` option.

### Permutation inference

Permutation tests compare observed statistics with statistics computed under a specified randomization scheme. They are commonly used in spatial autocorrelation because analytical assumptions may not fit the data.

- Set and report a random seed for reproducibility.
- Use enough permutations for the desired precision; 999 is a common starting point, not a universal requirement.
- A small number of permutations produces coarse p-values.
- A permutation pseudo-p-value is not necessarily the same as a parametric p-value.
- Report the null or permutation method when the library exposes it.

## Recommended Workflow

1. **Define the question.** State whether the goal is global testing, local detection, hot-spot analysis, categorical clustering, or model diagnosis.
2. **Validate the data.** Confirm the target variable, analysis units, missing values, geometry validity, feature IDs, and study-area boundaries.
3. **Choose a meaningful spatial scale.** Select weights that correspond to the process or geographic question. Justify the choice.
4. **Construct and inspect weights.** Check neighbor counts, islands, connected components, and distance or contiguity assumptions.
5. **Align data and weights.** Ensure that every value is attached to the correct weight-matrix observation.
6. **Run the appropriate statistic.** Record the statistic, weights settings, transformation, permutations, and random seed.
7. **Interpret in context.** Distinguish magnitude, statistical evidence, and spatial pattern. Avoid causal claims.
8. **Address multiple testing for local analyses.** Report the method used and how it affects interpretation.
9. **Check robustness.** Compare reasonable alternative weights, scales, or treatments of extreme values where relevant.
10. **Verify and document.** Validate alignment, calculations, outputs, and mapping classifications before reporting.

## Python Implementation Guidance

Typical packages:

- `geopandas` for vector data and coordinate reference systems.
- `libpysal` for spatial weights.
- `esda` for exploratory spatial data analysis statistics.
- `splot` for optional diagnostic and visualization helpers.
- `matplotlib` for maps and plots.

Install packages in a managed environment and record versions. PySAL APIs can vary across versions; check the installed package documentation if an argument or output attribute differs.

### Example: global and local Moran’s \(I\)

```python
import numpy as np
import geopandas as gpd
import libpysal
from esda import Moran, Moran_Local

# Load polygon data. The example assumes one row per analysis unit.
gdf = gpd.read_file("areas.gpkg")

value_col = "value"
if value_col not in gdf.columns:
    raise KeyError(f"Missing target column: {value_col}")

# Decide deliberately how missing values should be handled.
# This example excludes them and retains only valid geometries.
analysis = gdf.loc[
    gdf[value_col].notna() & gdf.geometry.notna()
].copy()
analysis = analysis.loc[~analysis.geometry.is_empty].copy()

if not analysis.geometry.is_valid.all():
    # Repair only if this is appropriate for the dataset and analysis.
    analysis["geometry"] = analysis.geometry.make_valid()

y = analysis[value_col].to_numpy(dtype=float)
if not np.isfinite(y).all():
    raise ValueError("Target values must be finite.")

# Queen contiguity is an example, not a default recommendation.
# Keep the row order of `analysis` fixed after creating the weights.
w = libpysal.weights.Queen.from_dataframe(analysis)

# Inspect coverage before proceeding.
print("Observations:", len(analysis))
print("Weights observations:", w.n)
print("Islands:", w.islands)
print("Components:", w.n_components)

# Set row-standardization explicitly for reproducibility.
w.transform = "R"

# Global Moran's I with a reproducible permutation seed.
global_moran = Moran(y, w, permutations=999, seed=12345)
print("Moran's I:", global_moran.I)
print("Expected I:", global_moran.EI)
print("Permutation pseudo-p:", global_moran.p_sim)

# Local Moran's I.
local_moran = Moran_Local(y, w, permutations=999, seed=12345)

analysis["local_I"] = local_moran.Is
analysis["local_p_sim"] = local_moran.p_sim
analysis["local_quadrant"] = local_moran.q
```

Important implementation notes:

- Keep the geometry rows in exactly the same order used to create the weights. Do not sort, filter, or reset the analysis data after weights creation unless the weights are rebuilt or carefully realigned.
- Confirm that `w.n == len(analysis)`. A matching row count is necessary but does not prove correct alignment.
- The example uses Queen contiguity and row-standardized weights. These settings must be chosen for the question, not copied automatically.
- Local quadrant codes and defaults can vary by library version or configuration. Confirm the installed PySAL documentation before assigning labels.
- Islands, disconnected components, or observations with no neighbors may affect statistics and interpretation. Do not silently discard them.

### Example: KNN weights

KNN is often useful when contiguity leaves isolated units or when the analysis requires each observation to have neighbors. It can create asymmetric neighbor relations, depending on the implementation and symmetrization choice.

```python
# Project to a suitable local projected CRS before using planar distances.
# Do not calculate Euclidean distances in longitude/latitude coordinates.
projected = analysis.to_crs("EPSG:YOUR_LOCAL_PROJECTED_CRS")

w_knn = libpysal.weights.KNN.from_dataframe(projected, k=8)
w_knn.transform = "R"

print("Islands:", w_knn.islands)
print("Components:", w_knn.n_components)
```

Choose \(k\) based on the study design and scale. Do not assume that a conventional value such as 8 is appropriate for every dataset.

### Example: local hot spots

```python
from esda import G_Local

# Use a clearly documented weights matrix.
# star=True includes the focal observation in the local statistic.
gi_star = G_Local(y, w, star=True, permutations=999, seed=12345)

analysis["gi_star"] = gi_star.Gs
analysis["gi_star_p_sim"] = gi_star.p_sim
```

Check the `esda` documentation for the installed version to confirm available output fields, inference options, and the interpretation of the returned statistic.

## Weights Construction and GIS Considerations

### Coordinate reference systems

- Contiguity weights for valid polygon boundaries do not require distance calculations, but geometry quality and topology still matter.
- Distance-based weights require an appropriate projected CRS with suitable units and distortion for the study region.
- Do not use raw longitude and latitude values as planar distances.
- For very large or global study areas, consider geodesic distance methods or an analysis design appropriate to the Earth’s curvature.

### Geometry and topology

- Validate geometry before building contiguity weights.
- Investigate invalid polygons, overlaps, gaps, multipart features, slivers, and duplicated features.
- Repair operations can change boundaries and neighborhood relationships. Record and verify any repair.
- If polygons share only a vertex, Queen and Rook contiguity can produce different neighbor structures.

### Islands and disconnected areas

Islands can result from real geography, gaps in coverage, invalid geometry, or the chosen weights rule. Inspect them on a map and in the data. Possible responses include using a justified distance rule, connecting islands by an explicit rule, analyzing components separately, or retaining islands and documenting their treatment. Do not add arbitrary links just to eliminate warnings.

### Weight transformations

Binary, row-standardized, variance-stabilizing, and other transformations can yield different results. Row standardization gives each observation’s neighbors weights summing to one, changing the interpretation of spatial lags and statistics. Record the transformation and use the same weights configuration consistently when comparing results.

## Assumptions and Limitations

- The chosen weights reasonably represent the relevant notion of spatial interaction.
- Observations and geometries represent the intended analytical units.
- The target values are measured consistently and are appropriately handled as numeric or categorical data.
- The chosen null model and inference procedure are suitable for the question.
- The analysis recognizes that results can be sensitive to scale, boundaries, weights, data transformation, outliers, and the definition of analysis units.
- Conventional local tests do not automatically account for multiple comparisons.
- Spatial autocorrelation describes spatial association, not a causal mechanism.
- Spatial dependence may arise from omitted variables, broad trends, shared context, measurement processes, or genuine interaction. A statistic alone cannot distinguish these explanations.

### Important data issues

- **Skewness and extreme values:** Can dominate statistics or local classifications. Consider justified transformations or robust analyses, and report them.
- **Rates and proportions:** Small denominators can produce unstable rates. Consider appropriate standardization, smoothing, or count models before testing.
- **Spatial trend:** A broad gradient may appear as positive autocorrelation. If the goal is residual dependence, model or account for the trend and analyze residuals appropriately.
- **Missing data:** Dropping units changes the graph and may create new islands. Document the rule and rebuild weights after filtering.
- **MAUP and boundary effects:** Results may change with different spatial units or study boundaries. Do not imply that patterns are invariant to aggregation.
- **Nonstationarity:** A global statistic can conceal local variation in relationships or variance.

## Multiple Testing and Local Inference

Local statistics test many locations simultaneously. A map of unadjusted local p-values can produce false positives.

- Report whether results use unadjusted p-values, a false-discovery-rate procedure, or a family-wise error correction.
- Choose the correction based on the inferential purpose and dependence structure; spatial tests are not necessarily independent.
- Distinguish exploratory cluster mapping from confirmatory inference.
- Avoid treating a conventional threshold as proof that a location is a “real” hot spot.
- If a significance mask is used in a map, state the threshold and correction method in the legend or caption.

## Common Errors and How to Prevent Them

1. **Misaligned weights and values.**  
   Filtering or sorting the GeoDataFrame after building weights can attach values to the wrong units. Build weights after the final filtering and preserve row order, or rebuild them whenever data rows change.

2. **Using an unsuitable CRS for distances.**  
   Distance thresholds in degrees are not consistent ground distances. Reproject to a suitable CRS or use a geodesic method.

3. **Ignoring islands and disconnected components.**  
   Inspect neighbor structure and determine why units are disconnected before interpreting results.

4. **Using an arbitrary neighborhood rule.**  
   A convenient weights setting can create misleading patterns. Justify the spatial scale and compare plausible alternatives.

5. **Treating significance as effect size.**  
   A small p-value does not indicate a large or practically important effect. Report the statistic and its context.

6. **Interpreting local clusters without a significance test.**  
   Quadrants describe signs and relative values; they do not establish significance.

7. **Ignoring multiple comparisons.**  
   Local maps can overstate evidence if all local p-values are treated as independent unadjusted tests.

8. **Confusing Moran’s \(I\) with hot-spot statistics.**  
   Moran’s \(I\) measures similarity of values among neighbors. \(G_i^*\) targets local concentrations of high or low values. They answer different questions.

9. **Using numeric methods for categorical data without justification.**  
   For binary or categorical outcomes, select an appropriate method such as join-count analysis or a suitable model.

10. **Assuming spatial autocorrelation implies causation.**  
    Describe association and plausible mechanisms separately; use an appropriate design or model for causal claims.

11. **Ignoring version-dependent APIs or defaults.**  
    Check package versions and documentation, especially for local quadrant coding, permutation outputs, and multiple-testing options.

12. **Mapping raw local statistics as if they were significant clusters.**  
    Map statistic, class, and significance distinctly. Clearly label any significance mask.

## Expected Outputs

A well-documented analysis should provide:

- Number of included observations and missing-data treatment.
- Target variable definition and any transformation.
- CRS and relevant geometry processing.
- Spatial-weights method, parameters, transformation, islands, and component information.
- Global statistic, null expectation where available, inference method, permutation count, seed, and p-value.
- For local methods, statistic, classification logic, p-values, and multiple-testing treatment.
- Maps that distinguish values, local classes, and significance.
- Sensitivity results for plausible alternative weights or scales, when appropriate.
- Limitations and a clear statement that findings are conditional on the chosen units and weights.

## Verification Checklist

Before reporting results, verify the following:

### Data and alignment
- [ ] Each row represents one intended analysis unit.
- [ ] The target variable is numeric and finite for the selected method.
- [ ] Missing values and invalid or empty geometries were handled deliberately.
- [ ] `w.n` equals the number of observations used in the statistic.
- [ ] The data order has not changed since weights were built.
- [ ] Feature IDs can be traced from outputs back to source features.

### Weights
- [ ] The weights rule matches the question and geographic scale.
- [ ] Distance calculations use an appropriate CRS or geodesic method.
- [ ] Neighbor counts, islands, and connected components were inspected.
- [ ] Weight transformation and any asymmetry or symmetrization were documented.
- [ ] Neighbor structure was visualized or spot-checked for a sample of features.

### Statistics and inference
- [ ] The method matches the variable type and research question.
- [ ] Permutations, seed, null procedure, and p-value type are recorded.
- [ ] Local results account for or explicitly discuss multiple testing.
- [ ] Local quadrant labels were verified against the installed library’s documentation.
- [ ] Interpretation distinguishes effect, significance, and spatial class.

### Robustness and presentation
- [ ] Results were checked under plausible alternative weights or scales where relevant.
- [ ] Extreme values and broad spatial trends were considered.
- [ ] Maps use the correct feature IDs and are not misaligned with statistic arrays.
- [ ] Map legends explain classes, significance thresholds, and any corrections.
- [ ] Conclusions avoid causal claims unsupported by the analysis.

## Reporting Template

> We tested spatial autocorrelation in **[variable]** for **[number]** **[analysis units]** using **[statistic]** and **[weights definition and parameters]**, with **[weight transformation]**. The weights contained **[number]** islands and **[number]** connected components. Inference used **[test or permutation scheme]** with **[number]** permutations and seed **[seed]**. The global result was **[statistic]**, with **[expected value, if available]** and **[p-value type and value]**. Local results were interpreted as **[classes or hot/cold spots]**, with **[multiple-testing method or no adjustment]**. Findings are conditional on the chosen spatial units, study extent, and weights definition and should not be interpreted as evidence of causation.

## Agent Operating Rules

When performing or advising on spatial autocorrelation analysis:

1. Ask for or infer the analysis unit, target variable, geographic scale, and intended question.
2. State the weights definition and justify it; do not silently apply a default.
3. Inspect and report alignment, CRS, islands, and disconnected components.
4. Use a method appropriate to numeric, categorical, or count data.
5. Make stochastic inference reproducible with explicit permutation settings and a seed.
6. Separate global evidence from local classifications and address multiple testing.
7. Consider robustness to plausible weights and scale choices.
8. Explain limitations, avoid causal claims, and provide enough metadata for another analyst to reproduce the result.