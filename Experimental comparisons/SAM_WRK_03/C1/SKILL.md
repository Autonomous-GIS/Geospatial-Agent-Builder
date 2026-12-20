# Python GIS Skill: Spatial Cluster Analysis

## Purpose

Use this skill to design, implement, interpret, and validate spatial cluster analyses in Python. It covers clustering of:

- **Attribute values on polygons or other areal units**: spatial autocorrelation and local hot/cold spots.
- **Point locations**: point concentration, density surfaces, and point-clustering algorithms.
- **Counts, rates, and risks**: cluster detection while accounting for exposure, population, and uncertainty.

The central task is to identify what “cluster” means for the data and question. A map that looks clustered is not, by itself, evidence of statistically significant spatial clustering.

---

## 1. Start by defining the analysis

Before choosing a method, establish:

1. **What are the spatial observations?**
   - Polygon attributes, such as rates or index values
   - Point events, such as incidents or facilities
   - Raster cells or gridded measurements

2. **What kind of clustering is of interest?**
   - Similar values near one another: **spatial autocorrelation**
   - Unusually high or low local values: **hot/cold spots**
   - Concentrations of point events: **point-pattern intensity**
   - Groups formed by a distance rule: **density-based clustering**
   - Elevated event risk relative to a population at risk: **risk or scan analysis**

3. **What is the unit of analysis and the relevant scale?**
   - Administrative areas, cells, neighborhoods, or event locations can produce different results.
   - The chosen spatial scale and boundary system can materially affect findings. This is related to the **modifiable areal unit problem (MAUP)**.

4. **Is the goal descriptive, inferential, or predictive?**
   - Density maps and DBSCAN clusters are often descriptive.
   - Moran’s I and Getis–Ord statistics provide statistical tests under specified null models.
   - A significant spatial association does not establish causation.

Record the study area, time period, variable definitions, spatial scale, coordinate reference system, methods, parameters, and random seed.

---

## 2. Data preparation and spatial checks

### Geometry and alignment

- Confirm geometries are valid, non-empty, and in the intended study area.
- Check for duplicate features, duplicate event records, and accidental duplicate polygons.
- Ensure the geometry and attribute rows remain aligned after sorting, filtering, joining, or resetting indexes.
- Define how points on polygon boundaries are assigned. A spatial join can assign a point to more than one polygon if the predicate or boundary handling is not chosen carefully.
- For temporal data, check that all observations represent compatible time periods.

### Coordinate reference systems

- Longitude and latitude are angular coordinates. Do **not** use them as though they were planar distances in DBSCAN, distance-band weights, or planar KDE.
- Reproject to an appropriate projected CRS before distance-based analysis.
- For local studies, `GeoDataFrame.estimate_utm_crs()` can suggest a suitable projected CRS, but inspect the result and confirm it is appropriate for the study area.
- For large or multi-zone regions, consider geodesic methods, a suitable regional projection, or a projection strategy designed for the study extent.

### Missing and non-finite values

Check for `NaN`, infinite values, invalid rates, and impossible counts. Decide whether to exclude, impute, or model missing observations; document the choice. Do not silently treat missing values as zero.

### Counts, rates, and exposure

Counts and rates are not interchangeable.

- Raw counts tend to be higher in places with more people, time at risk, or opportunities for events.
- Rates such as events per capita can be unstable when denominators are small.
- If the question concerns risk, prefer an appropriate statistical model with an exposure offset or a designed risk/scan method over an unqualified analysis of raw counts or raw rates.
- Consider empirical Bayes or model-based smoothing for unstable rates, while making clear that smoothed values are estimates rather than observations.
- Investigate zero inflation, overdispersion, denominator quality, and changes in population at risk.

---

## 3. Choose a method that matches the question

| Question | Useful methods | Typical output |
|---|---|---|
| Do similar polygon values occur near one another overall? | Global Moran’s I | Overall spatial autocorrelation statistic and significance |
| Which areas are surrounded by similar or dissimilar values? | Local Moran’s I (LISA) | High–high, low–low, high–low, and low–high areas |
| Where are unusually high or low values concentrated? | Getis–Ord Gi* or local Gi | Hot spots and cold spots |
| Where are point events spatially concentrated? | KDE, quadrat analysis, Ripley’s K/L, spatial scan statistics | Density surface or evidence of point-pattern structure |
| Which points form dense groups under a distance rule? | DBSCAN or HDBSCAN | Cluster labels and noise points |
| Is event risk elevated relative to an at-risk population? | Spatial scan statistics or appropriate spatial count/risk models | Candidate high-risk areas or clusters |

These methods answer different questions. For example, DBSCAN groups nearby points; it does not test whether the observed point pattern is more clustered than an appropriate null model.

