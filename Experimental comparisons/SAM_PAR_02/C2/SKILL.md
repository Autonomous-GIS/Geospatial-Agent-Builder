# Python GIS point-pattern analysis

## Purpose and scope

Use this skill to plan, implement, interpret and check analyses of locations of events (fires, incidents, species observations, disease cases, etc.) using Python GIS data. The core scope is planar, two-dimensional point patterns observed in a finite window. First establish whether records are genuinely events: facility locations, a sample of residents, centroids, repeated observations, and weighted counts require different interpretations. This guide does not prescribe a universal CRS, study boundary, bandwidth, grid, significance threshold, or null model. It is not a substitute for survey-design, causal, network-constrained, or space-time modeling expertise.

A spatial point pattern is a realization of a point process inside an observation window `W`. The window describes where events could have been observed—not just where they happened to occur. Intensity is expected events per unit area; it is not the same as probability density, population-adjusted risk, or causal effect. CSR (complete spatial randomness) is a homogeneous Poisson benchmark: equal intensity and independent locations. Many real phenomena have spatially varying intensity, observation effort, access constraints, or dependence, so CSR may be an unhelpful null.

## Geographic observation and event process govern the point pattern

**A cluster of recorded points can reflect a geographic process, a population at risk, or where observations were collected.** Define what each point represents before choosing KDE, a quadrat grid, a neighbor statistic or a randomization null. A species record from a popular trail, crime reported near a precinct, or infections aggregated to clinic coordinates are not independent spatial event locations across an equally observed landscape.

Establish the plausible event-generating mechanism, true event location and positional error, observation effort and eligible geographic window. Population settlement, road access, habitat and environmental suitability determine where events or detections can occur. A convex hull around observed points is not automatically the region of sampling opportunity. If there is strong background variation in population or effort, homogeneous complete spatial randomness may reject for that reason alone, not because of spatial interaction among events.

Choose process-relevant distances, intensity denominators, edge corrections and null model: KDE maps observed event intensity at a declared bandwidth, not probability of individual risk; nearest-neighbor and K functions describe spacing under the specified window and null; network-constrained events may need along-network methods. Genuine coincident events and duplicate uploads are different phenomena, requiring source evidence. Assess temporal clusters separately where events change through time.

**Scientific decision record:** event and eligible population, sampling footprint/effort, geocoding quality, environmental/mobility constraints, hypothesis and null, process scale, selected statistic and uncertainty about geographic interaction.

## 1. Preflight the data

1. Read the file with GeoPandas/Fiona; record feature count, geometry type, CRS, units, source, time span, and relevant marks/weights. Confirm every included feature is a non-empty point (or intentionally convert geometries using a stated rule). Check missing coordinates, invalid/out-of-range longitude/latitude, finite numeric coordinates, duplicates, and events outside the intended window. Investigate—not automatically delete—duplicates: they may be genuine coincident events or geocoding/record duplication. Report retained and excluded counts and the rule for each.
2. Distinguish event location from sampling/design. Ask who/what could have been observed, when and where, whether reporting effort varies, and whether points are weighted or marked. Event counts per population/exposure are not derived from point pattern alone; include a relevant denominator or covariates for risk/intensity questions.
3. Check the CRS before computing distances, areas, buffers or bandwidths. Geographic degrees are not planar length units. Use `set_crs` only to correctly assign known missing metadata; use `to_crs` to transform coordinates. Choose a projected CRS whose distance/area distortion is acceptable for the region and scale; for large regions consider geodesic methods or a suitable regional projection. Inspect known locations and units after transformation. Never "fix" coordinates by relabeling their CRS.
4. Define `W` from the observation process (survey boundary, accessible/inhabitable area, jurisdiction, time period, etc.). Do not default to the convex hull or bounding box unless that is truly the sampling window. Map events and window together and check boundary membership. A physical barrier, a mask of inaccessible land and an arbitrary reporting boundary have different meanings.

