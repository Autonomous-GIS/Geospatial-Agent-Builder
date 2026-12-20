# Python GIS spatial cluster analysis

## Purpose and scope

Use this skill when analyzing georeferenced points or polygons to group nearby observations, find unusual local concentrations or associations, or test overall spatial dependence. These are different objectives: a clustering algorithm assigns groups under a chosen distance/feature space; a hotspot statistic evaluates local concentration/association under a specified neighborhood and null model. Do not silently choose one interpretation of “cluster.” If clarification is unavailable, state the bounded interpretation and, when material, offer conditional alternatives.

Assume spatial data may be points or areal units, but schema, CRS, analysis scale, temporal structure, and inferential goal are not known in advance. Do not invent these. This is methodological guidance, not a substitute for domain expertise, study design, privacy review, or current package documentation. Check installed library versions and APIs before using snippets.

## Geographic process determines the meaning of a cluster

**A cluster is not an intrinsic fact revealed by DBSCAN or Moran's I; it is a claim about locations, observation opportunity and a geographic interaction process at a chosen scale.** First determine whether the task concerns concentrations of events, contiguous landscape patches, shared socioeconomic conditions, environmental source influence, network-connected incidents or unusually high risk after accounting for the population at risk.

An urban concentration of recorded cases may result from larger population and better detection, not higher individual risk. Polygon centroids can misrepresent population locations; adjacent areal rates can be statistically unstable with tiny denominators. A distance-based group can join places separated by water or mountains while a network-based group may split them. Identify valid study regions, observation period and eligible sites before choosing a spatial radius, point density, weights or randomization null.

For exploratory grouping, derive cluster distance and minimum support from spatial process scale and source accuracy, and retain ambiguous/noise observations. For inference, specify an appropriate baseline intensity or areal expectation, weighting structure, multiple-testing policy and geographic support. Test process-relevant alternative scales and source footprints; do not tune a radius or neighbor count until a visually attractive hotspot appears.

**Required scientific record:** geographic phenomenon, data-generating/sampling mechanism, denominator and observation window, interaction model and scale, chosen algorithm and null, limitations on causal or individual-level interpretation and geographic sensitivity checks.

## 1. Define the question before choosing a method

Ask what the requested output should mean:

- **Exploratory groups of nearby events/locations:** density clustering (DBSCAN/HDBSCAN), hierarchical clustering, or a partitioning method.
- **Partition into a chosen number of compact groups:** K-means or another partition method. This is not a significance test.
- **Overall attribute autocorrelation:** Global Moran’s I (or a related global statistic) answers whether values tend to associate spatially under chosen weights; it does not locate a particular hotspot.
- **Local clusters and spatial outliers of an attribute:** Local Moran/LISA can identify HH, LL, HL, and LH patterns conditional on its weights and inferential setup.
- **Local high/low concentrations:** Getis–Ord Gi* (or a justified alternative) is usually more directly aligned than Local Moran when “hotspot” means a concentration of high values.
- **Point-event intensity or excess risk:** distinguish raw event density from elevated risk. Counts need exposure/population denominators when the question is risk, and a point-process/suitable rate method may be preferable to clustering the raw locations.

State whether the goal is descriptive or inferential. An algorithmic label is not a p-value; a significant local statistic is not a unique natural partition or evidence of causality.

## 2. Audit and represent the data

1. Identify observational unit, stable ID, geometry type, event time (if relevant), target attribute, exposure/denominator, study boundary, and provenance. Decide whether point locations represent individual events or sampled locations and whether polygons are analysis units or merely display boundaries.
2. Check CRS, geometry null/empty/invalid status, geometry types, duplicates, missing/outlier values, duplicate IDs, and data joins. Plot the data and boundary before analysis. Confirm the spatial extent and that coordinates fall where expected.
3. **Never infer a CRS from coordinate magnitudes alone.** `set_crs` declares how existing coordinates are interpreted; `to_crs` transforms them. Planar distances on longitude/latitude coordinates are in angular degrees and are generally not meaningful as linear distances. For local planar work, use an appropriate projected CRS with known linear units and area of use; for broad, polar, dateline-crossing, or multi-region coverage, use a suitable geodesic distance or analyze defensible regions separately. Check projection distortion relative to the study scale.
4. For polygon attributes, check whether values are counts, rates, proportions, or smoothed estimates. Raw counts often track population/exposure. Avoid interpreting raw counts as risk; use a substantively justified denominator and account for unstable rates in small populations. The choice of areal units and aggregation can change patterns (modifiable areal unit problem).
5. Preserve a stable row ID and explicitly track row order through filtering, geometry operations, weight construction, and outputs. Do not rely on a GeoDataFrame index after joins/resets unless verified.

