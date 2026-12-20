# Python GIS: mapping point distributions

## Purpose and scope

Use this guide to make a defensible descriptive map of georeferenced point events or observations in Python. Inputs may include coordinates, attributes/weights, groups, or time. Determine the user's question before choosing a map: show individual locations, feature magnitude, local event counts, smoothed concentration, or a population/exposure-adjusted rate. A density map describes the observed pattern; it does not by itself identify statistically significant clusters, risk, causation, or underlying population rates.

Assume common open-source Python GIS libraries (GeoPandas, Shapely, pyproj, NumPy, Matplotlib, SciPy, Rasterio) may be available, but check installed versions and APIs. This is not a replacement for survey design, spatial point-process inference, geocoding validation, domain-specific denominator models, or privacy review. If the request does not specify study window, time scope, unit, or meaning of weights, ask if practical; otherwise state explicit bounded assumptions and avoid inference.

## GIScience reasoning protocol — required for every task

**Geographic meaning comes before code.** Treat a point layer as an imperfect observation of a place-based phenomenon, not merely a collection of coordinate pairs. The goal is a geographically defensible explanation of *where a pattern appears, what process or observation mechanism could produce it, and what the evidence allows us to conclude*. Efficient algorithms and clean graphics are necessary, but they do not establish geographic validity.

Work in this order; keep a short, observable decision record rather than an unsupported claim that the map is correct:

1. **Frame the geographic question.** State the phenomenon, the unit of observation (event, person, facility, sensor, report, sample, etc.), the study area and period, and whether the objective is description, comparison, or inference. Identify what the locations actually represent (true event locations, reporting sites, geocoded addresses, generalized centroids, or modeled positions).
2. **Reconstruct the observation process.** Ask who or what could be observed, where collection was possible, whether geocoding or reporting practices vary by place, and whether repeated coordinates are genuine events or positional generalization. Distinguish an absence of records from evidence of an absence of the phenomenon.
3. **State spatial expectations and alternatives.** Before selecting a heatmap or labeling a concentration, identify plausible geographic explanations (population or facility distribution, access, land use, network corridors, physical barriers, temporal change) *and* competing artifacts (uneven observation effort, duplicated records, boundaries, resolution, or smoothing). These are hypotheses, not findings.
4. **Choose spatial support and representation.** Decide whether the question concerns individual sites, local counts, a surface, an exposure-adjusted rate, or a process operating at a meaningful geographic scale. Choose the CRS, extent, aggregation unit, distance model, and map form to serve that question, not software defaults.
5. **Inspect, diagnose, and revise.** Compare the proposed map with the original points, basic summaries, and any available, relevant geographic context. If a pattern is surprising, test alternative causes before altering symbolization, filtering records, or changing the smoothing radius. Make one justified change at a time and document its effect.
6. **Interpret within evidence limits.** Separate observed concentrations from inferred intensity, risk, statistical clusters, or causal explanations. Identify scale dependence, spatial heterogeneity, edge effects, positional uncertainty, and missing denominators. Communicate where conclusions apply and where they do not.

**Minimum scientific decision record:** geographic question; observation unit and data provenance; spatial/temporal support; geographic assumptions and plausible alternative explanations; chosen method and why it fits the phenomenon; diagnostic checks; remaining uncertainty. If crucial information is unavailable, proceed with a clearly qualified descriptive analysis rather than inventing geographic meaning.

## 1. Inspect and prepare before mapping