---

## 4. Spatial weights for areal analysis

Spatial weights encode which observations are considered neighbors and how much influence those neighbors have. The choice of weights is a substantive modeling decision.

### Common choices

- **Queen contiguity**: polygons are neighbors if they share an edge or a vertex.
- **Rook contiguity**: polygons are neighbors if they share an edge.
- **K-nearest neighbors (KNN)**: each area is linked to its `k` nearest areas. Useful when contiguity produces isolated units, but `k` sets a neighborhood scale and the resulting graph may be asymmetric unless symmetrized.
- **Distance band**: areas within a specified distance are connected. The threshold should reflect the study context and be in the CRS’s linear units.
- **Other weights**: network, travel-time, flow, or kernel weights may better represent interaction than geometric proximity.

### Weight checks

Before computing statistics:

- Confirm the weights use the same observation order as the data vector.
- Inspect the number of neighbors and the presence of **islands** (areas with no neighbors).
- Check graph connectivity and whether the chosen rule creates implausible links.
- Decide whether to row-standardize weights. Row standardization is common, but changes the interpretation and can affect results.
- Test whether conclusions are sensitive to plausible alternative weights.

Do not choose a neighbor definition solely because it produces a desired result.

---

## 5. Global spatial autocorrelation: Moran’s I

Global Moran’s I measures whether nearby observations tend to have similar values overall.

- Positive values generally indicate spatial association of similar values.
- Negative values generally indicate neighboring dissimilar values.
- Values near the expectation under the chosen null model indicate little evidence of global spatial autocorrelation.

Interpret the statistic together with its reference distribution, weights, variable, and null hypothesis. A statistically significant result does not identify where clustering occurs and does not imply every part of the study area is clustered.

### Example: polygon data with PySAL

```python
import numpy as np
from libpysal.weights import Queen
from esda.moran import Moran

# Keep observations in a stable, explicit order.
gdf = gdf.reset_index(drop=True)

# Build contiguity weights using the same feature order.
w = Queen.from_dataframe(gdf)
w.transform = "r"

y = gdf["value"].to_numpy(dtype=float)

if not np.isfinite(y).all():
    raise ValueError("The analysis variable contains missing or non-finite values.")

mi = Moran(y, w, permutations=999, seed=42)

print("Moran's I:", mi.I)
print("Expected I:", mi.EI)
print("Permutation-based p-value:", mi.p_sim)
```

PySAL APIs can vary by version. Confirm the installed version and inspect the relevant function documentation if an argument is unavailable. Treat permutation p-values as conditional on the selected weights, observations, and permutation scheme.

---

## 6. Local clusters and local spatial association

### Local Moran’s I (LISA)

Local Moran’s I identifies local spatial association and spatial outliers. Common classifications are:

- **High–high (HH)**: a high value surrounded by high values
- **Low–low (LL)**: a low value surrounded by low values
- **High–low (HL)**: a high value surrounded by low values
- **Low–high (LH)**: a low value surrounded by high values

The quadrant indicates the association pattern; it is not a significance test. Report a cluster label only when the corresponding local test passes the selected significance criterion.

### Example

```python
from esda.moran import Moran_Local

local = Moran_Local(y, w, permutations=999, seed=42)

gdf["local_moran"] = local.Is
gdf["local_quadrant"] = local.q
gdf["local_p"] = local.p_sim
```

The usual `local.q` coding in PySAL is 1 = HH, 2 = LH, 3 = LL, and 4 = HL. Verify the coding against the installed library version before assigning labels.

### Multiple testing

Local tests perform many hypothesis tests, often one per area. Unadjusted p-values can create many false positives. Consider a correction such as:

- **Benjamini–Hochberg false discovery rate (FDR)** when controlling the expected proportion of false discoveries is appropriate.
- A more conservative family-wise error correction when the consequences of false positives warrant it.

Report whether results use raw or adjusted p-values and which adjustment was applied. Correction does not remove dependence among local tests; interpret local results in the context of the overall analysis.

---

## 7. Hot-spot analysis: Getis–Ord statistics

Getis–Ord statistics identify local concentrations of high or low values relative to a defined neighborhood.

- **Gi*** includes the focal observation in its local neighborhood and is commonly used for hot-spot mapping.
- Positive standardized scores indicate local concentrations of high values; negative scores indicate local concentrations of low values.
- The statistical interpretation depends on the weights, variable, distribution, and null model.

### Example

```python
from esda.getisord import G_Local

gi = G_Local(
    y,
    w,
    star=True,
    transform="R",
    permutations=999,
    seed=42,
)

gdf["gi_z"] = gi.Zs
gdf["gi_p"] = gi.p_sim
```

