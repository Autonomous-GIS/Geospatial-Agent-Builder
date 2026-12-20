# Python GIS Spatial Clustering Analysis

## Purpose

Use this skill to select, implement, and validate spatial clustering methods in Python. Choose methods based on the question being asked: finding dense groups of nearby features, grouping observations by attributes, identifying statistically significant hot spots, or partitioning a region into spatially connected areas. These are different analytical tasks and should not be treated as interchangeable.

## Core principles

1. **Define what “cluster” means before choosing an algorithm.** A dense group of nearby points, a group of similar observations, a statistically significant hot spot, and a contiguous region are distinct results.
2. **Treat spatial reference, scale, and neighborhood definitions as analytical choices.** They affect results, not just map appearance.
3. **Do not infer statistical significance from an unsupervised clustering label.** DBSCAN or K-means labels are not significance tests.
4. **Keep observations and spatial weights aligned.** A mismatch in row order can produce plausible-looking but incorrect results.
5. **Test sensitivity to reasonable parameter and modeling choices.** A single map is not sufficient validation.
6. **Document assumptions, settings, exclusions, and software versions.**

---

## 1. Classify the analysis question

| Question | Appropriate methods | Important caveat |
|---|---|---|
| Where are dense groups of point events? | DBSCAN, HDBSCAN | Results depend on distance scale and density settings. |
| Which observations are similar in their attributes? | K-means, hierarchical clustering, Gaussian mixture models | These may group geographically distant observations unless location is explicitly included or spatial constraints are imposed. |
| Where are high or low values spatially concentrated? | Getis–Ord Gi*, local Moran’s I | These are local statistical tests, not ordinary clustering algorithms. Account for multiple testing. |
| Are neighboring values more alike than expected overall? | Global Moran’s I | Diagnoses global spatial autocorrelation; it does not locate specific clusters. |
| How can a region be divided into similar, contiguous areas? | Spatially constrained regionalization, such as SKATER or related methods | Requires a valid spatial adjacency graph and method-specific assumptions. |
| Do similar observations also tend to be near each other? | Spatially constrained clustering or a carefully designed combined feature space | Combining coordinates and attributes changes the meaning of distance and requires explicit scaling and justification. |

Do not use “hot spot,” “cluster,” and “high-value area” as synonyms. State which one the method identifies.

---

## 2. Prepare and inspect the spatial data

### Check the inputs

Before analysis:

- Confirm the file loaded correctly and has a defined CRS.
- Inspect geometry types, empty and invalid geometries, duplicate features, missing values, and the spatial extent.
- Confirm that each row represents the intended unit of analysis.
- Decide how to handle duplicate points, multipart features, boundary features, and uncertain or imprecise locations.
- Check for repeated events, time periods, or populations at risk. Aggregated counts may need an exposure or rate denominator.
- Record exclusions and the number of observations before and after cleaning.

Useful checks:

```python
print(gdf.crs)
print(gdf.geom_type.value_counts(dropna=False))
print(gdf.geometry.isna().sum())
print(gdf.geometry.is_empty.sum())
print(gdf.geometry.is_valid.value_counts(dropna=False))
```

Do not silently drop records with missing values. If the analysis requires complete cases, record which fields caused exclusion and how many observations were removed.

### Choose a suitable CRS

Distance-based analysis requires meaningful distance units.

- For regional analysis, use a suitable projected CRS, commonly one whose units are meters.
- For a local area, `estimate_utm_crs()` may provide a useful starting point. Verify that the resulting zone and distortion are appropriate for the study area.
- Do not calculate Euclidean distances directly from longitude and latitude in degrees.
- For broad or global analyses, consider geodesic distances or a spherical metric such as haversine, and account for the method’s geographic limits.

Example for a regional dataset:

```python
if gdf.crs is None:
    raise ValueError("Define the source CRS before spatial analysis.")

analysis_gdf = gdf.copy()
if analysis_gdf.crs.is_geographic:
    target_crs = analysis_gdf.estimate_utm_crs()
    if target_crs is None:
        raise ValueError("Choose an appropriate projected CRS explicitly.")
    analysis_gdf = analysis_gdf.to_crs(target_crs)
```

