---
name: python-gis-point-pattern-analysis
description: Reusable guidance for Python-based GIS point-pattern analysis, including study-area definition, exploratory summaries, spatial point-process methods, implementation choices, assumptions, and result validation.
---

# Python GIS Point-Pattern Analysis

## Purpose

Use this skill to select, implement, and validate methods for analyzing the spatial arrangement of point events or locations. The central task is not merely to calculate distances: it is to define the process being studied, its observation window, and an appropriate comparison model.

Point-pattern statistics describe spatial structure. By themselves, they do **not** establish causation, explain mechanisms, or correct for unmeasured variation in population, exposure, reporting, or accessibility.

## Operating principles

1. **Define the question before choosing a statistic.** Distinguish “where are events concentrated?” from “are events clustered relative to a specified null model?”
2. **Define the observation window independently of the observed point pattern.** The study-area boundary is part of the statistical model.
3. **Use a suitable projected coordinate system for planar distance and area calculations.**
4. **State the null model and its assumptions.** “Significant clustering” is incomplete without specifying what clustering is relative to.
5. **Account for boundaries, variable intensity, and sampling design.**
6. **Treat maps as exploratory unless supported by a defensible inferential procedure.**
7. **Make analyses reproducible:** record input filters, CRS, window, parameters, software versions, and random seeds.

## 1. Define the analysis

Before coding, determine:

- **What is a point?** An event, an address, a facility, a sampled organism, a crime incident, or another entity.
- **What population of events is included?** Specify time period, event types, inclusion/exclusion criteria, and treatment of missing or imprecise locations.
- **Are repeated coordinates valid?** Multiple events at one location may be real. Do not silently deduplicate them.
- **What is the analysis window \(W\)?** Use a design- or process-based boundary, such as the surveyed area or eligible service region. Do not default to the convex hull or point extent: these are determined by the observed points and can distort inference.
- **What is the relevant distance metric and scale?** Euclidean distance in a suitable projected CRS is common, but may be inappropriate where movement follows a network or where geographic distances are large.
- **Is intensity expected to be constant?** Event rates may depend on population, land use, observation effort, road access, or other covariates.
- **Is the question exploratory or inferential?** Exploratory methods describe a pattern; inferential methods compare it with a stated stochastic model.

If exposure varies, consider whether the quantity of interest is an event intensity per unit area or a rate per unit of exposure (for example, events per resident, road-kilometre, or observation-hour). A uniform spatial null may be unsuitable when exposure is nonuniform.

## 2. Prepare and validate GIS data

### Recommended Python tools

- **GeoPandas** and **Shapely**: vector data, CRS management, geometry operations.
- **NumPy** and **SciPy**: arrays, distance calculations, spatial trees, simulation.
- **pointpats** (PySAL ecosystem): point-pattern summaries, simulations, and related methods. Check the installed version’s documentation because APIs can change.
- **scikit-learn**: density estimation and clustering algorithms such as DBSCAN.
- **PySAL / libpysal**: spatial analysis utilities and supporting data structures.
- **Matplotlib** or **splot**: visualization.

### Pre-analysis checklist

- Confirm geometries are points and the study window is polygonal and valid.
- Inspect null, empty, invalid, and out-of-window geometries.
- Resolve the intended treatment of points on the boundary.
- Check for exact and near-duplicate coordinates. Investigate rather than automatically remove them.
- Check coordinate precision and geocoding uncertainty. Apparent fine-scale clustering may be an artifact of rounded or snapped locations.
- Check that the CRS is appropriate for the study area and units. A CRS with metre units is often appropriate for local or regional planar analysis, but no projection is universally suitable.
- Reproject points **and** the observation window before calculating planar distances or areas.
- Ensure the window represents the area in which events could have been observed, not just the area where events happened.
- Record exclusions and counts before and after cleaning.

Example setup:

