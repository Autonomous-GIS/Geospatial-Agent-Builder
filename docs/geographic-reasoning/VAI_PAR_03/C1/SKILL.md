# Python GIS Skill: Proximity Sensitivity Analysis

## Purpose

Use this skill to measure how GIS results based on spatial proximity change when distance thresholds, measurement methods, spatial data, or uncertainty assumptions change.

Proximity sensitivity analysis is useful for questions such as:

- How many people or sites fall within a chosen distance of a facility?
- How does the answer change across several distance thresholds?
- Which locations change classification when the threshold or distance method changes?
- How robust are proximity results to positional uncertainty, map resolution, or network assumptions?

The analysis must define what “near” means, which features are being compared, and what distance or travel-cost measure is appropriate. Do not treat proximity as a single universal operation.

---

## Core Concepts

### Source, target, and proximity measure

Identify:

- **Sources:** features to which distance is measured, such as clinics, roads, or hazards.
- **Targets:** features being assessed, such as addresses, census areas, or ecological sites.
- **Distance measure:** the quantity used to define proximity.
- **Threshold:** the distance or travel cost used to classify a target as near or far.
- **Outcome:** the statistic or classification whose sensitivity is being assessed.

For target feature \(i\), define its nearest-source distance as:

\[
d_i = \min_j d(T_i, S_j)
\]

where \(T_i\) is a target, \(S_j\) is a source, and \(d\) is the selected distance measure.

At threshold \(r\), a binary proximity result is:

\[
y_i(r) = I(d_i \le r)
\]

where \(I\) is 1 when the condition is true and 0 otherwise. State whether the threshold is inclusive; `distance <= threshold` is a common convention.

### Define the geometry interpretation

Distance between geometries may mean different things:

- **Feature-to-feature distance:** minimum distance between any points in two geometries. For polygons, this is typically boundary-to-boundary distance and is zero when they overlap or touch.
- **Centroid distance:** distance between representative points. This can be misleading for large, irregular, or multipart features.
- **Point-to-feature distance:** distance from a point to the nearest part of a line or polygon.
- **Representative-point distance:** distance from a stable point inside a polygon, such as a point-on-surface, to a source.

Choose the interpretation that matches the question, and record it.

### Distance types

- **Planar Euclidean distance:** straight-line distance in a projected coordinate system. Suitable for many local or regional analyses when projection distortion is acceptable.
- **Geodesic distance:** distance over the Earth’s surface. Consider for continental, global, or large-area analyses.
- **Network distance or travel time:** shortest-path distance or cost along a road, path, utility, or other network. Use when movement is constrained by a network.
- **Cost distance:** accumulated travel cost through a raster or other friction surface. Use when travel varies by land cover, slope, or other spatial impediments.

A Euclidean buffer does not represent network accessibility. Do not interpret it as travel time or route distance.

### Sensitivity dimensions

Proximity results can be sensitive to:

- Threshold values and threshold inclusivity.
- Coordinate reference system, projection distortion, and units.
- Geometry interpretation and feature representation.
- Source and target data completeness, positional accuracy, and scale.
- Network topology, routing mode, barriers, and travel speeds.
- Raster cell size, alignment, resampling, and NoData handling.
- Feature matching, ties, duplicate features, and aggregation rules.
- The outcome metric, such as count, percentage, area, population, or rank.

---

## Recommended Workflow

### 1. Define the analysis question

Write down:

1. What are the sources and targets?
2. What does “near” mean for this application?
3. Is the result a nearest distance, a within-threshold classification, a count of nearby sources, or an aggregate exposure?
4. Which units and thresholds are meaningful?
5. What assumptions will be varied?
6. What summary statistics and maps are needed?

Keep the analytical definition separate from the software implementation.

### 2. Inspect and prepare the data

Check:

- Each layer has a known CRS.
- Geometries are non-empty and valid, or invalid geometries are handled deliberately.
- Required identifier fields are present and unique where expected.
- The study area and layer coverage are appropriate.
- The data’s positional accuracy and scale support the requested thresholds.
- Units are known and compatible.