Verify the projected CRS units before interpreting a distance parameter such as `eps=500` as 500 meters.

### Choose the spatial representation

- **Points:** Use point locations when these represent the phenomenon of interest. For polygon records, centroid clustering is an approximation; use representative points or another justified representation when appropriate.
- **Polygons:** Choose a neighborhood relationship such as Queen or Rook contiguity, or a distance-based graph. The choice affects the result.
- **Lines:** Decide whether proximity means Euclidean distance, network distance, shared segments, or another relationship.
- **Aggregated areas:** The results depend on the chosen areal units. Consider the modifiable areal unit problem (MAUP): changing zone boundaries can change apparent clusters and autocorrelation.

---

## 3. Select a method and define its assumptions

### A. DBSCAN: density-based point clusters

Use DBSCAN when the goal is to identify dense groups of nearby observations, potentially with irregular shapes, while labeling sparse observations as noise.

- `eps` defines the neighborhood distance.
- `min_samples` defines the density requirement.
- Cluster labels identify algorithmic group membership; label `-1` means noise.
- DBSCAN assumes a meaningful, reasonably consistent density scale. It can struggle when clusters have very different densities.

Use projected coordinates when `eps` is a linear distance:

```python
import numpy as np
from sklearn.cluster import DBSCAN

points = analysis_gdf.loc[
    analysis_gdf.geometry.notna() & ~analysis_gdf.geometry.is_empty
].copy()

if not points.geom_type.eq("Point").all():
    raise ValueError("This example requires point geometries.")

X = np.column_stack([points.geometry.x, points.geometry.y])

model = DBSCAN(
    eps=500,          # Distance in the projected CRS units; choose for the study.
    min_samples=5,   # Choose based on the analytical purpose and sampling process.
    metric="euclidean",
)

points["cluster"] = model.fit_predict(X)
```

Do not copy the example parameter values without justification. Explore plausible `eps` and `min_samples` values using domain knowledge, maps, and diagnostic plots such as k-distance plots.

For haversine distance, provide coordinates in **latitude, longitude order and in radians**. Convert the distance threshold from kilometers to radians using the chosen Earth-radius convention. Do not combine a haversine metric with unconverted degrees or a threshold expressed in meters.

### B. HDBSCAN: clusters with varying density

Use HDBSCAN when density varies across clusters and a hierarchy of density-based solutions is useful. It can identify noise and does not require selecting one global `eps` in the same way as DBSCAN.

- Tune and report `min_cluster_size`, `min_samples`, and other settings relevant to the implementation.
- Results still depend on distance, feature scaling, and the data’s sampling process.
- Check the installed package and version; HDBSCAN is available through the `hdbscan` package and, in some versions, through scikit-learn.

Do not interpret HDBSCAN’s stability measures as proof that a cluster is substantively meaningful.

### C. K-means and other attribute clustering

Use K-means when the goal is to group observations by numeric attributes and clusters are reasonably compact in the chosen feature space.

- K-means does **not** enforce geographic proximity or contiguity.
- Standardize features when their units or scales differ.
- Decide deliberately whether coordinates belong in the feature space. Including them makes geographic proximity part of the clustering distance; it does not automatically create spatially contiguous clusters.
- Choose and justify `k`; compare candidate solutions with multiple diagnostics and domain knowledge.

Silhouette scores measure separation in the selected feature space. They do not establish geographic coherence, statistical significance, or real-world validity.

### D. Spatially constrained regionalization

Use a spatially constrained method when every region must be connected under a specified adjacency graph. Methods such as SKATER and related regionalization algorithms combine attributes with spatial connectivity.

- Build and inspect the adjacency graph first.
- Define how islands, disconnected components, and missing values will be handled.
- Confirm whether the method requires a fixed number of regions, a minimum size, or other constraints.
- Use documentation for the installed `spopt` or other implementation; APIs and supported algorithms can vary by version.