Basic GeoPandas pattern (adapt field names and CRS; does not define the scientifically correct window):

```python
import geopandas as gpd

points = gpd.read_file("events.gpkg")
assert points.crs is not None
points = points.loc[points.geometry.notna() & ~points.geometry.is_empty].copy()
points = points.loc[points.geom_type == "Point"].copy()
# Only if source CRS is verified to be geographic and appropriate for the region:
metric = points.to_crs(points.estimate_utm_crs())
xy = metric.geometry.get_coordinates().to_numpy()  # columns x, y; linear CRS units
```

`estimate_utm_crs()` is a convenience, not a universal choice for broad, polar, multi-zone or high-accuracy analyses. Confirm its area of use and units; project the window and all covariate layers consistently. Preserve a copy of the original data.

## 2. Choose the method by question

| Question / estimand | Useful method | Interpretation and cautions |
|---|---|---|
| Where are events concentrated? | Counts per cells; kernel density/intensity estimate (KDE) | Descriptive surface. Cell size/bandwidth determines visible scale. A smoothed hotspot is not a test, risk surface, or cause. State whether output is events per area, weighted intensity, or probability density. |
| How close are neighboring events? | Nearest-neighbor distances; G function | Local event-to-event spacing. A distance ratio can benchmark CSR but depends on the correct window and homogeneous assumptions; it ignores much of the full pattern. |
| How far is an arbitrary location from an event? | F (empty-space) function | Uses distances from sampled locations in the window to the nearest event. Distinguishes event spacing from coverage/gaps; sample test locations inside the actual window. |
| Does interaction vary with distance? | Ripley's K and transformed L | Cumulative second-order summary across radii. Under homogeneous CSR, theoretical `K(r)=πr²`; linearized `L(r)=sqrt(K(r)/π)-r` is near zero. Positive/negative departures relative to a justified null can indicate excess/deficit neighbors at scales, but cumulative K can obscure scale-local effects. Edge correction matters. |
| Is count allocation uneven at a selected grid scale? | Quadrat count summaries/test | Understandable but sensitive to grid origin, shape, number, window clipping and cell areas. A test is only for its specified null and tessellation. |
| Are overall center/orientation/dispersion useful? | Mean center, standard distance, standard deviational ellipse | Global descriptive summaries, possibly weighted if weights have meaning. They do not prove clustering or identify its generating mechanism. |
| Do types/marks associate or repel? | Marked / cross-type functions | Use type-specific or mark-permutation/null methods matched to the question; account for differing intensities. Do not pool types and interpret as one homogeneous pattern by default. |

Use `pointpats` for point-pattern representations, quadrat statistics, random point-process simulation, and distance summaries; API and behavior can change across versions, so check the installed version's documentation. GeoPandas/Shapely prepare vector data; SciPy supplies general statistical/numerical methods; Rasterio can write raster surfaces. `scipy.stats.gaussian_kde` is a generic multivariate probability-density estimator: Scott/Silverman are data-driven bandwidth rules, not universally appropriate spatial smoothing distances. It is not by itself an edge-corrected event-intensity estimator. For intensity, use a suitable spatial kernel estimator or explicitly scale a density estimate by event count and account for edge loss; test the integral/units and boundary behavior.

## 3. Specify the window and null before inference

Write down: the domain `W`; how it was constructed; the observation period; whether event count `N` is conditioned on (fixed-N uniform CSR) or the rate is modeled; the null intensity (constant, inhomogeneous/covariate-driven, or another process); and any edge correction. Homogeneous CSR tests whether points are independent and uniform over `W`, not whether the observed map looks visually random. If accessible area or observation effort varies, uniformity over a polygon may be a poor null. Consider an inhomogeneous Poisson null or explicit effort/exposure model. Distinguish first-order intensity trends (where events are common) from second-order interaction (dependence beyond intensity); a raw K comparison to homogeneous CSR can mistake a broad intensity gradient for clustering.