1. Read the data and preserve an untouched input. Record row count, fields, geometry/coordinate source, CRS, time coverage, source and any filtering. For tabular longitude/latitude use explicit coordinate columns and axis order (`x=longitude`, `y=latitude`); do not assume columns named `x`/`y` mean this.
2. Check null, empty, invalid, non-finite and out-of-range coordinates; duplicate coordinates/records; unexpected coordinate ranges; timestamps and weights. Duplicates may be meaningful repeated events, not automatically errors. Report retained, excluded and deduplicated counts and the policy used.
3. Inspect CRS. `set_crs` assigns meaning to existing coordinates; `to_crs` transforms coordinates. Never use `set_crs` as a substitute for reprojection. If CRS is unknown, recover it from authoritative metadata or ask; do not guess from visual plausibility. For distances, buffers, KDE bandwidths, area normalization, and regular grids, reproject to a suitable local projected CRS with appropriate units and acceptable distortion. A single UTM zone can be unsuitable for large or multi-zone regions; choose projection for study extent and operation. Geographic coordinates are angular degrees, not metres. Reproject the study boundary consistently too. Check transformed bounds and spot-check a known location.
4. Define the study window and analysis period. Clip/retain points consistently with the stated boundary; note records outside it. For rates or exposure-adjusted conclusions, obtain appropriate population/person-time/usage denominators and model them explicitly—event counts alone are not rates.
5. Examine **where records can and cannot occur or be captured**: positional accuracy and geocoding type, inaccessible places, observation/reporting effort, administrative coverage, and temporal sampling. Inspect whether missingness, duplicate locations, or excluded points are geographically concentrated. State whether spatially varying coverage could explain apparent clusters or gaps.
6. Identify the **geographic scale of the question** before fixing bins or bandwidth. Consider whether relevant relationships follow straight-line proximity, travel networks, ecological connectivity, or another mechanism. Do not treat a Euclidean neighborhood as a model of access or movement without justification.

Typical GeoPandas pattern (verify source CRS rather than copying the example EPSG):

```python
import geopandas as gpd

points = gpd.read_file(path)
assert points.crs is not None  # if missing, resolve authoritative source metadata first
metric_crs = points.estimate_utm_crs()  # only a candidate for compact regional extents
points_m = points.to_crs(metric_crs)
```

For tabular coordinates, create point geometry with explicit columns, e.g. `gpd.points_from_xy(df["longitude"], df["latitude"])`, and set the CRS only when it is known to describe those values. Check the CRS units/area of use and `total_bounds`; `estimate_utm_crs()` is not a universal global projection recommendation.

## 2. Select representation for purpose and scale

Treat each map type as a **geographic measurement decision**. Ask what local variation it reveals or suppresses, which geography defines the denominator or neighborhood, and whether the chosen support matches the phenomenon. Examine the same data at more than one defensible spatial scale when the pattern's stability matters; changes between scales are potential findings or warnings, not merely rendering problems.


- **Raw point map:** best when individual places matter, counts are modest, and symbols remain distinguishable. Use small semi-transparent marks or a simple outline to reduce overplotting; transparency communicates overlap qualitatively, not exact count. If duplicate locations conceal multiple records, show multiplicity or use aggregation.
- **Proportional symbols:** use when each point has an attribute magnitude (not merely event frequency). Scale symbol *area*, not radius, to the value; handle zeros, negatives, outliers and missing values deliberately. Do not use size to encode both count and an unrelated class without a clear legend.
- **Fixed grid / hexagon aggregation:** useful for local counts or weighted sums and for dense points. Select cell width from the analysis question and output scale; document grid origin/alignment and cell dimensions. The result depends on bin geometry, size and alignment (modifiable areal unit problem); do not treat one arbitrary grid as a natural boundary. For count maps, sum points by cell. Distinguish count per cell from count per area; if cell areas differ, compute a density using cell area. Do not divide by population unless the denominator is matched to spatial support and time.
- **Kernel density estimation (KDE):** use when a continuous smoothed surface helps communicate local concentration. KDE spreads each observation's contribution to surrounding locations; bandwidth strongly controls smoothing and apparent detail. Use projected coordinates and choose bandwidth in meaningful map units; show sensitivity to more than one defensible bandwidth rather than implying a unique hotspot. State whether weights are event weights, counts, or another quantity. State raster pixel size separately from bandwidth: pixel size controls sampling/display resolution, not neighborhood smoothing. Consider boundary effects: kernels near a study edge spill outside the observed window; clip only for display unless using a method with explicit edge correction. A simple GIS heatmap and a statistically edge-corrected point-process intensity estimator are not automatically equivalent.
- **Counts versus risk/intensity:** count density or weighted density describes observed records per map area under a specified estimator. It does not account for who/what could generate events, where observations were collected, spatially varying ascertainment, or time at risk. To discuss incidence, exposure, or risk, use an appropriate denominator/model, and make its spatial and temporal support explicit. Adaptive bandwidths may address heterogeneity for some questions but change the distance interpretation and should not be improvised.

