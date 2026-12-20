# Python GIS proximity sensitivity analysis

## Purpose and scope

Use this skill to plan and execute reproducible analyses of how spatial proximity results change when defensible assumptions, inputs, or parameters change. Typical outputs include distances, nearest-feature matches, within-distance memberships, buffers, overlap/coverage, and proximity-derived exposure. Assume Python with GeoPandas/Shapely and PyProj; Rasterio/NumPy are optional. No study extent, data schema, acceptable error, or decision threshold is supplied: select these from the actual question, and do not manufacture universal cutoffs.

Sensitivity analysis asks **how results change under specified alternatives**. It does not establish which alternative is true, validate inputs, prove causality, or quantify uncertainty unless uncertainty distributions and dependence are explicitly justified.

## Geographic mechanism determines sensitivity scenarios

**Sensitivity analysis should vary scientifically plausible geographic explanations, not just numeric settings of an available algorithm.** Determine whether proximity represents geometric separation, travel access, environmental exposure, neighborhood interaction or policy-distance before specifying scenarios.

1. **Specify phenomenon and support:** Points may be real sites or approximations for polygons; distances may be between boundaries, centroids, entrances or population centers. Define what interaction is meant.
2. **Derive plausible models:** Compare straight-line versus network only when travel is involved; use different population origins where residence distribution is uncertain; compare boundary versus centroid only where the feature representation changes the estimand; consider directional barriers or transport processes when scientifically relevant.
3. **Name distinct uncertainties:** Positional error, source coverage, projection distortion, population support, missing destination sites, incomplete networks and model assumptions should be tracked separately.
4. **Predefine realistic scenarios:** Select thresholds, distance decay, accuracy bounds and alternative spatial supports from documented policy, measurement precision, field evidence or reasonable physical process assumptions. Do not search cutoffs until a desired hotspot appears.
5. **Explain spatial mechanisms of change:** If a hospital becomes distant under routing, identify the barrier or detour. If an area changes rank under a population origin choice, explain where people live. If zoning affects results, discuss change of support rather than reporting only a correlation.
6. **Keep claims bounded:** Scenario agreement is not proof of source accuracy or causality; scenario frequencies are not probabilities without a defensible distribution.

**Required record:** geographic phenomenon, hypothesized interaction, plausible scenarios and rationale, support and uncertainty, predeclared comparison criteria and limits.

## Decide what proximity means before coding

State the target measure in plain language: e.g. straight-line distance from each address point to the nearest facility geometry; residence within 800 m of any park boundary; share of a district inside service buffers; or network travel time. Identify the unit of analysis, target/source feature IDs, study boundary, time/version of data, threshold inclusivity (`<=` versus `<`), and treatment of overlaps, ties, missing targets, and unmatched features.

Geometry semantics change the answer:

- `geometry.distance(other)` is minimum separation between the full geometries in a planar coordinate plane. Intersecting or overlapping geometries have zero separation.
- Centroid-to-centroid distance is a different construct. A polygon centroid can lie outside a concave polygon; representative points or explicit access points may be better if justified.
- Boundary-to-boundary, point-to-boundary, and point-to-centroid answer different questions. Do not substitute one for another silently.
- Straight-line proximity is not route distance, travel time, visibility, or accessibility. Use a network/cost model where barriers, roads, speed, or impedance matter.
- Ordinary 2-D Shapely/GeoPandas geometry operations do not model vertical distance. Validate geometry types, CRS, null/empty/invalid features, duplicate records, and IDs; retain repair logs and do not assume geometry repair is harmless.

## Choose and verify the distance model

GeoPandas/Shapely operations are planar and distances are in coordinate units. A geographic CRS such as longitude/latitude therefore gives angular-unit calculations, not meaningful metric buffers or ordinary linear distances. Confirm both CRS metadata and coordinate values. **`set_crs` labels/interprets existing coordinates; it does not transform them. `to_crs` transforms coordinates.** Never assign a CRS merely to make an operation run.