For planar distance, reproject both layers into the **same appropriate projected CRS**. Do not calculate metre-based thresholds from longitude/latitude coordinates. A CRS with metre units is not automatically suitable for every region; consider local projection distortion, particularly for large study areas.

### 3. Compute the baseline proximity measure

Calculate nearest distances or network costs using the method appropriate to the question. Keep the baseline calculation independent of the threshold sweep when possible: one set of distances can be evaluated at many thresholds.

### 4. Vary meaningful assumptions

Use a threshold sweep for threshold sensitivity. Add other scenario variations when they can plausibly affect the result, such as:

- Alternative source datasets or source definitions.
- Euclidean versus network distance.
- Alternative representative points for polygon targets.
- Different network modes or barriers.
- Alternative raster resolutions or cost surfaces.
- Plausible positional-uncertainty scenarios.

Do not vary many assumptions without recording which change caused each result.

### 5. Compare outcomes

Report both overall and spatial changes. Possible measures include:

- Number and percentage of targets within each threshold.
- Change from baseline in counts, proportions, or weighted exposure.
- Newly included and excluded target identifiers.
- Jaccard similarity between classified sets.
- Agreement rate or a confusion matrix between scenarios.
- Correlation or rank correlation for continuous distances or rankings.
- Maps of distances, classification changes, and areas of disagreement.

For binary classifications \(A\) and \(B\), Jaccard similarity is:

\[
J(A,B) = \frac{|A \cap B|}{|A \cup B|}
\]

If both sets are empty, define and document a convention rather than dividing by zero.

### 6. Validate and communicate

Check the results using the verification guidance below. Provide the assumptions, CRS, units, threshold rules, data versions, and method alongside the results.

---

## Methods and When to Use Them

### Threshold sweep

Evaluate the same distance measure at multiple thresholds. This is the default method when the decision boundary is uncertain or policy uses a range of plausible distances.

Useful outputs include a threshold-by-outcome table and a map showing targets that change classification.

### One-at-a-time scenario analysis

Vary one assumption at a time while holding the others fixed. This is appropriate for a small number of interpretable assumptions and helps identify which assumption drives a change. It does not capture interactions between assumptions.

### Multi-factor scenario analysis

Test combinations of assumptions when interactions are plausible—for example, threshold × travel mode × network scenario. Use a carefully designed scenario matrix rather than an unmanageable full factorial design.

For a large number of uncertain parameters and a numeric outcome, consider formal global sensitivity methods such as Morris screening or Sobol indices. These require an explicit parameter model, suitable sampling, and enough runs; they are not substitutes for defining credible scenarios.

### Positional-uncertainty simulation

Use Monte Carlo simulation when source or target locations have quantified positional uncertainty and the probability of being within a threshold is relevant.

For each simulation:

1. Sample positions or geometries from a defensible error model.
2. Recompute distances and outcomes.
3. Summarize the fraction of runs in which each target is near.
4. Summarize the distribution of aggregate outcomes.

Do not jitter geometries arbitrarily. Use an error model appropriate to the data and preserve relevant constraints, such as network membership or polygon topology. A simulation based on an unsupported error model gives precise-looking but unjustified results.

### Network proximity

Use network analysis when accessibility depends on routes, connectivity, or travel impedance. Confirm that:

- The network is connected and correctly noded.
- Directionality, turn restrictions, barriers, and travel mode are represented as required.
- Snapping locations to the network is controlled and documented.
- Edge weights have correct units and meanings.
- Disconnected targets are handled explicitly.

Network distances are sensitive to network completeness and routing assumptions as well as the threshold.

### Raster or cost-distance proximity

Use raster distance or cost-distance methods when the movement surface is inherently raster-based or when spatially varying friction matters. Test sensitivity to cell size, grid alignment, resampling, barriers, and NoData treatment. A raster result may change with cell size even when the underlying conceptual model does not.