The companion `point_grid.py` provides a small, tested NumPy helper for fixed rectangular-grid counts and optional weighted sums; it assumes projected coordinates and returns a numeric matrix, not GIS polygons. It excludes non-finite/out-of-grid points with counts reported and uses NumPy histogram edge behavior (last edge inclusive). It is a validation/example utility, not a replacement for production spatial joins or a general-purpose KDE.

For quick exploratory plots in projected coordinates, `matplotlib.pyplot.hexbin(x, y, gridsize=..., mincnt=1)` shows observations per hexagon when no `C` values are supplied. If `C` is supplied, the reduction function matters (e.g., sum versus mean); ensure the legend describes it. This is a plotting aggregation, not a statistical point-process test. For GIS geometry outputs or reproducible cell IDs, create regular polygons and spatially join/count points, or use a purpose-built binning library; verify point-boundary assignment so every eligible point is counted once.

## 3. KDE implementation and semantics

**Before smoothing**, articulate why observations should influence nearby locations and what geographic distance or process that influence approximates. KDE is a descriptive spatial estimator, not a general model of environmental propagation, road travel, or social interaction. Check whether barriers, anisotropy, uneven effort, or very different urban and rural observation densities make a single isotropic bandwidth misleading. Prefer a scientifically justified kernel/bandwidth and acknowledge when available data do not support one.


Do not choose a bandwidth because it makes a visually pleasing hotspot. Prefer a domain-relevant distance (e.g. meaningful neighborhood scale), compare plausible values, and record units, kernel, weighting, grid resolution, extent, and edge handling. If tool defaults are used, report them and inspect the actual API/version. Weights must be numeric and finite; explain whether they represent event multiplicity, severity, sampling weights, or something else. They alter the surface and do not automatically produce an unbiased estimate.

A key library distinction: `scipy.stats.gaussian_kde` estimates a probability density function of the supplied samples and normalizes over the full sample distribution. Its automatic bandwidth uses a rule of thumb and can oversmooth multimodal patterns. It is not a drop-in interpretation of a GIS count/intensity heatmap. If using it for spatial visualization, understand its normalization, bandwidth covariance and units, and explicitly convert/interpret only if justified. For an intensity surface in events per unit area, use a method whose definition and normalization provide that target quantity; do not call a normalized PDF “events per square kilometre” without deriving and verifying the conversion.

Example outline for exploratory SciPy PDF (not a point-process intensity estimator):

```python
import numpy as np
from scipy.stats import gaussian_kde

xy = np.vstack([points_m.geometry.x.to_numpy(), points_m.geometry.y.to_numpy()])
kde = gaussian_kde(xy, bw_method="scott")  # document this rule and inspect sensitivity
z = kde(np.vstack([grid_x.ravel(), grid_y.ravel()])).reshape(grid_x.shape)
```

For large point sets, generic direct KDE may be slow or memory-intensive. Consider a GIS/GDAL/GRASS/SciPy convolution or spatially indexed implementation suitable for the needed kernel and grid; do not silently switch estimators. Set a finite analysis extent and raster resolution deliberately. Avoid interpreting values beyond the study window or extrapolating a smooth surface into unobserved areas.

## 4. Cartographic choices and expected outcome

Use a sequential perceptually ordered ramp for nonnegative counts/intensity, with a zero/background treatment that is visually distinct. Use a diverging palette only for a meaningful signed difference around a stated midpoint. A log color normalization can reveal low values under a skewed count distribution but changes visual emphasis: label it, and handle zeros explicitly. Do not use rainbow ramps or class breaks that imply precision unsupported by data. Keep the legend units and normalization visible; include study boundary, scale/context, period, CRS/units for metric analysis, source, and method parameters as appropriate. Avoid a title such as “risk hotspots” unless risk was explicitly modeled and supported.