## 3. Match methods to the estimand

### Density-based grouping

**DBSCAN** fits point observations where meaningful groups are dense and spatially connected, isolated observations should be marked noise, and one neighborhood radius/minimum support is defensible. `eps` is a neighbor radius, **not** the maximum diameter of a whole cluster; density-connected clusters can extend farther. `min_samples` includes the point itself in scikit-learn. Labels commonly include `-1` for noise. Increase `eps` generally merges/expands groups; decrease it fragments groups or turns more points into noise. Increase `min_samples` demands denser support.

```python
import geopandas as gpd
from sklearn.cluster import DBSCAN

# gdf must have a verified CRS; choose a fit-for-area projected CRS first.
work = gdf.to_crs(target_projected_crs)
xy = work.geometry.get_coordinates()[["x", "y"]].to_numpy()
model = DBSCAN(eps=radius_in_crs_units, min_samples=min_support)
work["cluster"] = model.fit_predict(xy)  # -1 means noise
```

This sketch assumes point geometries, no missing/empty geometry, valid projected units, and a radius in those units. For longitude/latitude, do not pass degree coordinates with a meter `eps`; use a documented haversine/geodesic approach with correctly ordered/radian inputs or project appropriately. For polygons, define a representative point/centroid only if it matches the spatial question; a centroid may fall outside a concave polygon. Consider barriers/network distance if Euclidean proximity is substantively wrong. DBSCAN may struggle with strongly varying densities; consider HDBSCAN or another method rather than forcing a single radius.

### Other exploratory clustering

- **K-means:** choose only when a partition into a meaningful fixed `k` is desired and compact, centroid-based groups make sense. It assigns every observation, including outliers, to a cluster. Scale nonspatial features and explicitly define how spatial coordinates combine with attributes; otherwise units dominate or arbitrary feature weights encode the result. Check initialization/restarts, cluster sizes, centroid plausibility, and stability across `k` and seeds.
- **Hierarchical methods:** use when nested structure and a dendrogram are useful. Choice of linkage and distance changes group geometry; inspect the tree/cut and avoid implying inferential significance.
- **Spatially constrained regionalization:** use when polygons must form contiguous regions, not merely when attributes look spatially similar. Confirm connectivity constraints and check islands/disconnected areas.
- **Spatial + attribute clustering:** standardize only after selecting meaningful variables and scales; define a justified metric/weighting for space versus attributes. Report that this creates groups in a combined feature space. It is not a test that attributes are spatially autocorrelated.

### Spatial autocorrelation and hotspot inference

For polygons, build spatial weights according to the interaction hypothesis: Queen contiguity counts shared vertices, Rook requires shared edges; distance bands encode a scale, and K-nearest neighbors guarantee a chosen neighbor count but may connect across barriers. For points, weights may use distance bands, KNN, or kernels. The weights matrix is part of the model, not a neutral technical default.

With PySAL, a typical local Moran workflow is:

```python
import numpy as np
from libpysal.weights import Queen
from esda import Moran_Local

# gdf and y must have identical row order and stable IDs.
w = Queen.from_dataframe(gdf)
w.transform = "r"  # row-standardized; use only if this matches the intended model
print("islands:", w.islands)
mi = Moran_Local(np.asarray(y), w, permutations=999, seed=2025)
```

This is an API-shaped example, not a universal analysis: verify current `esda`/`libpysal` argument names and result fields. Inspect islands and disconnected components before proceeding. The local Moran quadrants usually encode high-high, low-high, low-low, high-low, but package options/conventions can alter coding; consult the installed docs. Use the p-value field appropriate to the permutation design. Many local tests are performed simultaneously, so report an appropriate multiple-testing adjustment or explain why none is applied. A p-value cutoff alone does not define a hotspot; report statistic, cluster/outlier type, test and correction, weights, and scale.

Global Moran’s I summarizes overall spatial association, not a map of where it occurs. Local Moran’s I identifies local association/outlier patterns. Gi* is more direct for local high/low concentrations. Select the statistic based on the intended interpretation and its assumptions. Consider edge effects, sparse areas, spatially varying observation intensity, rates/denominators, and the suitability of the null/permutation scheme. Statistical significance does not establish practical importance or causality.

## 4. Weights and parameter decisions