For local/regional work, reproject both inputs to a suitable low-distortion projected CRS with known linear units. Choose based on study extent and the decision metric, not solely on a convenient EPSG code or the input's existing CRS. A projection is an approximation and all planar projections have distortion. For broad, multi-zone, polar, antimeridian, or explicitly Earth-surface point distances, use ellipsoidal geodesic calculations such as `pyproj.Geod.inv` or a geodesic-capable tool. `Geod.inv` computes between points; it does not define a geodesic distance between arbitrary polygon boundaries or create geodesic buffers.

Check the CRS units before labeling output as metres. Estimate projection error by comparing representative point-pairs across the study area with geodesic distances, especially near the maximum extent and where distance thresholds are close. If distortions can change nearest matches or threshold membership, use another method or report the affected uncertainty.

## Select the operation that matches the question

- **Nearest geometry / nearest attributes:** `geopandas.sjoin_nearest(left, right, distance_col=...)` is useful with a spatial index. It can return multiple rows when nearest features are equidistant; this is not automatically a duplicate bug. Preserve stable IDs, report ties, and define whether ties are retained, distributed, or resolved by a documented deterministic rule. Do not aggregate before understanding the tie behavior.
- **Pairwise distances:** `GeoSeries.distance` compares aligned rows; ensure the intended row pairing and index alignment. For all-to-all distances use an explicit matrix/spatial index strategy and consider size before materializing a dense matrix.
- **Within-distance membership:** use an appropriate distance predicate or spatial join and explicitly set threshold units and boundary behavior. Keep unmatched entities rather than silently dropping them if they matter to the denominator.
- **Buffer and overlay:** buffer sources then overlay/intersect with targets when the question is about area or coverage, not merely membership. Shapely buffers are polygonal approximations to a circle; `quad_segs` controls linear segments per quarter-circle. Radius is a substantive parameter; resolution/cap/join styles are computational/shape choices that should be varied only when relevant. A line buffer's cap style changes endpoint behavior.
- **Raster proximity:** use when a cell-based distance surface or cost-distance is the actual construct. Define raster resolution, transform, source cells, NoData, connectivity, barrier/cost assumptions, and edge treatment. Cell size and rasterization can change outputs; align grids and test known cells. Do not assume raster Euclidean distance is equivalent to vector/network distance.

Check actual installed GeoPandas/Shapely/PyProj/Rasterio versions and signatures before using API options; keyword names and defaults can vary by version. Use stable feature IDs, not row order or transient spatial-index order, for reproducible joins.

## Design a sensitivity analysis

Start with a named, fully specified baseline that has been sanity-checked. Build alternatives from plausible measurement error, metadata, temporal/source uncertainty, policy ranges, geometry interpretation, projection choice, distance threshold, or model assumptions. Record why each scenario is plausible. Distinguish:

1. **Parameter sensitivity:** e.g. buffer radii / service thresholds, coordinate perturbation scale, raster cell size.
2. **Input-data sensitivity:** e.g. plausible source omissions, positional uncertainty, alternative dates or geocoding locations.
3. **Structural/model sensitivity:** e.g. boundary-to-boundary versus access-point distance, Euclidean versus network distance, alternative projection.

Change one factor at a time when attribution of effects is the priority, but test selected combinations when interactions could be important (e.g. threshold and geocoding error). Use a designed sample rather than an exhaustive Cartesian product when the combination count is large. A scenario grid is not a probability distribution: do not interpret the proportion of scenarios meeting a criterion as probability unless scenarios were sampled from justified distributions and dependencies. If doing Monte Carlo, report distributions, sampling assumptions, random seed, and whether spatial errors are correlated; independent random jitter is often unrealistic for shared geocoding or map registration errors.

Do not mistake numerical buffer smoothness (`quad_segs`) for positional uncertainty or radius sensitivity. Preserve the same input IDs and comparison universe across scenarios when possible; if it changes, explicitly show denominators and unmatched counts.

## Python patterns

Example: local projected nearest features, with explicit source IDs. Adapt the CRS to the study area; the EPSG below is deliberately a placeholder, not a recommendation.

```python
# Assumes input CRS metadata are correct and both layers can use this local CRS.
left_m = left.to_crs(local_projected_crs)   # e.g. a validated CRS variable
right_m = right.to_crs(local_projected_crs)
nearest = left_m.sjoin_nearest(
    right_m[["source_id", "geometry"]],
    how="left",
    distance_col="distance_crs_units",
)
# Inspect ties: a left source_id may appear more than once.
# Confirm local_projected_crs units before labeling distance as metres.
```