Ordinary K-means or hierarchical clustering does not guarantee contiguous regions, even when the input rows are ordered geographically.

### E. Global Moran’s I: overall spatial autocorrelation

Use global Moran’s I to assess whether values are more spatially similar or dissimilar among neighbors than expected under the test’s null model, given a specified spatial weights matrix.

It answers an overall question. It does not locate clusters or identify individual hot spots.

### F. Local Moran’s I: local clusters and spatial outliers

Use local Moran’s I to identify local patterns, commonly interpreted as high-high and low-low clusters or high-low and low-high spatial outliers, relative to a specified neighborhood and variable.

- A local statistic is not automatically significant.
- Local classifications depend on the variable, weights, transformation, and implementation.
- Many local tests are performed at once; address multiple comparisons.
- Verify the quadrant-code definitions in the installed PySAL/`esda` version before assigning labels.

### G. Getis–Ord Gi*: hot and cold spots

Use Getis–Ord Gi* to test for local concentrations of high or low values under a specified spatial weights definition. A hot-spot label should be based on an inferential result and stated significance threshold—not simply on high raw values.

- Specify whether the statistic includes the focal observation as required for Gi* (`star=True` in common `esda` interfaces).
- State the weights and permutation or reference-distribution approach.
- Address multiple testing and the interpretation of p-values.

---

## 4. Build and inspect spatial weights

A weights matrix defines which observations count as neighbors and, often, how much influence each neighbor has. Common choices include:

- **Queen contiguity:** Polygons are neighbors if they share an edge or vertex.
- **Rook contiguity:** Polygons are neighbors if they share an edge.
- **K-nearest neighbors:** Each observation is connected to its nearest `k` neighbors.
- **Distance band:** Neighbors fall within a specified distance threshold.

Choose weights based on the question, geography, and data support. Report the choice and any standardization, such as row standardization. Row standardization makes each observation’s weights sum to one but can change interpretation, especially where neighbor counts vary.

Before computing statistics:

- Build weights from exactly the records used in the analysis.
- Keep the data order aligned with the weights order.
- Check islands (observations with no neighbors), disconnected components, and neighbor-count distributions.
- Avoid arbitrary handling of islands. Document whether they are excluded, connected under a justified rule, or otherwise handled.
- Use a defensible distance threshold or `k`; do not choose it solely because it produces a desired pattern.

Illustrative PySAL pattern for polygon contiguity; check the installed API and version:

```python
from libpysal.weights import Queen

analysis_gdf = analysis_gdf.reset_index(drop=True)
w = Queen.from_dataframe(analysis_gdf)
w.transform = "r"

print("Observations in weights:", w.n)
print("Islands:", w.islands)
print("Connected components:", w.n_components)
```

If the data are filtered or reordered after weights are built, rebuild the weights or re-align them explicitly. Never assume that matching row counts guarantees matching order.

---

## 5. Example: global and local Moran’s I

This example assumes a polygon GeoDataFrame, a complete numeric field, and Queen contiguity. Handle missing values and islands before running it.

```python
import numpy as np
from libpysal.weights import Queen
from esda import Moran, Moran_Local

field = "value"
data = analysis_gdf.reset_index(drop=True).copy()

if data[field].isna().any():
    raise ValueError("Handle missing values before building weights and testing.")

y = data[field].to_numpy(dtype=float)
if not np.isfinite(y).all():
    raise ValueError("The analysis field must contain finite numeric values.")

w = Queen.from_dataframe(data)
w.transform = "r"

if w.n != len(data):
    raise ValueError("Weights and data have different numbers of observations.")
if w.islands:
    print("Inspect and explicitly handle islands:", w.islands)

global_moran = Moran(y, w, permutations=999)
local_moran = Moran_Local(y, w, permutations=999)

print("Moran's I:", global_moran.I)
print("Permutation p-value:", global_moran.p_sim)
```