For simulations, use the same window and correct mechanism in each replicate. If intensity parameters are estimated from the observed points, decide whether to hold them fixed or refit for every simulation; this changes the reference distribution. Boundary correction reduces edge bias but does not repair an incorrect window. For quadrats on irregular windows, cells have unequal intersection areas; equal expected counts can be wrong. Exclude outside cells and use expectations proportional to in-window area or a simulation-based test that respects the window and implementation. Verify exactly how the chosen library treats clipped cells and expected counts.

## 4. Implementation discipline

- Extract coordinates with explicit order `(x, y)` and projected linear units. Track coordinate transformation and preserve event IDs/marks; do not silently sort away paired attributes.
- State event multiplicity/weights. A weighted KDE estimates weighted mass only under the chosen weighting definition; it does not automatically correct population-at-risk or observer effort.
- State the study window, support radii, grid origin/resolution, bandwidth, kernel, edge correction, conditioning on `N`, simulation count, seed, statistic, library versions and output units. Pin versions for production workflows and inspect signatures/docs instead of relying on remembered defaults.
- For KDE, select bandwidth based on process scale and question; compare plausible bandwidths and show sensitivity. Large bandwidth merges peaks; small bandwidth produces noisy local peaks. Use boundary correction or mask/report boundary regions when relevant. For rasters, document transform, CRS, cell size, nodata/mask and whether values are density per square map unit or another quantity.
- For nearest-neighbor, exclude the zero self-distance when finding each point's nearest *other* point. Account for edge effects and ties/duplicates explicitly. Do not treat each point's nearest-neighbor distance as an independent sample for naive standard errors.
- For K/L and F/G, specify edge correction, radius support and maximum scale. Avoid interpreting radii too close to the window diameter, where estimates are poorly supported. Use simulation envelopes under the declared null; distinguish pointwise from simultaneous/global inference. Inspect both the curve and its support.
- For quadrats, report the tessellation and test expected-count assumptions. Very sparse cells undermine asymptotic chi-square approximations; Monte Carlo inference can be more appropriate, provided simulations use the same window/design.
- Set and record a random generator seed for reproducibility. Do not change the scientific null merely because a software API makes a different model convenient.

### Geographic falsification of point clusters

Review a highly populated district, a low-surveillance area, an inaccessible mountain or water area, a road-aligned event series and duplicated coordinates when relevant. Test whether apparent clusters persist under plausible observation windows, effort/population-adjusted intensity and process-relevant distances. A smooth KDE peak does not identify its causal source, and CSR rejection cannot distinguish genuine interaction from inhomogeneous settlement or sampling without a suitable alternative null.

## 5. Verify and report

Before trusting a result:

1. **Data invariants:** output count matches intended included events; all coordinates finite and in units/window; CRS and area units make sense; inspect map overlays, outliers, and duplicates. No events are silently lost in projection, filtering, or rasterization.
2. **Hand checks:** independently calculate a small sample of pairwise/nearest distances and cell counts; confirm units and coordinate order. For a KDE/intensity raster, numerically integrate the surface over the valid window and compare with expected total mass/count within understood edge effects. For quadrats, sum cell counts to the included event count.
3. **Synthetic patterns:** simulate CSR in a simple rectangle and expect L near zero on average; deliberately clustered and regular patterns should depart in the expected direction at the appropriate scales. Test boundary cases (points on edges, duplicates, very few points, concave/holed windows). Simulations validate code behavior, not whether the real-world null is correct.
4. **Independent comparison:** where possible compare a small test case with a second implementation or a transparent calculation, including edge correction conventions. Verify API defaults and shapes on the installed package version.
5. **Robustness:** vary plausible window, projection, grid/bandwidth/radii, edge correction and null assumptions. If substantive conclusion changes, report that dependence rather than selecting the convenient version. When scanning many radii, cells or local locations, address multiplicity/global envelopes and avoid cherry-picking.
6. **Inference:** report statistic, scale/units, null/window, estimator/edge correction, simulation count/seed, uncertainty/envelope type, and caveats. A small p-value rejects the specified null; it is not proof of a causal process. Non-rejection is not proof of CSR. Separate a descriptive density map from inferential claims and from causal explanation.