---

## Python Implementation Guidance

### Nearest planar distance with GeoPandas

Use `geopandas.sjoin_nearest` for nearest-feature distances when both layers share a suitable projected CRS. The returned distance uses the CRS’s coordinate units.

```python
import geopandas as gpd
import pandas as pd

targets = gpd.read_file("targets.gpkg")
sources = gpd.read_file("sources.gpkg")

if targets.crs is None or sources.crs is None:
    raise ValueError("Both layers must have a defined CRS.")

# Choose a suitable projected CRS for the study area.
analysis_crs = "EPSG:32633"  # Example only; choose an appropriate CRS.

targets = targets.to_crs(analysis_crs)
sources = sources.to_crs(analysis_crs)

targets = targets.loc[
    targets.geometry.notna() & ~targets.geometry.is_empty
].copy()
sources = sources.loc[
    sources.geometry.notna() & ~sources.geometry.is_empty
].copy()

if targets.empty or sources.empty:
    raise ValueError("Targets and sources must contain usable geometries.")

# Add stable identifiers if the input does not already have them.
if "target_id" not in targets:
    targets["target_id"] = targets.index.astype(str)
if "source_id" not in sources:
    sources["source_id"] = sources.index.astype(str)

nearest = gpd.sjoin_nearest(
    targets[["target_id", "geometry"]],
    sources[["source_id", "geometry"]],
    how="left",
    distance_col="distance_units",
)

# Nearest joins can return multiple records for equal-distance ties.
# Reduce to one nearest distance per target; retain ties separately if
# source identity is itself part of the analysis.
nearest_distance = (
    nearest.groupby("target_id", as_index=False)["distance_units"]
    .min()
)

# If the chosen projected CRS uses metres:
nearest_distance = nearest_distance.rename(
    columns={"distance_units": "distance_m"}
)
```

Important implementation notes:

- Confirm the projected CRS’s units before naming a field `distance_m`.
- If the nearest source identity matters, define a tie policy. Do not silently assume one nearest feature when multiple sources are equidistant.
- A missing distance after a left join generally means no usable source matched; distinguish this from a distance that exceeds a search limit.
- If using `max_distance`, unmatched results are censored beyond that search distance, not necessarily locations with no source anywhere.
- For large datasets, inspect GeoPandas/Shapely spatial-index support, filter by study area when appropriate, and avoid unnecessary geometry copies.

### Evaluate a threshold sweep

```python
thresholds_m = [250, 500, 1000, 2000]

wide = nearest_distance.copy()
for threshold in thresholds_m:
    wide[f"within_{threshold}m"] = (
        wide["distance_m"].notna()
        & (wide["distance_m"] <= threshold)
    )

summary = pd.DataFrame(
    {
        "threshold_m": thresholds_m,
        "targets_within": [
            int(wide[f"within_{t}m"].sum()) for t in thresholds_m
        ],
        "target_count": [len(wide)] * len(thresholds_m),
    }
)
summary["percent_within"] = (
    100 * summary["targets_within"] / summary["target_count"]
)
```

Use the eligible target population as the denominator. If some targets have missing geometry or otherwise cannot be assessed, report that separately rather than silently counting them as “not near.”

### Compare two threshold classifications

```python
def classification_metrics(a, b):
    """Compare two Boolean classifications with aligned target rows."""
    a = pd.Series(a, dtype=bool)
    b = pd.Series(b, dtype=bool)

    if len(a) != len(b):
        raise ValueError("Classifications must have equal length.")

    intersection = int((a & b).sum())
    union = int((a | b).sum())
    jaccard = intersection / union if union else 1.0

    return {
        "agreement_rate": float((a == b).mean()),
        "jaccard": jaccard,
        "added_in_b": int((~a & b).sum()),
        "removed_in_b": int((a & ~b).sum()),
    }
```

