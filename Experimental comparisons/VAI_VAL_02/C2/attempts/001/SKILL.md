# Python GIS spatial clustering analysis

## Purpose and scope

Use this guide to choose, implement, and check spatial clustering analyses in Python. “Clustering” can mean a partition of records, a concentration of events, spatial association of measured values, local hot/cold spots, or contiguous regions; do not pick an algorithm until the question is clear. No particular dataset, study area, CRS, or package version is assumed. Establish the analytical unit, variable(s), spatial/time scale, desired interpretation, constraints, and installed APIs first. This is methodological guidance, not a substitute for study design or domain review.

## GIScience-first clustering validation protocol

**A spatial cluster is not necessarily a real geographic process, a high-risk area, or a statistically surprising pattern.** Before choosing a clustering method or validating its output, determine what creates observations, what makes geographic locations relevant, and what counts as evidence of a meaningful cluster.

1. **Specify the observed geographic phenomenon.** Are records individual events, repeated sightings, facilities, aggregated population rates or values sampled on a spatial field? Preserve observation time, collection effort, geocoding precision and geographic support; multiple reports from a single institution may create an apparent location cluster.
2. **Choose the type of cluster claim.** Density-connected groups (DBSCAN), autocorrelation of areal values (Moran), high-value concentration (Gi*), contiguous attribute-homogeneous regions (SKATER), and attribute-only groups are distinct targets. Do not convert any one of them into a claim about significant disease risk, natural regions, or causal mechanisms without further evidence.
3. **Define meaningful geographic relationships.** Neighbor selection, distance metric, borders, travel networks, terrain, and observation scale can radically change detected clusters. Determine which adjacency or distance reflects the scientific hypothesis instead of applying a universal eps/k-neighbor default.
4. **Evaluate exposure and background intensity.** A dense set of recorded events may be expected around high population, road traffic, tourist sites or monitoring stations. Assess whether the intended claim requires a denominator, an observation-effort model, spatially appropriate null, or more detailed process data.
5. **Identify competing interpretations.** Examine missing or censored observations, geocoded centroids, boundary truncation, zoning (MAUP), nonstationarity and outliers. A change in clusters under a reasonable scale or neighborhood model is a finding about robustness, not justification to select the most dramatic settings.

The analytical report must identify the geographic unit/process, cluster construct, scale and neighbor mechanism, observation/exposure assumptions, alternative explanations, and exactly which conclusions are supported.

## Start by choosing the estimand

| Question | Typical method | Interpretation and key caveat |
|---|---|---|
| Where do point events form dense groups, with possible noise? | DBSCAN; HDBSCAN for varying densities | Density-connected event groups. Noisy observations are often label `-1`. Not a test that a group is statistically significant or unusual under a spatial null. |
| Are values globally spatially associated? | Global Moran’s I; Geary’s C as a different sensitivity/contrast measure | Overall association under a specified spatial weights graph; it does not locate clusters. A significant global result does not imply every local area is significant. |
| Where are similar/dissimilar values locally associated? | Local Moran’s I (LISA) | HH/LL are same-sign local association; HL/LH are spatial outliers (after centering/standardization conventions). Significance and quadrant encoding are implementation-dependent. |
| Where are high or low values concentrated? | Local Getis–Ord Gi* | Hot/cold concentration of values in a defined neighborhood, not the same question as Local Moran. Check whether focal observation is included (star) and weights setup. |
| How can adjacent polygons be grouped into attribute-similar contiguous regions? | SKATER or another spatial regionalization method | Enforces spatial contiguity while optimizing some attribute criterion; choices of number of regions, constraints, attributes, and graph matter. |
| Which records have similar attributes, regardless of location? | K-means, hierarchical clustering, other feature-space method | Geographic proximity/contiguity is not guaranteed. Add spatial constraints only if required and use a method that explicitly supports them. |

Do not call every map of high values a hot-spot test. A choropleth, density surface, local autocorrelation statistic, and density-based point cluster answer different questions.

## Data and spatial-weights decisions