Expected useful outcomes are a documented and reproducible event set, an explicit observation window and null, a method suited to the question, outputs with known units and scales, diagnostics/sensitivity results, and a bounded interpretation. If key design information is missing, proceed with descriptive summaries that remain justified, label assumptions, and withhold unsupported significance or causal claims; request clarification only when it materially changes the analysis.

## Assumptions and boundaries

Core formulas and examples assume planar Euclidean geometry and a well-defined bounded observation window. For long-distance, geographic, network-constrained, space-time, marked/multitype, clustered or strongly inhomogeneous patterns, select specialized methods and validate their assumptions rather than forcing a planar homogeneous-CSR workflow. No universal parameter values or significance cutoff are implied. Use official documentation matching installed software versions. This skill was researched against pointpats documentation, GeoPandas CRS docs, SciPy KDE docs and a point-pattern methods tutorial; it was not run against user data or independently performance-tested.

## Decision rules and supporting evidence

### preflight-crs

When: Coordinates are to be used for planar distances, buffers, areas, KDE bandwidths, or spatial process statistics.

Action: Inspect the input CRS and units; distinguish assigning metadata from transforming coordinates. Transform to an appropriate local projected CRS with suitable distance/area properties before planar measurement, and preserve the original geographic coordinates for interchange if needed. Do not call set_crs to fix coordinate values.

Limits: A projected CRS may still distort distances/areas if unsuitable for the region or scale; use geodesic methods or a carefully chosen projection for large extents. CRS alone does not validate the coordinate values or observation process.

Check: Confirm known locations and coordinate ranges before/after transformation; verify CRS axis units are linear and inspect distances between known reference locations for plausibility.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### define-window-null

When: Any significance test, simulation envelope, point-process estimate, or interpretation of event density/pattern is planned.

Action: Establish the real population/exposure and the geographic event- or detection-generating process, including access, monitoring effort, habitat, barriers and periods, before specifying a null. Define the observation window as the region where events could actually have been observed, not automatically the convex hull or point bounding box. State whether the null is homogeneous CSR (uniform independent locations conditional on N or rate), inhomogeneous Poisson, or another mechanism, and model effort/accessibility/inhabitable constraints when relevant. Use the same appropriate window in simulations and account for boundaries.

Limits: CSR is a benchmark, not an automatic scientifically plausible null. Fitting intensity from the same events can absorb clustering; a valid test must specify how nuisance intensity is estimated and held/refitted under simulations. A hard study boundary is not the same as physical barriers.

Check: Map the chosen window against survey/effort/accessible-area layers; ensure every event lies in the intended domain; review simulation placements and repeat conclusions under plausible window/null alternatives.