```python
import geopandas as gpd

events = gpd.read_file("events.gpkg")
window = gpd.read_file("study_area.gpkg")

if events.crs is None or window.crs is None:
    raise ValueError("Assign or determine both CRS values before analysis.")

# Choose an appropriate projected CRS for the study area.
target_crs = "EPSG:..."  # Replace with a defensible local projected CRS.
events = events.to_crs(target_crs)
window = window.to_crs(target_crs)

window_geom = window.geometry.union_all()
events = events.loc[
    events.geometry.notna()
    & ~events.geometry.is_empty
    & events.geometry.geom_type.eq("Point")
].copy()

inside = events.geometry.map(window_geom.covers)
outside_count = int((~inside).sum())
events = events.loc[inside].copy()

print("Events retained:", len(events))
print("Events outside window:", outside_count)
print("Window area:", window_geom.area)
```

`covers` includes points on the boundary; use a different rule only if justified by the data and analysis design. In older GeoPandas versions, a union operation may have a different method name.

Do not assume that assigning a CRS (`set_crs`) transforms coordinates. Use `to_crs` to transform coordinates from a known source CRS.

## 3. Choose a method that matches the question

| Question | Suitable methods | Main cautions |
|---|---|---|
| Where is event intensity visually concentrated? | Point map; KDE | Smoothing and edge effects; map is not an inferential test |
| Are points closer together than expected? | Nearest-neighbour summaries; Clark–Evans-type statistic | Boundary effects; choice of null model |
| Is clustering or regularity present across multiple distance scales? | Ripley’s \(K\), \(L\), pair-correlation function | Boundary correction; global versus pointwise inference; stationarity assumptions |
| Are counts uneven across the window? | Quadrat counts and simulation or chi-square approximation | Grid origin and cell size; expected-count assumptions |
| Which observations form algorithmic clusters? | DBSCAN or related clustering | Parameters are scale-dependent; clusters are not evidence of statistical significance |
| Does pattern vary with population, covariates, or observation effort? | Inhomogeneous point-process methods | Requires defensible intensity model and exposure data |
| Do points have attributes or event times? | Marked or space-time point-process methods | Must preserve mark/time structure in the null model |

Use more than one method when it helps answer distinct questions, but do not treat agreement among several related summaries as independent confirmation.

## 4. Core concepts and methods

### 4.1 Complete spatial randomness (CSR)

A homogeneous Poisson point process is a common baseline:

- Events are independently and uniformly distributed across \(W\).
- Intensity \(\lambda\) is constant over the window.
- Under an unconditional Poisson model, the event count is random.
- Conditional on the observed event count \(n\), the corresponding null is \(n\) independent points sampled uniformly in \(W\) (a binomial point process).

State which version is used. CSR is often an unrealistic substantive model when events depend on population, land use, accessibility, or observation effort. Rejection of CSR means the observed pattern differs from that particular baseline; it does not identify the cause.

### 4.2 Nearest-neighbour distance

For each point, calculate the distance to its nearest *other* point. Summaries include the mean and distribution of these distances.

For a homogeneous Poisson process on an infinite plane, the expected mean nearest-neighbour distance is approximately

\[
E(\bar d_{\mathrm{NN}}) = \frac{1}{2\sqrt{\lambda}},
\qquad \lambda = \frac{n}{|W|}.
\]

A Clark–Evans-type ratio compares the observed mean nearest-neighbour distance with its reference expectation:

- Ratio below 1: closer spacing than the reference.
- Ratio above 1: greater spacing than the reference.

This infinite-plane reference does not account for a finite, irregular study window. Prefer Monte Carlo comparison under the same window, with a suitable edge-aware statistic, when inference matters. Very small samples, duplicate locations, and nonuniform intensity can make the statistic unstable or misleading.

Basic distance calculation:

```python
import numpy as np
from scipy.spatial import cKDTree

xy = np.column_stack([events.geometry.x, events.geometry.y])

if len(xy) < 2:
    raise ValueError("At least two points are required.")

# k=2: the first result is generally the point itself; the second is
# the nearest other point. Duplicate coordinates can yield distance zero.
distances, indices = cKDTree(xy).query(xy, k=2)
nearest_other = distances[:, 1]

print("Mean nearest-neighbour distance:", nearest_other.mean())
print("Median nearest-neighbour distance:", np.median(nearest_other))
```