**Diagnose cartographic visibility geographically.** Before adjusting a color palette, inspect the distribution (including zeros, quantiles, outliers, skew and meaningful policy thresholds), the size and location of the features being drawn, and the intended comparison. A rainbow palette, equal intervals on a strongly skewed distribution, saturated symbols, or a small feature surrounded by larger ones can hide real geographic differences or create false visual boundaries. Choose a sequential, diverging, or categorical scheme according to the *meaning of the variable*; use perceptually ordered colors and an explicit neutral/reference value where relevant. If a log transform, quantile break, head/tail break, or outlier annotation is appropriate, disclose it, retain the underlying measurements, and check whether it changes the apparent geography. Do not clip or winsorize extreme observations solely to make the map attractive; do not turn a value just above a class break into a claim of a qualitatively distinct region.

Expected outcomes: a documented geographic question and observation process; competing explanations for prominent map patterns; a reproducible data-cleaning summary; a documented spatial support, method and parameter choice; a map that remains legible at the delivery scale; a clear statement of what the mapped values mean; and sensitivity/quality caveats. If metadata are incomplete, a bounded descriptive map may still be useful, but label the missing information and withhold unsupported inference.

## 5. Verification: test the data, calculation, and artifact

Do not accept visual plausibility as proof. Verify four connected levels, beginning with geographic validity:

**Geographic validity**
- Confirm that the mapped feature, denominator, spatial support, distance assumption and time window correspond to the actual geographic question. Check geocoding/positional uncertainty and spatial variation in data coverage or collection effort.
- For every prominent cluster, empty region, or outlier, check at least one plausible competing explanation (e.g. population/exposure, road or facility access, boundary truncation, repeated coordinates, reporting intensity, or choice of spatial scale) where data permit. Record which explanations were tested and which remain unresolved.
- Compare raw observations with transformed displays and, where justified, across scales, geography boundaries or time. Do not declare a geographic process from a pattern that appears only after one arbitrary smoothing/aggregation choice.

**Data, computation, and presentation** are checked below.

**Data and CRS**
- Confirm record counts before/after filtering, valid geometries, coordinate ranges, correct axis order and CRS. Check transformed coordinates against a known place and ensure projected units match parameter units.
- Verify duplicates are retained or removed by an explicit reason. Confirm temporal filters and study-window inclusion with counts.

**Method and numerical invariants**
- Build a tiny synthetic case with known points: e.g. two points in one cell and one in another must yield counts 2 and 1; the sum of all cell counts must equal the number of in-window eligible points. Test boundary points and missing/outside records.
- For weighted bins, sum output values and compare with the input weight total for counted records; test zero, missing and invalid weights. If reporting rates, independently recompute numerator/denominator for a sample unit.
- For KDE, verify finite/nonnegative values where expected, grid transform/origin/CRS, nodata mask, extent and resolution. An uncorrected finite-domain KDE may not conserve the full input mass inside the clipped window; do not falsely require raster sum equals point count. Instead test behavior on a simple synthetic dataset, document estimator normalization, and numerically integrate with cell area only when that quantity is meaningful. Compare plausible bandwidths and inspect edge behavior. For SciPy PDF, numerical integration over a sufficiently large domain should approach one, but a cropped grid will integrate to less than one; that does not make it an event count surface.
- Reopen exported vector/raster outputs and verify CRS, geometry/affine transform, dimensions, nodata and expected values. Ensure raster orientation (row order) and map extent are not flipped or shifted.

**Visual and interpretation**
- Inspect the actual exported map at the target size. Check point/grid alignment, clipping, empty cells, overplotting, readable legend, color contrast and no misleading class breaks. If rendering matters, inspect the image rather than relying only on code.
- Compare map patterns under plausible grid sizes/bandwidths and against raw points or counts. Stable broad patterns are more defensible than features appearing only under one arbitrary parameter.
- Have the map text state what is mapped (records, weighted sum, PDF or estimated intensity), spatial/temporal support, normalization and limitations. A hotspot label alone is not evidence of statistical significance.