Sources: [Non-Parametric Analysis of Spatial and Spatio-Temporal Point Patterns](https://doi.org/10.32614/rj-2023-025), [Non-Parametric Analysis of Spatial and Spatio-Temporal Point Patterns](https://doi.org/10.32614/rj-2023-025)

### choose-estimand-method

When: The analysis question and spatial scale are known or can be operationalized.

Action: Choose by estimand: map counts/intensity with quadrats or KDE; use nearest-neighbor distances for local spacing; use F for empty-space distance and G for event-to-nearest-event distributions; use K/L for cumulative second-order interaction across a range of radii. Treat centroids/standard deviational ellipse as global summaries, not clustering tests. Choose bandwidth/grid/radius based on process scale and report sensitivity.

Limits: These methods answer different questions. KDE smooths and can conceal hotspots or create edge artifacts; nearest-neighbor ignores much of the pattern; K is cumulative and can mask scale-specific changes. Do not treat visual hotspots, raw z-scores, or a single CSR comparison as causal explanation.

Check: For each output state units, estimand, scale parameters and null (if tested); validate expected direction with synthetic CSR/clustered/regular patterns and compare scale-sensitive diagnostics.

Sources: [Distance-based statistics in pointpats — pointpats v2.6.0 Manual](https://pysal.org/pointpats/user-guide/ripley.html), [Distance-based statistics in pointpats — pointpats v2.6.0 Manual](https://pysal.org/pointpats/user-guide/ripley.html)

### implement-with-explicit-units

When: Selecting a Python method and translating GIS geometries into its numeric inputs.

Action: Extract coordinates in a documented axis order from valid point features; make units, CRS, study window, support/radii, edge correction, weights/marks, random seed and package version explicit. Prefer pointpats for point-pattern summary/simulation tools, GeoPandas/Shapely for vector preparation, SciPy for general computations, and Rasterio for raster products. Inspect the installed version's API before copying examples. For quadrats over irregular windows, account for cell area/intersection with the observation window rather than blindly assuming equal expected counts. For KDE, distinguish probability-density estimator (integrates to one) from event intensity (integrates approximately to event count); do not infer spatial event intensity from SciPy gaussian_kde without scaling and boundary treatment.

Limits: Library defaults, parameter conventions and edge-correction support vary by version. Generic SciPy KDE is not automatically GIS edge-corrected; quadrat tests using equal expected counts are unsafe for unequal-area clipped cells unless the estimator/test handles that design. Never silently drop duplicates or out-of-window events.

Check: Record dependency versions and parameters; cross-check a small hand-computable quadrat or distance example; verify KDE surface's numerical integral against intended units; compare simulations with expected behavior and test edge cells/window membership.

Sources: [Quadrat-based statistics in pointpats — pointpats v2.5.5 Manual](https://pysal.org/pointpats/user-guide/Quadrat_statistics.html), [gaussian_kde — SciPy v1.18.0 Manual](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gaussian_kde.html?highlight=gaussian+kde)

### interpret-and-verify

When: A statistic, map, or hypothesis-test result is ready to report.

Action: Separate descriptive pattern from inferential evidence and causal explanation. For simulated tests, compare observed statistic to simulations under the stated null in the same window; use appropriate global envelopes or multiplicity control when evaluating many radii/local tests. Report Monte Carlo resolution, number of simulations, uncertainty and sensitivity to scale/window/null. Explain what departures mean at specified scales, not as universal clustering or repulsion.

Limits: A small p-value rejects the chosen null, not all possible nulls or a causal mechanism. Pointwise envelopes are not automatically simultaneous/global tests; repeated scales and local tests inflate false positives. A non-significant result does not establish CSR, particularly with low power or few points.

Check: Use reproducible simulation seeds; confirm observed curve, envelopes and p-values are aligned to same radius support; validate counts/units and sample simulations visually; test whether substantive conclusions persist under reasonable modeling alternatives.

Sources: [Distance-based statistics in pointpats — pointpats v2.6.0 Manual](https://pysal.org/pointpats/user-guide/ripley.html), [Distance-based statistics in pointpats — pointpats v2.6.0 Manual](https://pysal.org/pointpats/user-guide/ripley.html), [Non-Parametric Analysis of Spatial and Spatio-Temporal Point Patterns](https://doi.org/10.32614/rj-2023-025)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance only: no runnable helper functions were included, and no executable checks passed.
- No independently supplied reference suite was available; run_checks(null) confirmed none configured.
- Fresh baseline-versus-skill comparison was advisory and explicitly did not establish correctness or independent improvement.
- Sources cover pointpats 2.5.5/2.6.0 docs, current GeoPandas CRS docs, SciPy gaussian_kde docs, and a 2023 methods tutorial; versions and APIs should be checked against the actual runtime.
- No real user dataset, domain-specific observation design, advanced spatial window correction, or broad-scale/geodesic workflow was empirically tested.