Threshold membership for planar geometries, with the comparison operator stated:

```python
# For aligned rows only; use a spatial join/index for many-to-many matching.
d = targets.geometry.distance(sources.geometry)
within_or_on_threshold = d <= threshold_in_crs_units
```

A vectorized scenario loop should compute outputs from a fresh copy or immutable inputs, not repeatedly mutate already-buffered geometries. Store parameter values and software versions with each output. Example sketch (not a complete workflow):

```python
records = []
for radius in plausible_radii:
    scenario_buffers = sources_m.geometry.buffer(radius, quad_segs=16)
    # Calculate the defined membership / area statistic here.
    # Store stable IDs, radius, units, counts and output metrics.
```

For large datasets, use spatial indexes, chunking, and narrow attributes; benchmark against a brute-force subset. Avoid dense pairwise matrices unless necessary. Save a machine-readable scenario table and preserve raw/base inputs.

A small helper is included as `proximity_sensitivity.py`. `categorical_stability` summarizes per-feature category changes across scenario lists (columns are scenarios, rows are feature IDs); `None` is treated as an explicit missing/unmatched state rather than silently omitted. It is a comparison utility, not a GIS distance calculator. See the helper docstring and run its self-tests before use.

## Summarize and interpret results

Match metrics to output:

- Continuous distance: min/max, quantiles, baseline absolute/relative change, and maps of where changes occur. Relative change is unstable near zero; report absolute change too.
- Nearest identity: per-feature match stability, tie frequency, and distance change; distinguish a changed ID with nearly identical distances from a materially different proximity.
- Binary threshold membership: baseline agreement, per-feature stability across scenarios, gains/losses, and robust versus scenario-sensitive locations. Keep missing/unmatched separate from “outside threshold.”
- Buffer/overlay: area and count changes, overlap/Jaccard-style agreement where meaningful, boundary disagreement maps, and affected features. Explain denominator and whether areas are measured in a suitable equal-area CRS.
- Raster: align grids first and report cell resolution, NoData handling, cellwise agreement and spatial clusters of disagreement; apparent precision cannot exceed input/resolution assumptions.

A global mean agreement can conceal spatially clustered failures. Map disagreements and inspect subgroups / boundary locations. Investigate sensitivity near thresholds separately: a small positional error can flip classification close to the cutoff while leaving far-away features robust. Study-boundary clipping may truncate buffers or omit nearby sources outside the boundary; include a justified halo or clearly state edge effects.

## Common errors and their symptoms

- **Degrees treated as metres:** absurd/incorrect buffer sizes or inconsistent distances. Check CRS and units, then reproject or use a geodesic approach.
- **CRS mislabeled rather than transformed:** geometries jump or overlap incorrectly. Compare known coordinates and use `to_crs` when coordinates need conversion.
- **Different meanings for point/polygon distance:** surprising zeros or rankings. Review geometry semantics; full geometry distance can be zero on intersection.
- **Silent tie collapse or duplicated joins:** row counts inflate or chosen closest source changes with row order. Preserve all ties or use a deterministic, justified tie rule.
- **Threshold off-by-one behavior:** features exactly on the cutoff change class. State `<` versus `<=`; test exact equality.
- **Invalid/empty geometries or bad IDs:** exceptions, dropped features, duplicate joins, or unstable re-runs. Audit validity, nulls, duplicates and ID uniqueness before/after every step.
- **Buffers clip to study extent too early:** false edge loss. Use source data beyond the boundary when relevant; document missing outside coverage.
- **Scenario changes are confounded:** cannot tell whether radius, data, or model drove result. Separate scenario factors and log every parameter.
- **One global score reported:** hides local instability. Produce feature-level and mapped differences.
- **Sensitivity claimed as accuracy:** robustness within tested cases does not prove the data or assumptions are correct.

### Geographic sensitivity acceptance test

For each consequential changed result, identify and map the responsible geographic mechanism: boundary definition, population center versus settlement, barrier or road restriction, cross-border provider, positional uncertainty or threshold. Examine where individual matches change rather than reporting only one global stability number. Include a counterexample near a real barrier or boundary when relevant. If a result is stable only at one unsupported threshold, report assumption dependence and do not claim scientific robustness. Distinguish code reproducibility from evidence that any scenario corresponds to the actual geographic process.