Before comparing classifications, align records by stable target identifiers. Equal row counts do not guarantee that rows represent the same targets.

### Count multiple sources within a threshold

Nearest distance answers whether **any** source is within the threshold. It does not count all nearby sources. If the question requires counts, use an appropriate spatial join or spatial-index query for all source–target pairs within the threshold. Confirm that:

- The predicate is supported by the installed GeoPandas/Shapely versions.
- Duplicate source records are not unintentionally counted multiple times.
- Results are aggregated by stable target ID.
- The intended geometry-distance rule is being used.

For example, a `dwithin` spatial predicate may be available in current GeoPandas/Shapely combinations. Check the installed API and spatial-index support rather than assuming availability.

### Buffers

Buffers are useful when a polygon of influence is a required deliverable or when area overlap is the outcome. Use a projected CRS and a documented buffer resolution. For coverage classification alone, direct distance comparisons can avoid generating many buffer polygons.

When calculating buffered areas:

- Dissolve overlapping buffers if measuring total covered area.
- Avoid summing individual buffer areas when overlap should count once.
- Consider buffer approximation and geometry validity.
- Keep polygon overlay and area calculations in a suitable projected CRS.

### Raster distance

For a regular projected raster with square or rectangular cells, Euclidean distance transforms can be calculated with `scipy.ndimage.distance_transform_edt`, supplying cell spacing through its `sampling` argument. Verify that the input mask and transform convention are correct, that NoData is handled as intended, and that the resulting distances are in map units. For geographic rasters or complex geodesic requirements, a simple pixel-spacing distance transform is not sufficient.

---

## Assumptions to State

Document at least:

- Source and target definitions, identifiers, and data versions.
- Geometry interpretation, including centroid or boundary distance if relevant.
- Distance model and units.
- CRS used for planar operations and its suitability for the study region.
- Threshold values and whether equality is included.
- Treatment of overlapping features, ties, missing geometries, and unmatched targets.
- Network or cost-surface assumptions, if applicable.
- Positional-uncertainty model, if simulated.
- Aggregation and denominator rules.
- Raster resolution, alignment, and NoData policy, if applicable.

Avoid implying that a result is more accurate than its input data. If positional uncertainty is comparable to a threshold, present the classification as uncertain or test an uncertainty model.

---

## Common Errors and How to Avoid Them

| Error | Why it matters | Prevention |
|---|---|---|
| Measuring distances in a geographic CRS | Coordinate units are angular, not linear; results may be invalid for planar thresholds. | Reproject to a suitable local or regional projected CRS, or use an appropriate geodesic method. |
| Assuming all projected CRSs use metres | Some projected CRSs use feet or other units. | Inspect CRS units and label output fields accurately. |
| Using an unsuitable projection over a large area | Distortion can change distances and classifications. | Evaluate projection suitability or use geodesic/network methods. |
| Treating centroid distance as feature distance | Centroids may not represent access to or distance from large features. | Match the geometry definition to the question and document it. |
| Treating Euclidean distance as travel distance | Barriers and routes are ignored. | Use network or cost distance when movement is constrained. |
| Counting only nearest sources when all nearby sources are needed | Nearest distance cannot provide the number of sources within a threshold. | Generate all qualifying pairs and aggregate them. |
| Ignoring nearest-distance ties | A join can return multiple equally near sources. | Define whether ties are retained, selected deterministically, or summarized. |
| Treating a limited search as a complete search | No match within `max_distance` does not mean no source exists. | Label these cases as beyond the search limit or rerun without it. |
| Using overlapping buffer areas as if they were disjoint | Summed areas may double-count coverage. | Dissolve buffers or use an appropriate overlay/union. |
| Comparing rows without aligning IDs | Scenario comparisons can pair different targets. | Join or reindex by stable identifiers before comparison. |
| Changing multiple assumptions at once without labeling scenarios | The cause of a result change becomes unclear. | Use explicit scenario names and structured parameter tables. |
| Treating arbitrary coordinate jitter as positional uncertainty | Simulations may not represent real data error. | Use a defensible error model and preserve spatial constraints. |
| Failing to report the denominator | Percentages can be misleading or irreproducible. | Report assessed targets and exclusions alongside the percentage. |