- Use contiguity only for areal units where shared boundaries are meaningful. Check whether Queen or Rook fits the question; vertex-only contacts and sliver/multipart geometry can create unexpected links.
- Use distance-band weights when a meaningful interaction distance is known or justified; use a distance diagnostic/subject knowledge to motivate it, not an arbitrary universal threshold. KNN can avoid islands but can create long links in sparse regions.
- Inspect neighbor counts, islands, components, degree distribution, asymmetry, and a map of the graph. Decide how to handle islands explicitly; do not silently drop them or treat an artificial self/neighbor weight as substantively real.
- Decide whether binary, distance-decay, or row-standardized weights fit the question. Row standardization changes the contribution of each neighbor and gives areas with few neighbors different individual weights; report the transformation.
- For DBSCAN, examine a nearest-neighbor-distance distribution as one diagnostic, then test a plausible neighborhood of `eps` and `min_samples`. It is not a formula that uniquely determines parameters. Consider domain scale and expected support.
- For any method, parameters encode assumptions. Show what plausible alternatives do rather than selecting the single map that looks most persuasive.

## 5. Implementation and common failure modes

- Reproject before planar distance analysis; verify units match `eps`/distance thresholds. Do not confuse CRS assignment with transformation.
- Verify point order and coordinate order for all arrays. Rebuild or subset weights after dropping observations; never pass old weights alongside a newly ordered attribute vector.
- Do not compute centroid/representative-point distances for polygons without explaining what that representation means. For areal statistics, contiguity often has a clearer interpretation.
- Handle empty geometries, missing attribute values, duplicate locations, zero denominators, and disconnected areas intentionally. A software default is not a scientific decision.
- Do not interpret an uncorrected local p-value map as definitive evidence. Check permutation count, seed, p-value convention, multiple testing, island handling, and version-specific API.
- Do not infer significance from DBSCAN, K-means, or hierarchical cluster membership. Conversely, do not call a statistically significant local association an algorithmically discovered event cluster.
- Dense spatial data can make pairwise distance matrices expensive. Prefer spatial indexing, sparse neighborhoods, or scalable algorithms; estimate memory/time before materializing all pairwise distances.
- Avoid trying many settings and reporting only a favorable outcome. Predeclare or transparently report exploratory tuning and robustness checks.

### Geographic falsification of apparent hotspots

Inspect a dense residential area with many records, a low-population polygon with an extreme rate, a geographical barrier between near points, an edge/island study region, and uneven sampling effort when relevant. Test whether the pattern remains meaningful under plausible population denominators, study windows, weights and interaction scales. Separate a grouping algorithm's labels from significant clustering under an explicit null, and compare any reported local statistic with multiple-testing-aware inference. A stable cluster in algorithm space does not by itself identify a real environmental or social mechanism.

## 6. Verification, interpretation, and deliverables

Run checks at three levels:

**Input/implementation:** verify CRS, coordinate units, geometries, target variable and ID uniqueness; assert attribute/geometry/weights ordering; inspect weight islands/components; ensure outputs map back one-to-one to retained IDs. Test a small synthetic example with obvious close groups/noise or a tiny hand-checked polygon graph.

**Statistical/spatial:** for clustering, report number of groups, members per group, noise/outlier share, spatial footprint, and sensitivity to parameter choices. Inspect representative and borderline points; map labels with original locations and context. For inferential statistics, report weights and transformation, statistic, null/permutations and seed, significance field/correction, and study scale. Check effect magnitude and substantive relevance, not just significance. Compare plausible weight definitions/scales; do not treat stability as proof of truth.

**Reproducibility:** rerun from a clean, identified input with saved filters, CRS transformations, package versions, parameters, seed, weights construction, and stable IDs. Save the output and diagnostics. Verify counts/labels against input and that maps, tables, and statistical summaries agree. Inspect an actual rendered map when visual claims matter: look for projection artifacts, legend ambiguity, edge effects, overlapping points, misleading color breaks, and missing/unmapped observations.

Expected outcomes should be method-specific: DBSCAN produces group labels plus possible noise; partition methods assign memberships to every included row; global statistics summarize overall dependence; local statistics yield local values/significance and may classify clusters/outliers; Gi* identifies local high/low association under a specified design. There is no guaranteed number or shape of clusters.

A concise report should state objective, observational unit, data/CRS, chosen method and rationale, scale/parameters/weights, missing/island handling, key outputs, sensitivity and validation checks, limitations, and restrained interpretation. Keep exploratory labels distinct from inferential evidence and state unresolved assumptions explicitly.

## Optional tested helper