The permutation p-value is based on the method’s permutation procedure; it is not a substitute for checking the null model, weights, or assumptions. For local results, inspect the installed implementation’s quadrant coding and pseudo p-value behavior. Correct or otherwise account for multiple local tests before making many significance claims. A false-discovery-rate procedure may be appropriate depending on the study design and inferential goal.

---

## 6. Feature engineering and mixed data

When clustering on attributes:

- Use an explicit list of variables and document transformations.
- Check distributions, outliers, and missingness.
- Standardize or otherwise scale numeric features when their units differ, using a method appropriate for their distributions.
- Do not automatically treat categorical codes as continuous numbers.
- Consider log, rate, or population-adjusted transformations for highly skewed counts when substantively justified.
- Avoid including redundant variables without considering their combined influence.
- Keep spatial coordinates separate unless geographic distance is intentionally part of the clustering metric.

For mixed spatial and nonspatial data, define the distance model explicitly. For example, a weighted distance combining geography and attributes requires interpretable scales and weights. Test how reasonable alternative weights affect the solution.

---

## 7. Parameter selection and statistical interpretation

### Parameter selection

For density-based methods:

- Use subject-matter knowledge to identify plausible neighborhood distances.
- Examine distance distributions and diagnostic plots.
- Test a range of reasonable parameter values.
- Compare maps and cluster summaries, not just the number of clusters.
- Consider location uncertainty and event accumulation over time when choosing a spatial scale.

For K-means and related methods:

- Compare plausible cluster counts using multiple diagnostics, such as inertia, silhouette, stability, and interpretability.
- Report the feature space used for each diagnostic.
- Avoid treating an elbow or a high silhouette score as a uniquely correct solution.

For spatial statistics:

- Define the outcome variable, spatial weights, null model, permutation count, and significance procedure before interpreting results.
- Use sufficient permutations for the desired precision; record the count and any seed.
- Consider whether counts, rates, or population-adjusted values are appropriate.
- Apply a multiple-testing procedure when making claims from many local tests.

### Interpretation

- A DBSCAN/HDBSCAN cluster is a group defined by algorithmic density criteria, not a hypothesis test.
- A hot spot is a statistically supported local concentration under a specified model and weights, not necessarily a causal process.
- Spatial autocorrelation indicates a pattern relative to a chosen null model, not why the pattern exists.
- Cluster membership and significance can change with CRS, scale, weights, boundaries, temporal aggregation, or feature selection.
- Avoid ecological or causal claims unsupported by the data and design.

---

## 8. Common errors and how to prevent them

| Error | Why it is a problem | Prevention |
|---|---|---|
| Using longitude and latitude with Euclidean distance | Degree distances vary geographically and are not uniform linear units. | Project appropriately or use a suitable geodesic/spherical metric. |
| Treating a point-clustering label as a significance result | The algorithm does not test a null hypothesis. | Use inferential spatial statistics when significance is required. |
| Choosing `eps`, `k`, or a distance band without justification | The neighborhood scale can determine the pattern. | Use domain knowledge, diagnostics, sensitivity tests, and documentation. |
| Including raw coordinates and attributes without scaling | Features with larger numeric ranges can dominate distances. | Scale deliberately and explain the combined distance model. |
| Assuming K-means produces contiguous areas | It has no adjacency constraint. | Use a spatially constrained regionalization method if contiguity is required. |
| Building weights before filtering, then using filtered values | Weights and observations can become misaligned. | Apply exclusions first, then build weights; verify order and counts. |
| Ignoring islands or disconnected components | Local statistics and weights may be undefined or misleading for isolated observations. | Inspect and handle explicitly under a documented rule. |
| Treating nonsignificant local results as definitive absence of a cluster | Low power, scale choice, and multiple testing affect detection. | Report uncertainty and methodological limits. |
| Testing many neighborhoods or settings and reporting only the best-looking result | This introduces selection bias and can exaggerate evidence. | Pre-specify or fully disclose explored settings and their effects. |
| Mapping cluster numbers as if they have an order | Cluster IDs are arbitrary labels. | Use qualitative labels or consistent palette assignment; do not imply numeric rank. |
| Using polygon centroids without checking their meaning | Centroids may be outside polygons or unrepresentative of where activity occurs. | Justify the representation; consider representative points, area weighting, or other methods. |
| Treating raw counts as comparable when exposure differs | Larger populations or observation opportunities may produce larger counts. | Consider rates, offsets, or an appropriate count model. |
| Ignoring the modifiable areal unit problem | Results can change with the choice of polygon boundaries and scale. | Test alternative support where feasible and qualify interpretation. |