For very large datasets, spatial trees are more efficient than constructing a full pairwise distance matrix.

### 4.3 Quadrat counts

Divide the window into cells and count points per cell. Compare observed cell counts with a stated null model.

Use quadrat analysis for coarse-scale heterogeneity or as an accessible diagnostic. Results depend on cell size, grid origin, window shape, and treatment of partial cells. A conventional chi-square approximation can be poor when expected cell counts are small. For an irregular window, base expectations on each cell’s area within the window, or use simulation. Under a uniform fixed-\(n\) null, expected counts are proportional to cell area, not necessarily equal.

Try multiple defensible grid origins or use simulation to assess sensitivity. Do not interpret a particular grid’s significant result as robust if small shifts in the grid change the conclusion.

### 4.4 Ripley’s \(K\), \(L\), and pair correlation

Ripley’s \(K(r)\) summarizes the expected number of additional points within distance \(r\) of a typical point, scaled by intensity. Under homogeneous planar CSR,

\[
K(r) = \pi r^2.
\]

A common transformation is

\[
L(r) = \sqrt{\frac{K(r)}{\pi}},
\]

so \(L(r)-r\) is zero under the theoretical CSR reference. Positive values indicate excess neighbours relative to CSR at that scale; negative values indicate fewer.

The pair-correlation function describes clustering or inhibition at a more local distance scale than cumulative \(K\). It may be preferable where a localized scale of interaction is of interest.

Important requirements:

- Use an edge correction appropriate to the estimator and window. Common choices include translation and isotropic corrections.
- Use the same correction for observed and simulated patterns.
- Choose a distance range that is meaningful and supportable by the window and data density. Large distances are often poorly informed by a finite study area.
- Specify whether the analysis assumes stationary, homogeneous intensity. If intensity varies, a homogeneous \(K\) analysis can mistake a broad intensity gradient for interaction.
- Distinguish pointwise simulation envelopes from global envelopes. Pointwise envelopes do not control the probability of at least one excursion across many tested distances.
- Do not equate a curve outside a pointwise envelope at one distance with a global test of the entire curve.

Translation-corrected estimators use the overlap between the observation window and a translated copy of itself to correct pair contributions near boundaries. For \(n\) points in a window of area \(A\), a common translation-corrected form is

\[
\widehat K(r)
=
\frac{A}{n(n-1)}
\sum_{i\ne j}
\mathbf{1}(d_{ij}\le r)
\frac{A}{|W \cap (W + x_i - x_j)|}.
\]

Conventions and normalizations differ across implementations. Use a vetted library when possible; check its estimator definition, edge-correction option, and version documentation rather than assuming different packages produce identical curves.

A direct implementation based on all point pairs can be \(O(n^2)\), and computing polygon overlaps per pair can be especially expensive. For large patterns, prefer optimized point-process software or an implementation designed for the data scale. Validate any custom estimator against a known library on small test cases.

### 4.5 Kernel density estimation (KDE)

KDE smooths point locations into a continuous surface. A bandwidth controls the smoothing scale; a smaller bandwidth preserves local detail, while a larger one produces a smoother, more generalized surface.

Use KDE for visualization or exploratory intensity estimation. Report:

- Bandwidth and how it was selected.
- Kernel and raster cell size.
- Coordinate units.
- Whether the output represents a density per area or a smoothed count/intensity.
- Edge correction, if used.
- Any exposure or population denominator used to create a rate surface.

KDE values are not raw counts and do not imply statistically significant hotspots. Results can be dominated by bandwidth choice, edge bias, geocoding precision, and raster resolution. A bandwidth chosen for visualization is not automatically appropriate for inference.

### 4.6 DBSCAN and related clustering algorithms

DBSCAN groups points based on a distance threshold (`eps`) and a minimum-neighbour count (`min_samples`); some points may be labelled noise. It can identify clusters of irregular shape and does not require choosing the number of clusters in advance.