## Diagnose and recover: treat unexpected maps as geographic questions

Use this sequence when a map appears misleading, unstable, or inconsistent with geographic knowledge: **(a) describe the visible symptom; (b) list geographic and data-generation explanations before software explanations; (c) test the most consequential explanations with raw records, metadata, comparative maps or independent context; (d) repair the cause, not just the appearance; (e) rerun data, method, geographic and visual checks; (f) report remaining ambiguity.** Never move or delete observations merely to make a pattern look plausible.

| Symptom | Geographic diagnosis to test | Defensible recovery |
| --- | --- | --- |
| An apparent hotspot follows a road, institution, or major settlement | Actual activity versus population/exposure concentration, access, geocoding to a common site, or uneven reporting effort | Inspect original locations and recording process; compare with relevant contextual layers or matched denominators if available; describe raw concentration unless an adjusted model is warranted |
| An empty area or abrupt edge appears | True geographic barrier versus missing surveillance, study-window truncation, missing coordinates, or clipped kernel support | Map observation coverage and boundaries; compare included/excluded points and edge behavior; limit claims or choose a justified edge-aware method |
| A cluster appears or vanishes after changing a grid or bandwidth | A scale-dependent pattern versus arbitrary cell alignment, MAUP, oversmoothing, or a display artifact | Compare multiple meaningful scales/origins/bandwidths, retain raw-point reference and document stability; avoid claiming a single unique boundary |
| Extreme values disappear or small areas seem unimportant | Skewed values, misleading class breaks, unequal feature size, low perceptual contrast, or color-vision accessibility | Inspect the value distribution; choose semantically matched classifications/colors, annotate meaningful extremes and compare with an alternative display without changing source values |
| High event counts are mistaken for high risk | Differences in population at risk, exposure time, service use, recording effort, or denominator geography | Use matched denominators and justified rate/model where possible; otherwise explicitly report observed counts only |
| Layers or point patterns look shifted or implausible | CRS/datum mismatch, incorrect geocoding, positional generalization, mismatched observation periods or erroneous spatial assignment | Trace source metadata and representative control locations; correct the underlying reference/assignment problem and recheck the geographic interpretation |

**Recovery priority:** scientific validity and honest uncertainty first; cartographic legibility second; computational optimization third. Computational improvements are welcome if they preserve the intended geographic measurement. A map may remain appropriately inconclusive when evidence cannot separate explanations.

## Common failure modes to prevent

- Assigning an incorrect CRS to make coordinates look plausible; mixing CRS; measuring degrees as metres.
- Using KDE defaults with no interpretation of bandwidth or normalization; confusing SciPy probability density with event intensity/counts.
- Treating kernel bandwidth as raster cell size, or treating finer pixels as more accurate data.
- Treating raw counts as rates/risk; ignoring population, effort, reporting bias, temporal exposure, or geocoding uncertainty.
- Silently deleting repeated points, clipping without reporting exclusions, or ignoring missing/invalid weights.
- Drawing many overlapping points and presenting hidden multiplicity as absence; arbitrary grid alignment or a single untested bandwidth.
- Summing values when the intended aggregate is a mean (or vice versa), or reporting counts per cell as area density when cell areas vary.
- Displaying zeros as missing, or using logarithmic color scales without explaining the transformed visual encoding.
- Claiming statistical significance, causality, or a causal hotspot from a descriptive map.
- Treating a geographic pattern as a graphics problem without asking whether observation mechanisms, place context, boundaries, or scale explain it.
- Treating apparent empty space as a genuine absence when geographic coverage or reporting effort is unknown.
- Improving contrast by silently clipping outliers, changing classes or filtering inconvenient locations; confusing a newly visible pattern with a newly validated one.

## Evidence basis and limits