## Verification and reproducibility

Before production, make a tiny hand-checkable test set including known distances, overlapping geometries, an exact-threshold pair, equidistant nearest ties, no match, and a study-edge case. Compare GeoPandas/index results against direct Shapely distances or brute force on a small subset. Check expected units, nonnegative distances, unique IDs, output row counts, tie expansion, and count/area reconciliation. For buffers, inspect validity and compare circle area / polygon approximation as resolution increases; verify cap/join choices for lines. For rasters, test a simple grid with known source cell distances and verify transform, pixel size, and NoData behavior.

Re-run baseline and key extremes from stored settings; verify identical outputs under identical versions/inputs or document expected floating-point/order variation. Keep input versions, CRS WKT/EPSG, projection rationale, software versions, scenario definitions, random seeds, code revision, diagnostics, and output hashes. Test outputs as data, not just successful script exit: manually recalculate selected feature examples and investigate anomalous mapped changes.

A defensible report states the question and distance semantics, metric and units, baseline, tested alternatives/ranges and their rationale, output metrics, robust and sensitive places, known edge/data/CRS limitations, and what the analysis does not establish.

## Decision rules and supporting evidence

### choose-distance-model

When: Before any distance, buffer, nearest-feature, or threshold operation, especially when CRS is absent, geographic, regional/multi-zone, or units are ambiguous.

Action: Define the real spatial interaction (geometric separation, network movement, barrier-dependent exposure or feature-boundary relationship), source observation and acceptable geographic error first. Select the coordinate and distance model on that basis; for local planar relationships use a defensible low-distortion CRS and assess geodesic discrepancies if they may affect conclusions. Do not let library availability determine the metric. For large-area, polar, antimeridian, or explicitly Earth-surface measurements, use a geodesic method (for point pairs, e.g. pyproj.Geod.inv) or an explicitly geodesic-capable workflow; do not treat longitude/latitude degrees as linear distances.

Limits: No projection is universally best; projection choice depends on extent, purpose, and distortion. Geod.inv is point-to-point; it does not by itself define geodesic polygon distance or buffers. Do not infer CRS from coordinate magnitudes alone.

Check: Check CRS metadata, datum, projected units, study-area extent and projection area of use. Test known/control pairs and compare representative projected distances with ellipsoidal Geod distances; ensure discrepancies cannot change the decision or state them as a limitation.

Sources: [Projections — GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/user_guide/projections.html), [Projections — GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/user_guide/projections.html), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.sjoin_nearest.html?:~:text=sjoin_nearest-_geopandas._mergingdata.html%20for%20more%20details.), [Geod - pyproj 3.7.2 documentation](https://pyproj4.github.io/pyproj/stable/api/geod.html)

### define-geometry-meaning

When: When selecting input geometries or comparing proximity results, particularly with polygon/line features, missing/invalid geometry, or centroid-based workflows.

Action: Define whether distance means point-to-point, point-to-boundary, nearest points between full geometries, centroid-to-centroid, network travel distance, or another explicit quantity. Prefer full geometry distance when that is the question; use centroids only when justified by the analytical construct, and note centroids may fall outside concave polygons. Validate geometry type, empties, validity, duplicates, units, and geometry-repair changes before processing.

Limits: Shapely/GeoPandas geometry distance is planar and ignores Z; it is not travel time or network distance. Repair operations can change shape and area; preserve originals and report repaired/removed records. Polygon overlap implies zero separation even if centers are distant.

Check: Inspect representative features and geometry types; flag null/empty/invalid geometries, count them before and after repair, compare repaired shapes to originals, and hand-check cases where centroid and full geometry methods should differ.

Sources: [Projections — GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/user_guide/projections.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.buffer.html)

### design-plausible-scenarios

When: When results may depend on uncertain choices such as buffer radius, source date/completeness, representation, projection, threshold definition, or buffer approximation.

Action: Build a traceable scenario set around a documented baseline. Vary parameters over plausible ranges grounded in measurement uncertainty, policy alternatives, or source documentation; separately label input-data, parameter, and model-structure variations. For consequential interactions, evaluate selected combinations or a designed sample rather than relying only on one-factor-at-a-time tests. Keep random seeds and all scenario settings; do not treat scenario frequency as probability unless scenarios were probabilistically sampled from justified distributions.

Limits: A scenario sweep measures conditional sensitivity to choices tested, not overall uncertainty or truth. Avoid arbitrary ranges and combinatorial explosion; include practical extremes and meaningful alternatives. For buffers, vary radius as the substantive parameter; vary quad_segs only if approximation error can matter, not as a surrogate for radius uncertainty.

Check: Require scenario table with named baseline, varied choice, rationale, value/range, fixed choices, and reproducibility metadata. Confirm scenario endpoints are plausible and include a counterfactual showing whether output conclusions change.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.buffer.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.buffer.html)