Use it as a descriptive segmentation tool, not as a test of clustering against CSR. Its results depend strongly on parameters and distance units; a single `eps` can be unsuitable where density varies across space. Scale coordinate units deliberately and document parameter selection. For large datasets, use indexed implementations and inspect sensitivity to parameter changes.

### 4.7 Inhomogeneous, covariate, marked, and space-time patterns

Use homogeneous CSR only when constant intensity is scientifically plausible or explicitly intended as a simple reference.

When intensity varies, consider:

- **Inhomogeneous Poisson models:** estimate intensity using covariates, exposure, or a smoothed surface.
- **Inhomogeneous \(K\) or related second-order summaries:** account for estimated first-order intensity when assessing residual interaction.
- **Conditional simulations:** preserve relevant structure, such as population distribution, covariates, or sampling effort, while testing for additional spatial interaction.
- **Marked point patterns:** analyze attributes attached to locations, distinguishing spatial structure in locations from associations among marks.
- **Space-time point patterns:** preserve temporal structure and test spatiotemporal interaction only with an appropriate space-time observation window and null model.

Estimated intensity is itself uncertain. Do not treat an arbitrary smoothed surface as a known exposure surface. Fit, diagnose, and validate models; test sensitivity to intensity-model choices.

## 5. Simulation and inference

Monte Carlo simulation is often the clearest way to compare an observed statistic with a finite, irregular study window.

A sound simulation workflow is:

1. Specify the null model and what it holds fixed.
2. Simulate patterns in the same observation window.
3. Use the same sample size when testing a conditional fixed-\(n\) null, or simulate counts too when testing an unconditional Poisson model.
4. Recalculate the statistic using the same edge correction and parameters for every simulation.
5. Use enough simulations for the desired tail resolution. With \(B\) simulations, attainable Monte Carlo tail probabilities are limited by the simulation count.
6. Report whether envelopes are pointwise or global and describe the test procedure.
7. Fix and record a random seed for reproducibility.

For a uniform conditional CSR simulation, draw independent locations uniformly over \(W\). Rejection sampling from the window’s bounding box is simple for small or moderate, reasonably compact windows, but may be inefficient for multipart or highly irregular windows. Prefer a library sampler or a validated polygon-sampling routine for such cases. Ensure holes and multipart geometry are handled correctly.

Do not simulate points uniformly in a bounding rectangle and then leave points outside the study window in the analysis. Do not compare the observed pattern with simulations that use different windows, sample sizes, edge corrections, or parameter settings.

## 6. Implementation and performance guidance

- Use vectorized NumPy/SciPy operations or spatial indexes rather than Python loops over all point pairs where possible.
- Avoid a full \(n \times n\) distance matrix for large \(n\); memory grows quadratically.
- Restrict pair calculations to a justified maximum distance using a spatial tree when the method permits.
- Repair geometry only after inspecting why it is invalid. Geometry repair can alter the analysis window.
- For multipart windows and holes, verify that sampling and area calculations respect all components and exclusions.
- Use deterministic seeds for simulations and document random-number generator choice.
- Preserve raw input data and produce a separate analysis dataset with explicit filters.
- Store outputs with units and CRS, especially distance curves and density rasters.
- Record library versions. For example:

```python
import geopandas
import numpy
import scipy
import shapely

print({
    "geopandas": geopandas.__version__,
    "numpy": numpy.__version__,
    "scipy": scipy.__version__,
    "shapely": shapely.__version__,
})
```