The CRS distinction and projection workflow follow the GeoPandas projections guide; SciPy API documentation defines `gaussian_kde` as a PDF estimator and warns about bandwidth-driven oversmoothing; QGIS's official heatmap documentation illustrates map-unit radius, influence weighting and raster pixel size as distinct parameters. Matplotlib's hexbin API documents bin-count/reduction semantics. Carlos et al. (2010) is a public-health-focused methods primer emphasizing that occurrence density needs background-population context and that fixed versus adaptive bandwidth answers different questions. Geographic validity requires identifying what observations represent, evaluating their spatial and temporal support, checking sampling and exposure, and testing whether a mapped pattern persists under defensible changes in scale or representation. These checks complement computational and visual verification; passing them does not by itself establish causal or inferential validity. These sources support the cited concepts, not every implementation in this guide. Python/GIS APIs change; inspect installed versions and documentation. No independent benchmark of this skill or runnable helper was performed in this build.

## Decision rules and supporting evidence

### choose_representation_by_question

When: When selecting a map for point data, determine whether the question is about individual locations, feature magnitude, local counts, continuous concentration, or exposure-adjusted rates; account for overlap, scale, and audience.

Action: Use raw points when individual locations matter and overlap is manageable; proportional symbols for per-feature magnitude; grids or hexagons for comparable local counts/weighted sums; KDE for a continuous smoothed descriptive concentration. Compare plausible representations at final display scale and label the mapped quantity.

Limits: No representation corrects sampling bias or makes a hotspot statistically significant. Grid size/origin and KDE bandwidth affect patterns; do not equate event density with risk or exposure-adjusted rates. Do not apply planar metric methods to raw longitude/latitude.

Check: Check counts or weighted sums against retained input; inspect point and aggregate alternatives at target scale; record grid dimensions/origin or KDE bandwidth; ensure title and legend say counts, sums, or smoothed estimate rather than unsupported 'risk'.