### select-proximity-operation

When: After distance semantics and metric are chosen, select the computational operation that yields the target quantity.

Action: Use GeoPandas sjoin_nearest for nearest geometry joins (expect multiple rows for equidistant ties; record distance_col and decide whether ties are retained or resolved by an explicit rule); use GeoSeries.distance for pairwise aligned geometry distances; use threshold predicates or spatial joins for within-distance membership; use buffers and overlay for area intersections/coverage; use a network model for travel distance and a raster distance algorithm only when cell-based source/cost assumptions match the question. Keep a stable source feature ID and explicitly define inclusive versus exclusive threshold comparisons.

Limits: sjoin_nearest uses the planar CRS units and nearest geometry, not network accessibility. Distance join ties may duplicate left records; aggregating blindly changes counts. Buffer polygons approximate circular arcs. Raster distance depends on cell size, transform, NoData, connectivity, and whether Euclidean or cost distance is intended.

Check: Validate with a tiny hand-checkable dataset containing known nearest distances, exact threshold equality, overlapping geometries, equal-distance ties, and unmatched features. Compare spatial-index output against brute-force distance calculations on a subset; reconcile output row counts and unique IDs.

Sources: [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.sjoin_nearest.html?:~:text=sjoin_nearest-_geopandas._mergingdata.html%20for%20more%20details.), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.sjoin_nearest.html?:~:text=sjoin_nearest-_geopandas._mergingdata.html%20for%20more%20details.), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.buffer.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.buffer.html)

### summarize-and-verify-sensitivity

When: After computing one or more proximity scenarios, before asserting robustness or reporting a recommended threshold or affected set.

Action: Compare continuous distances using absolute/relative change and distribution summaries; compare nearest-feature identity with match stability; compare threshold membership with baseline agreement and per-feature stability across scenarios; compare buffer/overlay outputs with area/count differences and spatially map disagreements. Report which locations are robust versus scenario-sensitive, preserve unknown/unmatched separately, and state tested ranges, assumptions, data limitations, and whether scenarios are probabilistic. Sensitivity is not validation, completeness, accuracy, or causal evidence.

Limits: Do not hide local disagreement behind a global average; do not interpret agreement as truth. Choose metrics appropriate to the output and account for ties, changing denominators, study-boundary truncation, and spatial dependence. No universal sensitivity cutoff is appropriate.

Check: Rerun baseline and selected edge scenarios from logged settings; compare counts of unique input IDs and unmatched cases; manually recalculate sample features; inspect disagreement map and summary tables; ensure all metrics explain denominator and scenario assumptions.

Sources: [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.sjoin_nearest.html?:~:text=sjoin_nearest-_geopandas._mergingdata.html%20for%20more%20details.), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.sjoin_nearest.html?:~:text=sjoin_nearest-_geopandas._mergingdata.html%20for%20more%20details.)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- General guidance only; no dataset, study extent, acceptable error, or use case was provided.
- Pure-Python categorical_stability helper has builder-authored tests; it does not perform GIS calculations.
- No independently supplied reference suite or unseen-task comparison was available; semantic correctness and superiority to a baseline are not established.
- Raster proximity details are conceptual and no raster-specific helper or integration test was included.
- GIS code examples require verification against the user's installed GeoPandas, Shapely, PyProj, and Rasterio versions and an appropriate study-specific CRS.