Use significance criteria and multiple-testing procedures appropriate to the number of local tests. A hot spot is a statistically identified local pattern, not automatically a causal source or policy-priority area.

---

## 8. Point-event clustering

### DBSCAN

DBSCAN groups points based on a neighborhood radius (`eps`) and a minimum number of points (`min_samples`).

- `eps` is a distance in the coordinate units of the input.
- `min_samples` controls how many nearby points are required for a core point.
- Noise points receive the label `-1`.
- DBSCAN can find clusters of varying shapes, but a single `eps` may not fit regions with strongly varying point density.

DBSCAN is a clustering algorithm, not a hypothesis test. Results depend strongly on parameter choice, coordinate system, observation extent, and duplicate or near-duplicate points.

```python
import numpy as np
from sklearn.cluster import DBSCAN

# Project points to an appropriate CRS before extracting coordinates.
points_projected = points.to_crs("EPSG:32633")  # Example only: select a CRS for the study area.
xy = np.column_stack(
    [points_projected.geometry.x, points_projected.geometry.y]
)

labels = DBSCAN(
    eps=250,          # Example: 250 map units; choose based on the study question.
    min_samples=5,
).fit_predict(xy)

points_projected["cluster"] = labels
```

Use HDBSCAN when density varies substantially and the method is suitable for the problem and available environment. Do not assume algorithmic clusters are statistically significant.

### Kernel density estimation (KDE)

KDE creates a smoothed surface representing point concentration.

- Choose a bandwidth that reflects the relevant spatial scale; it controls the degree of smoothing.
- Account for map units, event weights, study-area boundaries, and edge effects.
- State whether the output is a density per unit area, a relative intensity surface, or another quantity.
- KDE is descriptive unless paired with an appropriate inferential procedure.

A larger bandwidth smooths more and can merge distinct concentrations; a smaller bandwidth produces a more localized but noisier surface. Compare plausible bandwidths rather than presenting a single map as scale-free truth.

### Point-pattern inference

When the question is whether points are clustered beyond a chance pattern, choose a suitable null model, such as complete spatial randomness or an inhomogeneous intensity model. Consider quadrat counts, Ripley’s K/L, pair-correlation functions, or spatial scan statistics, and account for the study boundary and spatially varying background intensity.

---

## 9. Counts, rates, and elevated-risk clusters

For event counts, assess whether the expected number of events differs across areas because of population, time at risk, or other exposure. A high count may simply reflect a large at-risk population.

For rate or risk questions:

- Use a denominator that represents the population genuinely at risk.
- Avoid treating unstable raw rates as precise measurements.
- Consider Poisson or negative-binomial models with an exposure offset, or spatial models with appropriate structure.
- Consider a spatial scan statistic when the goal is to identify areas with elevated event rates under a specified risk model.
- Document how candidate cluster size, scanning window, time period, and multiple testing are handled.

A general model concept is:

\[
\log(E[Y_i]) = \log(E_i) + X_i\beta + \text{spatial effects},
\]

where \(Y_i\) is the event count, \(E_i\) is exposure, and \(\log(E_i)\) is an offset. The exact model should match the data-generating process; do not apply a count model mechanically without checking its assumptions.

---

## 10. Important assumptions and limitations

### Spatial weights and scale

Results are conditional on the selected neighborhood definition and areal units. Contiguity, distance bands, and KNN answer different notions of neighborhood. Repeat analyses with defensible alternatives when findings may depend on that choice.

### Independence and reference distributions

Classical significance calculations rely on assumptions about the data and null model. Permutation tests can provide a useful reference distribution, but permutations still rely on a specified exchangeability scheme and do not automatically address confounding, nonstationarity, measurement error, or multiple testing.

### Spatial nonstationarity

The relationship between variables may change across space. A global statistic can obscure local variation, while local statistics can be noisy and require multiple-testing control.

### Ecological inference

Polygon-level results describe polygon-level patterns. They do not establish individual-level relationships or explain individual behavior.

### Boundary and edge effects

Neighbors or points outside the study area may affect local results. Clipping data to an administrative boundary can create artificial edges and missed context.

### Temporal dependence

If events span time, pooling them can hide changing clusters. Check temporal coverage and consider space-time methods when relevant.

### Causality

Spatial clustering is evidence of a spatial pattern under a chosen method, not evidence of its cause. Investigate confounding, exposure, data collection, and plausible mechanisms separately.

---

## 11. Common errors and how to prevent them