Sources: [QGIS Documentation documentation](https://docs.qgis.org/latest/id/docs/user_manual/processing_algs/qgis/interpolation.html)

### confirm_crs_before_planar_operations

When: Before calculating distances, bandwidths, buffers, cell areas or regular metric grids, inspect CRS metadata and determine whether coordinate values are correctly described and suitable for the analysis extent.

Action: If CRS is known, transform with `to_crs` to an appropriate projected CRS for planar metric operations. If CRS is missing, recover it from authoritative metadata before assigning it. Validate ranges, axis order, transformed bounds and a known-location example.

Limits: Do not infer CRS from a plausible-looking plot; `set_crs` assigns interpretation and does not transform coordinates. One local projection may not suit large/global extents; choose a projection suited to the operation and study area.

Check: Check CRS before/after, coordinate ranges and units, transformed extent, and a known location. Confirm distance/buffer test results are in expected units and not degrees.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### interpret_density_parameters

When: When producing any KDE/heatmap, or interpreting an existing one, establish estimator semantics, bandwidth, weights, output grid resolution, units, extent and edge behavior before naming or comparing values.

Action: Use a spatial method whose normalization matches the intended quantity (e.g. smoothed event intensity versus a probability density). State what weights mean and choose bandwidth in suitable projected map units; vary plausible bandwidths and distinguish bandwidth from raster cell size. Use explicit edge correction only when supported by the method and required by the question.

Limits: Do not assume GIS heatmap tools and `scipy.stats.gaussian_kde` produce comparable units. SciPy gaussian_kde estimates a PDF, while a spatial intensity method may target events per area. The map is descriptive unless an inferential procedure supports stronger claims; ordinary KDE near boundaries may be biased and clipped surfaces need not conserve total event mass.

Check: Log kernel, bandwidth and units, weights, pixel size, extent and edge policy; verify CRS and raster transform; inspect sensitivity across plausible bandwidths; use synthetic data to test expected shape and normalization, and do not expect cropped surfaces to sum to input counts unless the estimator defines that property.

Sources: [QGIS Documentation documentation](https://docs.qgis.org/latest/id/docs/user_manual/processing_algs/qgis/interpolation.html), [gaussian_kde — SciPy v1.18.0 Manual](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gaussian_kde.html)

### handle_observation_effort_and_denominators

When: When interpreting where point events occur, particularly health, safety, service demand or field observations, ask whether event volume reflects underlying population/exposure or reporting/sampling effort and whether the map should compare risk or simply observed locations.

Action: Describe mapped event concentration as observed records unless an appropriate denominator and observation-process model are available. If comparison of risk/incidence is requested, seek matched population, person-time, usage or effort data for the same spatial and temporal support; compute/report rates or use a suitable model rather than equating count density with risk. Report duplicate, missing-coordinate, time-filter, boundary and exclusion decisions.

Limits: A background-population adjustment is domain-dependent and does not by itself eliminate confounding or ascertainment bias. Do not fabricate denominators or interpret missing effort metadata as uniform coverage. An adaptive bandwidth changes the spatial neighborhood scale and should be chosen only if it serves the stated question.

Check: Record QC and exclusion counts; compare mapped counts with available effort/exposure denominators on compatible support; confirm numerator and denominator period and units; explicitly state unresolved bias and withhold unsupported risk/hotspot conclusions.

Sources: [Density estimation and adaptive bandwidths: a primer for public health practitioners](https://pmc.ncbi.nlm.nih.gov/articles/PMC2920858)

### validate_mapping_outputs

When: Before accepting a point-distribution output or publishing a map, identify a known-answer test and checks aligned to whether the result is a point layer, bin table, raster, or normalized density.

Action: Use synthetic points with known cell counts/weights; check CRS, extent, dimensions, resolution, affine transform, nodata, value range, output reopening, and totals where method semantics require conservation. For KDE, test expected spatial behavior and normalization rather than blindly summing a clipped raster. Inspect rendered map at its target size and compare parameter sensitivity.

Limits: A correct file structure or plausible-looking map does not establish semantic correctness. KDE mass conservation is estimator- and boundary-dependent; pixel size is not bandwidth. API versions/defaults differ, so confirm installed library behavior and document it.

Check: For a binning test, expected counts sum to number of valid in-window records, weighted sums equal valid input weight sum, and a point on a cell boundary follows the documented tie-break rule. For raster outputs, reopen and verify CRS, transform, width/height, nodata and values. View final rendered map and ensure units/parameters match legend.

Sources: [QGIS Documentation documentation](https://docs.qgis.org/latest/id/docs/user_manual/processing_algs/qgis/interpolation.html), [QGIS Documentation documentation](https://docs.qgis.org/latest/id/docs/user_manual/processing_algs/qgis/interpolation.html)

### diagnose_geographic_explanations_before_restyling

When: A point map suggests hotspots, gaps, outliers, strong boundaries, unexpected changes across geographic scales, or a discrepancy between counts and apparent risk.

Action: Define the phenomenon and observation process; write down a plausible geographic mechanism and at least one observation/representation artifact; inspect raw records, geography/coverage, available contextual data and relevant denominator; test sensitivity to scale, boundary, bandwidth and classification. Change data preparation or representation only when the diagnosis justifies it.

Limits: A contextual association, visually convincing map, or stable pattern is not causal evidence or a statistical cluster test. Without exposure/effort or reliable metadata, preserve uncertainty instead of selecting the most appealing explanation. The process should be proportional to the user's question and data.

Check: State the symptom, alternatives checked, supporting/contradicting evidence, repair made, and interpretation that remains defensible. Verify geographic meaning as well as exported CRS, counts, transforms and visual readability.

Operational check: Compare recorded point locations, geographic coverage and relevant population/exposure context before attributing hotspots or gaps to the phenomenon. Verify changes in the observed pattern under justified grid, bandwidth, classification and study-area choices. Software and estimator details are documented by the specific references above.

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The helper is tested only for fixed rectangular-grid counts and weighted sums; it does not produce GIS geometries or rasters, perform KDE, select projections, or handle point-process inference.
- Executable checks are self-authored known-answer tests, not independently supplied reference cases. No independent visual map rendering, baseline comparison, or unseen-task evaluation was performed.
- Method guidance summarizes selected documentation and one public-health-focused methods paper; choices remain domain-, scale-, CRS-, and software-version-dependent.
- The GIScience reasoning and diagnostic instructions added in this pilot have **not** been tested against solver outcomes. Existing `self_checks_passed` refers to the original helper's limited self-authored tests, not a benchmark of this revised skill.