---

## Expected Outputs

A useful analysis should produce:

1. **A distance result** for each eligible target, with units and method recorded.
2. **A threshold summary table** with counts, percentages, or other relevant outcomes.
3. **A scenario comparison table** when non-threshold assumptions are varied.
4. **A target-level change layer or table** identifying classifications that change.
5. **Maps** of distance, proximity class, or disagreement where spatial patterns matter.
6. **A reproducibility record** containing input versions, CRS, parameters, software versions where relevant, and exclusion rules.
7. **A concise interpretation** describing stable findings, sensitive findings, and limitations.

A threshold curve should generally be non-decreasing when it represents the number or proportion of targets within increasing distances of the same source set using the same distance measure. A violation often indicates a data alignment, aggregation, or implementation issue.

---

## Verification and Quality Checks

### Data and geometry checks

- Confirm CRS is defined for every input and both layers are transformed to the intended analysis CRS.
- Check for empty, missing, invalid, or unexpected geometry types.
- Confirm target IDs are unique or that duplicate-ID handling is intentional.
- Report how many targets were eligible, excluded, or left unmatched.

### Distance checks

- Confirm distances are non-negative and in expected units.
- Inspect a small sample manually or calculate known test distances.
- Check that targets coincident with or overlapping a source have distance zero under the chosen geometry rule.
- Check several nearest-source identities and distances against a map or independent calculation.
- If using a search limit, verify that unmatched records are interpreted as beyond that limit rather than as infinite distance.

### Threshold and summary checks

- Confirm threshold classifications use the stated inclusive or exclusive comparison.
- Confirm counts do not exceed the eligible target count.
- Confirm percentages use the intended denominator.
- For fixed data and a fixed distance metric, confirm coverage counts are non-decreasing as thresholds increase.
- Confirm that the threshold sweep includes meaningful values around decision boundaries, not just convenient round numbers.

### Scenario and spatial checks

- Align target records by stable ID before comparing scenarios.
- Check that set-based metrics handle empty sets explicitly.
- Map changed classifications and inspect whether changes follow plausible spatial patterns.
- For network analysis, inspect disconnected components, snapping distances, and representative routes.
- For raster analysis, inspect cell size, alignment, NoData regions, and edge effects.
- If simulation is used, check convergence by comparing results across increasing simulation counts and report Monte Carlo uncertainty.

### Minimal synthetic test

Before running a large analysis, test the implementation with a few known geometries. For example, use points at known distances from a source point and verify that:

- The calculated distances match the expected values in the analysis CRS.
- A point exactly at the threshold is classified according to the documented rule.
- Increasing the threshold does not remove previously included points.
- An empty or unmatched case is handled as intended.

A passing software test verifies the calculation logic, not the quality or accuracy of the input data.

---

## Decision Guide

- **Question is “within X straight-line units?”** Use projected planar distance or a suitable geodesic method.
- **Question is “how many targets are near at different cutoffs?”** Compute distances once, then run a threshold sweep.
- **Question is “how many sources are nearby?”** Generate all source–target pairs within the threshold; nearest distance alone is insufficient.
- **Question is about route access or travel time?** Use a network or cost-distance model and test its routing assumptions.
- **Question concerns a zone of influence or covered land area?** Use buffers and appropriate dissolves/overlays.
- **Question is about location error?** Use a documented positional-uncertainty model and repeated simulations.
- **Question depends on many interacting assumptions?** Use structured scenarios or formal global sensitivity analysis, and state the model and parameter ranges.

The analysis is complete only when the proximity definition, sensitivity dimensions, outcome measures, assumptions, and verification results are clear enough for another analyst to reproduce and interpret.