---

## 9. Verify correctness and robustness

Use checks at several levels.

### Data and geometry checks

- Confirm source and analysis CRS, geometry types, and distance units.
- Record counts before and after exclusions.
- Check missing, infinite, empty, invalid, duplicate, and out-of-range values.
- Verify that the input unit matches the unit described in the analysis.

### Algorithm and weights checks

- Confirm parameter values are in the intended units.
- Check weights count, neighbor counts, islands, and connected components.
- Confirm data order and weights order match.
- Check that every output label corresponds to the correct feature.
- Inspect whether clusters have plausible size, density, and geography for the stated question.

### Statistical checks

- Reproduce global and local statistics from the same variable and weights.
- Confirm that the reported p-value type and significance threshold are correctly described.
- Account for multiple testing in local inference.
- Compare results with reasonable alternative weights or spatial scales.
- Where appropriate, use permutation or other null simulations consistent with the research question.

### Sensitivity and stability checks

Vary plausible choices, such as:

- Distance thresholds or `eps`.
- `min_samples`, `min_cluster_size`, or `k`.
- Spatial weights and standardization.
- Feature selection and scaling.
- Temporal and areal aggregation choices.

Summarize whether the principal locations or conclusions remain stable. If they change substantially, report that dependency rather than selecting one solution without explanation.

### Visual and independent checks

- Map input data, clusters, noise/outliers, and significant results separately.
- Use a map projection appropriate to the study area and show scale and context.
- Review maps for boundary, CRS, geocoding, or join errors.
- Compare selected results with domain knowledge or an independent dataset when available.
- Verify that saved output preserves the intended CRS, geometry, fields, and labels.

---

## 10. Expected outputs

A reproducible analysis should produce:

1. A spatial output layer retaining a stable feature identifier, geometry, and analysis results.
2. A clear distinction between cluster membership, noise, local statistic, and significance fields.
3. A concise method record containing:
   - Input data and unit of analysis.
   - CRS and distance units.
   - Feature selection and transformations.
   - Algorithm and package versions.
   - Parameters and rationale.
   - Spatial weights definition and treatment of islands.
   - Permutation count, null model, significance threshold, and multiple-testing approach where relevant.
   - Exclusions, limitations, and sensitivity results.
4. Diagnostic tables or figures, such as cluster sizes, noise counts, neighbor counts, test statistics, or parameter comparisons.
5. A map whose legend accurately describes what the method measured.

For unsupervised methods, report the number and size distribution of clusters and the number of noise points where relevant. For local inferential methods, report the statistic and inference procedure rather than labeling every high-valued area as significant.

## 11. Recommended Python ecosystem

- `geopandas`, `shapely`, `pyproj`: vector data, geometry, and coordinate reference systems.
- `scikit-learn`: DBSCAN, K-means, hierarchical clustering, preprocessing, and diagnostics.
- `hdbscan`: HDBSCAN implementations where needed.
- `libpysal`: spatial weights and spatial data utilities.
- `esda`: global and local spatial autocorrelation and hot-spot statistics.
- `spopt`: spatial optimization and regionalization methods.
- `numpy`, `pandas`, `scipy`: data manipulation and numerical methods.
- `matplotlib`, `seaborn`, and GeoPandas plotting: diagnostics and maps.

Check installed package versions and official documentation for API details, especially for spatial weights, local statistics, and regionalization algorithms. Record versions for reproducibility.