1. **Define the unit and response.** Points may be individual events or aggregated counts; polygons may contain counts, rates, or estimates. A count is not a rate: account for exposure/population and unstable small denominators where relevant. Avoid inferring event risk from raw counts when opportunity or area differs. For repeated observations, clarify temporal aggregation and dependence.
2. **Inspect geometry and attributes.** Check CRS, geometry types, empty/missing/invalid geometries, duplicate IDs, missing values, duplicate/coincident points, outliers, units, and joins. Use stable IDs; do not rely on row order. Reproject before planar distances, buffers, areas, or coordinate-based clustering. A longitude/latitude pair used with Euclidean distances makes `eps` degrees, not metres; choose an appropriate local projected CRS or geodesic/network distance method. `estimate_utm_crs()` is a useful local starting point, not a universal choice for broad, polar, or multi-zone data.
3. **Choose and audit the graph.** Queen adjacency means polygon pairs sharing a vertex; Rook requires shared boundary edge. KNN gives a chosen number of nearest neighbors but may create asymmetric relations; distance bands encode a chosen threshold and can leave islands. For network phenomena use network distances where appropriate. Record graph construction, ID alignment, symmetry, transformations/row standardization, and whether self-neighbors are included. Inspect degree distribution, isolates, connected components, and map edges. Never silently drop isolates or repair topology without documenting the effect.
4. **Treat scale as a substantive choice.** Distance, neighborhood order, polygon resolution, time window, and aggregation can change the result (including through the modifiable areal unit problem). Choose ranges using subject knowledge, sampling design, and sensitivity analysis rather than a visually pleasing map alone.

## Methods and implementation patterns

### Point density: DBSCAN

For projected point coordinates, a minimal pattern is:

```python
import numpy as np
from sklearn.cluster import DBSCAN

xy = np.column_stack([points.geometry.x, points.geometry.y])  # projected CRS
labels = DBSCAN(eps=500, min_samples=5).fit_predict(xy)  # units: CRS units
points = points.copy()
points["cluster"] = labels
```

`eps` is the neighborhood radius in coordinate units; `min_samples` controls the density requirement. Select them for the process and scale, inspect k-distance curves as exploratory aid, and test plausible alternatives. DBSCAN handles irregular shapes and noise, but a single density threshold can split sparse portions or merge dense ones; results can be unstable across parameter values. For geographic coordinates, use a suitable haversine/geodesic workflow (with radians and distance units handled correctly) or project locally. Do not pass mixed attributes and coordinates without scaling/weighting them intentionally. Duplicate points can affect local density; decide whether they are repeated events, errors, or meaningful multiplicity. Check that each input row receives one label, including `-1`; cluster IDs are arbitrary labels, not ranks.

### Spatial autocorrelation and local statistics (PySAL)

Typical imports are `libpysal` for weights and `esda` for statistics. For polygons, create a weights object aligned to data IDs (e.g., Queen/Rook); for points use KNN or distance-band weights after checking units. Then use `esda.Moran(y, w, permutations=...)` for a global test and `esda.Moran_Local(y, w, permutations=..., seed=...)` for local statistics. APIs change: confirm current package docs and inspect the actual result attributes. Keep the data order exactly aligned with `w.id_order` or its graph equivalent.

Global Moran’s I asks whether values are spatially associated overall under the selected graph and null model; sign alone is not the local pattern. Local Moran yields local association and quadrants; verify the library’s encoding (`esda` has a `geoda_quads` option) before assigning labels. Local tests create many simultaneous comparisons: report the correction strategy (e.g., FDR where appropriate), not raw unadjusted p-values as definitive discoveries. Use the permutation p-values appropriate to the chosen test, set a reproducible seed, use enough permutations for the precision needed, and record permutation count and alternative. Permutation tests do not repair a bad graph, sampling bias, or multiple testing.

### Hot spots: Getis–Ord Gi*

Use local Gi* when the question concerns spatial concentration of high/low magnitudes. Set a substantively meaningful neighborhood, and explicitly check whether the focal observation is included (`Gi*` includes it). PySAL `esda.G_Local` supports `star`; its handling depends on weights structure and transformation, so consult installed-version docs rather than assuming defaults. Do not row-standardize, add self-weights, or change the diagonal mechanically: match the statistic’s assumptions and software guidance. Prefer documented permutation inference when suitable; account for multiple local tests. A positive/negative z-score is not by itself a validated hot/cold label: specify significance threshold/correction and report both direction and evidence. For rates, carefully choose whether to analyze raw rates, counts with exposure treatment, or a model-based rate; sparse denominators can create apparent extremes.

### Contiguous regions: SKATER and related methods

Use spatial regionalization where each output region must be connected and internally similar on selected attributes. `spopt.region.Skater` uses a spatial connectivity graph and attribute names; check current API, input ordering, constraints/floor, handling of disconnected components/islands, and feasibility of the requested region count. Standardize attributes when units/scales differ and defend the distance/criterion. Validate every output region’s induced subgraph connectivity and size constraints, not just its map. Compare multiple feasible solutions/parameters and summarize within-region heterogeneity. If contiguous groups are not required, do not impose them by default.

### Attribute-only clustering