- **Using longitude/latitude as planar coordinates:** reproject or use a suitable geodesic method.
- **Using the wrong CRS units for `eps` or a distance threshold:** check the projected CRS and document units.
- **Misaligning weights and attribute values:** build weights and arrays from the same ordered rows; avoid joins or sorting between those steps.
- **Ignoring islands or disconnected components:** inspect neighbor counts and choose a defensible strategy for isolated areas.
- **Using arbitrary weights or DBSCAN parameters:** justify them substantively and assess sensitivity.
- **Treating zero as missing, or missing as zero:** distinguish the two explicitly.
- **Clustering raw counts when the question is about risk:** account for exposure or use an appropriate risk model.
- **Overinterpreting raw rates with small denominators:** assess rate reliability and consider smoothing or count models.
- **Calling any visually dense region a statistically significant hot spot:** distinguish visualization from inference.
- **Interpreting a local quadrant as significant by itself:** combine the pattern label with a valid local p-value and multiple-testing decision.
- **Ignoring multiple comparisons in local analysis:** report and, where appropriate, adjust local p-values.
- **Assuming algorithmic clusters imply statistical significance:** use a suitable null model for inferential claims.
- **Changing the study boundary without considering edge effects:** inspect the extent and include context where possible.
- **Reporting only a map:** provide methods, parameters, uncertainty, diagnostics, and data definitions alongside maps.

---

## 12. Verification and quality assurance

A reliable analysis should be checked at several levels.

### Data and geometry checks

- Confirm expected feature counts and unique identifiers.
- Confirm the CRS is set correctly and is suitable for the operation.
- Check invalid and empty geometries, missing values, duplicated records, and coordinate ranges.
- Confirm count, rate, and exposure fields are nonnegative and in plausible ranges.

### Weights checks

- Confirm weights match the feature count and observation order.
- Inspect neighbor-count summaries, islands, and graph connectivity.
- Verify that the chosen weights reflect the intended definition of proximity.
- Check that the data vector has no missing or non-finite values.

### Statistical checks

- Report the statistic, null hypothesis, reference method, number of permutations, and p-value.
- Use enough permutations for the precision needed. With a finite permutation count, p-values are discrete and cannot be smaller than the resolution allowed by the implementation.
- Compare conclusions across plausible, defensible weights or scales.
- For local results, check multiple-testing treatment and report the number and locations of significant findings.
- For rate analyses, examine denominator size and sensitivity to low-exposure areas.

### Sanity checks

- Compare results with the raw data and a simple map; unexpected patterns may indicate coding or alignment errors.
- Test the workflow on a small, known configuration or simulated pattern.
- Under permutation or suitable randomized data, verify that the procedure does not systematically return the expected observed pattern as significant.
- Check that changing the random seed does not materially change conclusions when enough permutations are used.
- If results are surprising, inspect individual neighborhoods, values, weights, and local contributions rather than relying only on a choropleth.

### Reproducibility

Record:

- Input data version and filtering decisions
- CRS and any reprojection
- Feature ordering or stable identifiers
- Weights type, parameters, and transformation
- Variable, denominator, and time period
- Method parameters and permutation count
- Random seed and software versions
- Significance threshold and multiple-testing procedure

---

## 13. Reporting results

A concise but complete report should state:

1. The question and the meaning of “cluster” in the analysis.
2. Observation type, geographic unit, time period, and study boundary.
3. Variable definition, treatment of missing values, and any exposure or denominator.
4. CRS and distance units for distance-based methods.
5. Spatial weights or algorithm parameters and why they were chosen.
6. Statistic or algorithm, null model where applicable, permutations, and random seed.
7. Significance threshold and multiple-testing treatment for local tests.
8. Key results, uncertainty, sensitivity checks, and limitations.
9. Whether findings are descriptive, inferential, or predictive.
10. A map whose legend and symbology distinguish non-significant areas from statistically identified clusters.

Do not report a method as confirming a cluster if its assumptions, null model, weights, or spatial scale do not match the research question.

---

## 14. Practical decision sequence

1. **Define the target:** attribute similarity, hot/cold spots, point concentration, algorithmic groups, or elevated risk.
2. **Check the data:** geometry, CRS, time, missingness, duplicates, exposure, and observation scale.
3. **Select a method:** choose one that answers the stated question.
4. **Specify scale:** define weights, distance, bandwidth, or cluster parameters before interpreting results.
5. **Run diagnostics:** check alignment, islands, distributions, and parameter suitability.
6. **Test and adjust:** use an appropriate reference distribution and account for multiple local tests.
7. **Assess sensitivity:** compare plausible spatial scales and modeling choices.
8. **Interpret cautiously:** distinguish statistical evidence from visual patterns and causal explanations.
9. **Document and verify:** preserve parameters, versions, seed, diagnostics, and reproducible outputs.