## 7. Common errors and their remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Calculating planar distances in longitude/latitude | Degrees are not consistent linear units; distance and area are distorted | Reproject to a suitable CRS or use an explicitly geodesic method |
| Defining the window from the point extent or convex hull | The window depends on the observed pattern and biases inference | Use an independently justified observation window |
| Ignoring edge effects | Neighbour counts near boundaries are truncated | Use a suitable correction or boundary-aware simulation |
| Calling a map or KDE “significant” | Visual concentration is not a statistical test | Use a stated model and inferential procedure |
| Treating CSR as universally appropriate | Population or effort gradients may drive apparent clustering | Model exposure or intensity and state the null explicitly |
| Removing duplicate points without investigation | Repeated events may be genuine, or duplicates may indicate data errors | Inspect records and define a deduplication rule |
| Using a single arbitrary KDE bandwidth or DBSCAN threshold | Apparent structure can be a parameter artifact | Document selection and perform sensitivity analysis |
| Applying a chi-square test with sparse expected counts | Approximation may be inaccurate | Use simulation or an appropriate exact/Monte Carlo procedure |
| Using pointwise envelopes as global evidence | Multiple distances inflate false-positive risk | Use a global envelope or a clearly scoped pointwise interpretation |
| Using the same statistic for several distance scales without correction | Repeated testing changes error rates | Define the inferential scope and use a global test or adjust interpretation |
| Failing to account for grid origin in quadrat tests | Grid placement can change the result | Vary origins or use a simulation-based assessment |
| Confusing counts, density, and rates | Maps have different meanings and units | Label the estimand and denominator explicitly |
| Ignoring geocoding precision or rounding | Artificial ties or clusters may result | Inspect coordinate precision and test sensitivity at plausible error scales |
| Treating DBSCAN clusters as proof of a point-process mechanism | Algorithmic clusters are parameter-dependent classifications | Describe them as exploratory groups unless separately tested |

## 8. Verify correctness

A reliable analysis should pass checks at several levels.

### Data and geometry checks

- Confirm counts, filters, nulls, duplicates, and points outside the window.
- Verify CRS, distance units, and area units.
- Plot the window and points together, including a map of excluded points if relevant.
- Check that the window area and geometry make sense for the study area.

### Numerical checks

- Confirm nearest-neighbour distances are nonnegative and finite.
- A point’s nearest *other* point should not be confused with its distance to itself.
- Check whether zero distances correspond to valid coincident events or data problems.
- For a homogeneous CSR reference, verify that theoretical \(K(r)=\pi r^2\) and \(L(r)-r=0\).
- Check that KDE output units, normalization, raster cell size, and total-integral behavior match the selected estimator.
- Compare a custom implementation with a trusted package on a small, hand-checkable pattern.

### Simulation checks

- Simulate known patterns within the actual window: uniform CSR, a clustered process, and, where relevant, a regular/inhibited pattern.
- Confirm that the procedure behaves plausibly: it should not systematically label simulated CSR as strongly clustered, and should detect strong alternatives more often than weak ones.
- Verify that simulations stay inside the window, respect holes and multipart areas, and use the intended fixed or random event count.
- Re-run with the same seed and confirm identical results.
- Check sensitivity to the window, maximum distance, edge correction, bandwidth, grid origin, or intensity model.

### Interpretation checks

- Report the null model, observation window, method, parameters, edge correction, simulation count, and inferential scope.
- Distinguish effect size and scale from statistical significance.
- Describe limitations from sampling, exposure, event dependence, location error, or model misspecification.
- Do not claim causality or a mechanism from a point-pattern statistic alone.

## 9. Recommended reporting template

A concise methods and results report should include:

1. **Data:** event definition, period, filters, sample size, location precision.
2. **Window:** rationale, geometry, CRS, area, and boundary treatment.
3. **Question and null model:** for example, fixed-\(n\) uniform CSR or an inhomogeneous model conditional on specified covariates.
4. **Method:** estimator, distance range or spatial scale, edge correction, bandwidth or other tuning parameters.
5. **Inference:** simulation count, seed, test/envelope type, and treatment of multiple distances.
6. **Results:** estimated pattern, scales at which it occurs, uncertainty or envelope comparison, and practical magnitude.
7. **Validation and limitations:** sensitivity tests, diagnostics, known data issues, and assumptions not verified.

A strong conclusion is specific: *“Relative to a fixed-count uniform CSR model in the defined observation window, the edge-corrected summary indicates excess neighbours over the reported distance range.”* It should not overstate what the analysis establishes.