For k-means or hierarchical clustering, build a feature matrix deliberately: select variables, handle missingness, scale continuous variables appropriately, and exclude identifiers/coordinates unless they are part of the intended distance. Check cluster counts, stability, feature profiles, and spatial map. A map may show geographic pattern after the fact but does not make an ordinary clustering spatially constrained. Silhouette scores assess feature-space separation only, not spatial significance or contiguity.

### Geographic evidence checks on apparent hotspots

If a hotspot coincides with a hospital, road junction, administrative center or densely populated area, investigate whether the concentration arises from real events, recording locations or unequal exposure before inferring unusually high underlying risk. If a local cluster disappears when extending the study window, changing the unit of aggregation or using a plausible alternative weight matrix, report that scale or boundary sensitivity. For a contiguous region output, check whether the algorithmic partition corresponds to meaningful spatial connections rather than a natural geographic region inferred from appearance.

For inferential methods, verify that permutation/null assumptions match the sampling and spatial dependence structure to the extent possible; local testing and multiple comparisons can produce false discoveries. Separate statistical evidence, effect size and geographic importance. Avoid causal claims unless a separate identification strategy supports them. For purely descriptive methods such as DBSCAN, label results as parameter-dependent groups and do not invent p-values.

## Inference and interpretation

Distinguish exploratory grouping from formal inference. Density algorithms produce partitions conditional on parameters; they do not produce p-values by default. Moran/Gi* inference depends on weights, null model, permutation scheme, tail definition, and exchangeability assumptions. Local statistics entail multiple tests and spatial dependence; adjust/report this transparently. Do not infer causation from clustering, or claim a statistically significant hotspot solely because a choropleth is visually intense. Spatially constrained partitions are algorithmic solutions to an objective, not proof that natural regions exist.

Record exact software versions, IDs, CRS, data filtering, variable definitions, weights graph/transform, distance units, parameters, random seed/permutations, multiple-testing procedure, and output interpretation. Preserve raw values and add results by stable ID rather than overwriting source data.

## Tested helper: safe ID-based result alignment

`spatial_helpers.py` provides dependency-free `align_labels(input_ids, labels, output_ids)` and `alignment_error(...)`. Use it when model output is positional and results must be joined back after reordering/filtering. It requires unique hashable IDs, one label per input ID, and exactly equal ID sets; it preserves labels such as DBSCAN noise `-1`. `align_labels` raises `ValueError` rather than silently misjoining; `alignment_error` returns a diagnostic string or `None`. The helper is not a GIS validator and does not check CRS, statistics, or geometry. Import it from the published skill folder; its self-authored cases are build artifacts, not a required runtime dependency.

### Geographic diagnosis and recovery gate

Inspect representative true/false-looking clusters on a map of raw observations and meaningful context. When a result seems implausible, diagnose in this order: observation location and sampling process; definition of the measured variable/denominator; geographic support and boundary effects; neighborhood/metric parameters; numerical implementation and ID alignment. Recalculate or rerun after correcting the actual cause, keeping original records and a change log.

Include a geographically adversarial test where relevant: a high-density reporting site with duplicated records, a cluster across a river without a crossing, a polygon boundary that separates otherwise connected observations, or a sparsely monitored area with many missing values. Verify that the chosen method's output is interpreted honestly in each case; an algorithm may behave correctly yet fail to answer the geographic question. State unresolved limitations rather than repairing patterns with arbitrary smoothing or filtering.

## Verification checklist and expected outputs

- **Input:** counts before/after filtering reconcile; IDs unique and stable; CRS known; coordinate units and geometry type make method meaningful; missingness and duplicate event treatment documented.
- **Graph:** number of nodes matches observations; data and weights IDs/order align; no unexpected empty weights, isolates, disconnected components, or asymmetries; graph edges look plausible on a map.
- **Method:** output shape matches input; DBSCAN labels include noise distinctly; local statistics/quadrant codes and Gi* self-inclusion verified against installed docs; regionalization connectedness/constraints checked; arbitrary cluster numbers not interpreted ordinally.
- **Numerics/inference:** finite inputs/statistics; expected null/constant-variable edge cases handled; permutation seed and run settings recorded; p-values, tails, and multiple-comparison corrections correctly described. Test a tiny synthetic case with a known pattern before full analysis.
- **Robustness:** compare plausible `eps`, neighborhood definitions/scales, aggregation units, and parameter choices; report findings that persist and those that change. Sensitivity is informative, not a hunt for one preferred answer.
- **Presentation:** map with appropriate CRS, legend, units, scale, and boundaries; inspect for artifacts and misleading color classifications. Report group sizes, noise share, test statistics and uncertainty as relevant, plus limitations and method-specific meaning.