`point_cluster.py` provides `cluster_xy(xy, eps, min_samples=5)` for finite planar x/y arrays and `dbscan_points(gdf, eps, min_samples=5, label_column="cluster")` for a GeoDataFrame of Point geometries in a projected CRS. The functions return a label list or copied GeoDataFrame, respectively; noise is `-1`. `eps` is in the CRS coordinate units. The helper validates basic shape/finite inputs and CRS/geometry for the GeoDataFrame path, but cannot decide whether the projection is suitable, whether Euclidean distance is scientifically justified, or whether parameters are defensible. Supporting path is relative to this file. Self-authored executable cases cover two separated groups plus noise, `min_samples=1`, and observations exactly at `eps`; they do not validate inferential methods or universal parameter choices.

## References (official documentation; check versions)

- GeoPandas, [Projections and CRS](https://geopandas.org/en/stable/docs/user_guide/projections.html).
- scikit-learn, [DBSCAN API](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html).
- libpysal, [Spatial Weights guide](https://pysal.org/libpysal/stable/user-guide/weights/weights.html).
- esda, [Moran_Local API](https://pysal.org/esda/stable/generated/esda.Moran_Local.html) and [Getis–Ord G/G* guide](https://pysal.org/esda/stable/user-guide/local_getisord.html).

Evidence base is official package documentation for selected CRS, DBSCAN, weights, and Local Moran semantics. This draft has not been independently benchmarked against user-provided cases; the guidance on alternatives and validation is methodological synthesis and should be adapted to the actual study.

## Decision rules and supporting evidence

### define_estimand_before_algorithm

When: The request uses ambiguous language such as 'cluster' or 'hotspot' without specifying whether it asks for nearby groups, extreme-value concentrations, local association, or overall spatial dependence.

Action: Define the real geographic grouping mechanism and observation universe first, distinguishing event concentration, population-adjusted risk, functional/network connectivity and neighboring area attributes. Clarify or state a bounded interpretation. Use density/partition/hierarchical algorithms for exploratory grouping; use Global Moran's I for overall attribute autocorrelation, Local Moran for local clusters and spatial outliers, and Getis-Ord Gi* for local high/low concentrations. Do not call algorithm labels statistically significant hotspots.

Limits: Global/local autocorrelation tests answer attribute-neighborhood questions under a chosen spatial weights and null model; they do not discover an objectively true partition or establish causation. If a choice materially changes the answer and clarification is impossible, report conditional alternatives.

Check: State the estimand, method output, and what it does not establish before presenting results.

Sources: [esda](https://pysal.org/esda/stable/generated/esda.Moran_Local.html)

### project_before_planar_distance

When: A distance-based method, buffer, nearest-neighbor calculation, or distance-band weights will use coordinates whose CRS or units are unknown or angular (for example longitude/latitude).

Action: Verify the source CRS rather than assigning one by guess; transform to an appropriate local projected CRS with meaningful linear units for planar distance calculations, or deliberately use a geodesic/haversine metric with coordinates and units in its required order. Make DBSCAN eps or distance thresholds use the same units as the metric.

Limits: A projected CRS is only appropriate within its area of use and can distort distances; large, polar, dateline-crossing, or multi-region data may need geodesic distances, regional partitions, or another projection strategy. set_crs assigns interpretation; to_crs transforms coordinates.

Check: Print CRS and axis units, inspect extent against CRS area of use, verify transformed coordinate magnitudes/units, and compare a few known interpoint distances.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### choose_algorithm_to_match_geometry

When: Exploratory grouping is the goal and the agent must choose a method family or tune density clustering.

Action: Choose DBSCAN when groups should be spatially connected/density-defined, noise should remain unassigned, and a defensible neighborhood radius and minimum support can be specified. Consider HDBSCAN for varying density; K-means for compact partitions with a meaningful chosen k and scaled features; hierarchical methods when nested structure/dendrogram is useful. For attribute hotspot inference choose local/global spatial statistics rather than treating unsupervised labels as significance.

Limits: DBSCAN can merge density-connected groups and is sensitive to eps and min_samples; it may perform poorly across strongly varying densities. K-means favors centroid/compact-distance structure and can impose arbitrary partitions. Do not include attribute dimensions without scaling and a substantive rationale.

Check: Inspect cluster sizes, noise fraction, spatial footprints, and parameter-neighborhood stability; confirm each cluster's interpreted spatial and attribute properties against original features.

Sources: [DBSCAN](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html)

### define_and_audit_weights

When: A Moran-type local/global statistic or neighborhood-based feature aggregation is being computed.

Action: Choose weights that encode the actual interaction hypothesis: polygon Queen/Rook contiguity for shared boundaries, KNN or a distance band for point proximity, with row standardization only when its interpretation is appropriate. Keep feature ordering and stable IDs aligned between weights and attribute arrays. Inspect neighbor counts, islands, disconnected components, and asymmetries before statistics.

Limits: No weights matrix is universally correct. Queen vs Rook differs in whether vertex-only contact counts; distance thresholds can create islands, while KNN forces neighbors even across barriers. The result is conditional on this graph and transformation.

Check: Assert identical ordered feature IDs before calculation; inspect weights.n, islands, component counts, degree distribution and a plotted sample of neighbor links; manually verify a few boundary/proximity pairs.

Sources: [esda](https://pysal.org/esda/stable/generated/esda.Moran_Local.html), [Spatial Weights - libpysal](https://pysal.org/libpysal/stable/user-guide/weights/weights.html)

### interpret_local_statistics_cautiously

When: Local Moran/LISA or another per-feature significance statistic is used to label clusters, outliers, or hotspots.

Action: Interpret Local Moran HH/LL as local like-with-like association and HL/LH as spatial outlier patterns only where the statistic is significant under the selected null and weights. Use permutation settings and an explicit seed for reproducibility; account for the many local tests (e.g. an appropriate family-wise or false-discovery procedure) and map both significance and cluster type. For high/low concentration specifically, select an appropriate Gi* statistic rather than inferring it from Moran labels.

Limits: Local tests depend on weight definition, transformation, permutation design, and multiplicity correction. Do not treat raw p-values as corrected or transfer quadrant codes blindly between API conventions; islands may receive special handling. Significance is not effect size or causation.

Check: Confirm API quadrant convention and p-value field for installed esda version; report permutation count/seed and correction; compare map against attribute scatterplot / spatial lag and inspect a few local neighborhoods.

Sources: [esda](https://pysal.org/esda/stable/generated/esda.Moran_Local.html), [esda](https://pysal.org/esda/stable/generated/esda.Moran_Local.html)

### validate_sensitivity_and_outputs

When: A spatial clustering or hotspot result is ready to interpret or deliver.

Action: Validate data and output structurally, then test sensitivity to defensible nearby choices of scale, eps/k/neighborhood definition, weights, aggregation, and feature scaling. Summarize cluster size/noise or statistic/p-values, map on context layers, inspect representative and borderline features, and keep IDs/results aligned. Use simulated/known-pattern toy data or hold-out/permutation diagnostics appropriate to the question; publish the parameter choices and limitations.

Limits: Stability is evidence of robustness to tested alternatives, not proof of truth. Silhouette scores and other generic clustering metrics may reward geometrically neat but substantively wrong groups; use them only alongside domain interpretation. A descriptive cluster label does not imply inferential significance.

Check: Re-run from a clean input and fixed random seed; assert one output per retained stable ID, valid label/significance domains, and no CRS/ordering drift; archive code, environment versions, inputs/filters, parameters, weights, and diagnostics.

Sources: [DBSCAN](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.DBSCAN.html)

### choose_hotspot_statistic

When: The request specifically asks where high/low values concentrate rather than merely grouping locations or identifying high-low spatial outliers.

Action: Use a local concentration statistic such as Getis-Ord Gi* with a weights design suited to the analysis scale; include the focal observation when the intended statistic is Gi*. Report z-scores and significance and inspect the data/neighborhood interpretation. Use Local Moran when the question instead concerns local like-with-like association and outliers.

Limits: Gi* is conditional on the chosen weights, statistic variant, input variable, and null/inference design. esda's guide notes binary weights for the demonstrated Gi* implementation; check installed API requirements. Correct/interpret multiple local tests carefully; high values alone are not enough to infer elevated risk.

Check: Confirm star=True and weight requirements in the installed esda version, verify units and values, map z-scores/significance separately, and compare with Local Moran only if that distinction is relevant.

Sources: [Hotspot Analysis with Getis-Ord G and G*](https://pysal.org/esda/stable/user-guide/local_getisord.html), [Hotspot Analysis with Getis-Ord G and G*](https://pysal.org/esda/stable/user-guide/local_getisord.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The tested helper covers only DBSCAN on planar point coordinates, not projections' suitability, inferential statistics, spatial weights, or polygon workflows.
- Executable cases are self-authored geometric examples; no independently supplied reference suite or external semantic review was available.
- Library APIs and statistical practice may change; check the installed versions and adapt parameters and null models to the study.