Expected outputs depend on method: a label per point (including noise) for DBSCAN; a global statistic and inferential output for Moran; local statistic, quadrant, and p-value for Local Moran; local Gi* z-score/p-value and chosen hotspot classification; or region labels plus contiguity/heterogeneity diagnostics for regionalization. Do not promise all methods return all of these fields.

## Evidence and checked status

Guidance was cross-checked against official scikit-learn DBSCAN documentation, PySAL/esda local-statistics documentation and tutorial, spopt SKATER material, and GeoPandas projection documentation. Relevant APIs/versions vary. This build did not run an analysis on a user dataset, execute the snippets, or receive independent test cases; examples are patterns, not a validated end-to-end pipeline. The future agent must verify the installed package signatures and run data-specific checks before making claims.

## Decision rules and supporting evidence

### choose-estimand-first

When: A request asks for clustering, hot spots, spatial similarity, or regions without defining what constitutes a cluster.

Action: Disambiguate target: DBSCAN/HDBSCAN for event-density clusters; global/local Moran for autocorrelation and local association/outliers; Getis-Ord Gi* for high/low value concentrations; SKATER or another regionalization method for contiguous attribute-similar regions. Ordinary k-means is not spatially constrained.

Limits: Methods answer different questions. Local Moran HH is not interchangeable with a Gi* hotspot or density cluster; none establish causation. Clarify response variable, unit, scale and contiguity requirements.

Check: State the target object, response and intended interpretation; check that the method's objective matches. Predict behavior on synthetic clusters, a smooth gradient, and dispersed noise.

Sources: [Hotspot Analysis with Getis-Ord G and G*](https://pysal.org/esda/stable/user-guide/local_getisord.html)

### define-and-audit-neighborhoods

When: A method uses distances, polygon adjacency, spatial lags, or spatial contiguity.

Action: Choose an interpretable graph: Queen/Rook for areal adjacency, KNN for fixed neighbor count, distance band for defensible interaction range, or network cost for network processes. Ensure coordinates/units match distance choice, align graph rows to stable IDs, document weight transformation and self-neighbor setting.

Limits: Neighborhood is a modeling choice. KNN may be asymmetric; isolates and components affect inference/regionalization. Do not silently drop them or presume a single scale is true.

Check: Check ID alignment, CRS/unit, neighbor counts, isolates, components, symmetry, and transformation; inspect map/graph and compare substantive results across plausible neighborhood definitions.

Sources: [Hotspot Analysis with Getis-Ord G and G*](https://pysal.org/esda/stable/user-guide/local_getisord.html)

### match-method-to-input-and-inference

When: A candidate method is selected and parameters/statistical claims are needed.

Action: Match method objective and required inputs to data; for DBSCAN use meaningful coordinate metric/units and tune eps/min_samples with sensitivity; for Moran/Gi* specify graph/null/permutations and multiple-testing treatment; for regionalization validate contiguity and constraints; for feature clustering scale only meaningful features.

Limits: A parameter value is not universal; unsupervised partition quality is not inferential evidence. Package output and defaults differ by version. Permutation p-values rely on the method's null/exchangeability assumptions.

Check: On small synthetic data, verify behavior for dense clusters/noise, constant attributes, separated spatial units and isolates. Inspect parameters, null and resulting labels/statistics; test sensitivity without choosing solely on desired result.

Sources: [DBSCAN](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html)

### verify-data-to-output-chain

When: Python GIS code has produced labels/statistics or a map from spatial input.

Action: Check CRS and units before distances, geometry and IDs before graph/model, row-to-ID alignment, complete observations, expected output shape/type, noise/isolate cases, finite statistics, version-specific result fields, and map plausibility. Use stable-ID joins to attach outputs; preserve source attributes.

Limits: A plausible map or successful script is not proof. A global statistic does not locate local clusters; labels are arbitrary; permutation significance does not resolve bias, confounding, multiple comparisons, MAUP, or causal interpretation.

Check: Run an independently calculated tiny synthetic case with known answer; assert n_results == n_input and stable ID correspondence; inspect graph/map, expected classifications, version/API, and report null, parameters, sensitivity, and limitations.

Sources: [DBSCAN](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No user dataset, full analytical workflow, or installed GIS stack was available; method guidance and code patterns are not validated on real-world study data.
- The only executable tests are self-authored tests of the dependency-free ID/label alignment helper; there are no independently supplied reference cases or benchmark comparison.
- Statistical assumptions, API signatures, parameters, appropriate null models, CRS suitability, and multiple-testing choices remain dataset- and version-dependent and must be checked by the future agent.
- Published package does not establish scientific validity or universal superiority for every clustering task.
