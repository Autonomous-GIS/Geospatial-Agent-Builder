# Python transportation thematic mapping

## Purpose and assumptions

Use this skill to turn transportation observations into maps that answer a stated descriptive question, using Python GIS tools. It covers multimodal point, line/network, polygon, flow, tabular, and time-indexed data; it does not assume a particular transport mode, country, schema, CRS, audience, or output. Treat code below as adaptable examples: replace placeholder field names, units, and paths after inspecting actual data. Check installed package versions and formats before relying on an API or optional dependency.

A map is a model of a measurement, not just a rendering. State the observation unit (event, stop, route, segment, OD pair, zone, or time period), geography, period, numerator/denominator, exclusions, and intended comparison. A mapped association or count is not causal evidence. Geometry alone does not establish network connectivity, travel path, service quality, exposure, or accessibility.

## GIScience-first transportation reasoning

**Treat transportation observations as evidence about movement and access within a real geographic system, not just line, point, and polygon graphics.** Before drawing or fixing a thematic map, identify the process and the decision it must inform. A correctly rendered map can still be geographically wrong when it ignores network connectivity, trip opportunity, measurement support, spatial heterogeneity, or scale.

Use this decision sequence for any transport mapping task:

1. **Name the transportation phenomenon.** Distinguish traveler demand, completed trips, vehicle/passenger flow, speed, travel time, collision occurrence, service availability, and modeled routes. State whether the geometry is an observed path, a coded network segment, a stop, a reporting location, a centroid, or only an origin–destination connection.
2. **Specify geographic and temporal support.** Identify the service network, direction, modes, area, time of day/season and sampling interval. Check changes in network topology, road classification, turn/access restrictions, transfer options, and physical barriers if relevant. An OD desire line is not a route; a road centerline is not proof of reachability.
3. **Separate the measured quantity from exposure and opportunity.** For comparing places ask whether population, trips, vehicle-kilometers, pedestrian activity, service-hours, or network length is the meaningful denominator. Totals and rates answer different questions; choose the one matching the planning or scientific objective.
4. **Consider geographic competing explanations.** A concentration near an interchange, city center, station, border, or corridor might result from true demand, a larger exposed population, reporting practices, an administrative cut, snapping/geocoding, or geographic scale. List plausible alternatives before declaring a hotspot or deciding to revise symbology.
5. **Choose the map as a scientific representation.** Use stops/points for station-level observations, network segments for segment attributes, flows for directed OD, and defensibly normalized areas for area comparisons. Select classification and projection for the geography and question, then inspect distributions and compare geographic patterns with raw/alternative views.
6. **Interpret with restrictions.** Report the mode, unit, network/route assumptions, period, denominator, geography and uncertainty. Neither darker colors nor larger counts alone establish safety risk, accessibility, behavior, or causality.

**Minimum decision record:** substantive transport question; observed/modelled unit and its geographic meaning; period/mode/network; spatial support; numerator and denominator if relevant; alternative explanations checked; reason for representation and classification; limits of interpretation. Keep this concise but explicit in the agent's final deliverable.

## 1. Choose the map from the question

| Data and question | Good starting form | Main caution |
|---|---|---|
| Counts at stops, stations, collisions, terminals, or other locations | Proportional symbols or carefully aggregated bins/hexes | Overlap and dense urban clusters hide points; symbol area, not radius, should represent magnitude if proportional. |
| Comparable area-level rate/index | Choropleth | Use an appropriate denominator; area totals can mostly reflect population, unit size, or opportunity. Small areas and small denominators can produce unstable rates. |
| Segment-level volume, speed, condition, service, or event measure | Thematic network/line map | Preserve segment as the unit. Avoid implying routes are connected or traversable unless topology supports it. Widths can obscure nearby segments. |
| Directional OD volume or movement | Flow lines, desire lines, or OD matrix/cartogram | Requires meaningful origins, destinations, direction, and period. Straight lines are not actual paths or routes. Suppress or aggregate sensitive flows. |
| Change by period, mode, or scenario | Consistent small multiples, or an interactive time view | Hold extent, units, class breaks, and color normalization fixed for comparisons. Do not compare independently classified maps as if the colors meant the same values. |
| Categorical facility type/status | Distinct symbols/hues, not an ordered numeric ramp | Too many categories and color-only distinctions impair interpretation. |

Match the geometry unit to the variable's unit. An incident point, road segment, route, stop, census area, service area, and OD pair are not interchangeable units. For area maps, remember the modifiable areal unit problem: changing boundaries or aggregation can change apparent patterns. Do not infer individual behavior from area-level values.

## 2. Audit and prepare data before styling

Start with an inventory: files/layers and source dates; row counts and unique IDs; geometry types; CRS; field names/types; units and time zones; missing, zero, suppressed, duplicate and out-of-range values; coverage gaps; and join-key quality. Confirm that numerator and denominator refer to compatible populations, geography, direction, and time periods. Record decisions rather than silently deleting or filling records.

Common Python stack: GeoPandas for vector IO/operations, pandas/NumPy for tables, Shapely for geometry, PyProj for CRS, Matplotlib for static figures, optionally mapclassify for choropleth schemes, and Folium/GeoPandas `explore` for interactive inspection. Use network-specific libraries only when topology/network analysis is actually needed; a line map alone is not a network analysis.

```python
import geopandas as gpd
import pandas as pd

areas = gpd.read_file("areas.gpkg", layer="zones")
obs = gpd.read_file("observations.gpkg", layer="events")
print(areas.shape, areas.crs, areas.geometry.geom_type.value_counts(dropna=False))
print(obs.shape, obs.crs, obs.geometry.geom_type.value_counts(dropna=False))
print(areas.columns.tolist(), obs.columns.tolist())
print("area IDs unique:", areas["zone_id"].is_unique)
print("invalid/empty:", (~areas.geometry.is_valid).sum(), areas.geometry.is_empty.sum())
```

**CRS is consequential.** Check `.crs`; never guess from coordinate magnitudes alone. If known coordinates lack metadata, `set_crs(...)` declares how to interpret those unchanged coordinates. `to_crs(...)` transforms coordinates. Use a suitable projected CRS with appropriate units for distance, area, buffers, snapping, or length-based calculations; choose for the actual region and accuracy need, not by habit. Geographic longitude/latitude degrees are not meters. Reproject all participating layers consistently before planar spatial operations. GeoPandas geometric operations are planar; Z is not used in those operations. For global, polar, or multi-zone work, assess projection distortion explicitly.

Inspect invalid, empty, null and multipart geometries before operations. Repair only with an explained policy, and compare geometry/feature counts before and after. Preserve stable IDs when exploding, dissolving, clipping, or overlaying. A spatial operation may create, split, remove, or duplicate records; do not assume one output row per input row.

### Spatial assignment and aggregation

Use an attribute join on verified unique keys when a stable geographic identifier exists; validate expected join cardinality and unmatched rows. Use a spatial join only when assignment is genuinely spatial. Decide the predicate: for example, `within` excludes point-on-boundary cases, while `intersects` can match such a point to multiple adjacent polygons. Overlapping polygons can also create multiple matches. Select the policy from the meaning of the data, not convenience.

Illustrative point-to-zone aggregation (field names are placeholders):

```python
# Make CRS match before sjoin. Choose predicate based on boundary policy.
assigned = gpd.sjoin(
    obs[["event_id", "value", "geometry"]],
    areas[["zone_id", "geometry"]],
    how="left", predicate="within",
)
print("events:", len(obs), "assigned rows:", assigned["zone_id"].notna().sum())
print("unmatched:", assigned["zone_id"].isna().sum())
print("multiply assigned event IDs:", assigned["event_id"].value_counts().gt(1).sum())

# Aggregate only after resolving whether multiple matches are legitimate.
summary = assigned.dropna(subset=["zone_id"]).groupby("zone_id").agg(
    events=("event_id", "nunique"), value_sum=("value", "sum")
)
map_data = areas.merge(summary, on="zone_id", how="left", validate="one_to_one")
```

Do not automatically convert missing aggregates to zero. A zero means the location was covered and observed to have none; null may mean no data, failed assignment, suppressed values, or incomplete coverage. Fill with zero only when the data contract confirms complete coverage and the variable semantics support it. For lines crossing areas, a simple `intersects` join may assign the entire segment to multiple zones and inflate totals. If allocating by distance, split/overlay in an appropriate CRS and use an explicit allocation assumption (length-weighted, address/intersection based, etc.); compare allocated totals to source totals. For network assignment, use snap distance thresholds and inspect unmatched, ambiguous, and off-network points.

## 3. Define the measure, then decide whether to normalize

Raw totals answer “how much in total?” and can be the right measure for resource allocation or workload. Rates answer a different question. Normalize only when the comparison calls for intensity relative to an appropriate exposure/opportunity. Possible denominators include people, trips, passenger-km, vehicle-km, service-hours, network length, or land area; each produces a different meaning and can reorder places. Name the rate and its units explicitly, e.g. events per 10,000 trips, and align numerator/denominator period and geography.

```python
# Example only: choose scale and denominator from the measure definition.
scale = 10_000
valid = map_data["trips"].notna() & map_data["events"].notna() & map_data["trips"].gt(0)
map_data["events_per_10k_trips"] = pd.NA
map_data.loc[valid, "events_per_10k_trips"] = (
    scale * map_data.loc[valid, "events"] / map_data.loc[valid, "trips"]
)
```

Keep zeros, missing/suppressed values, and nonpositive denominators distinguishable. Investigate tiny denominators and sparse counts rather than ranking noisy ratios as facts; use an appropriate statistical model or stabilized estimator when making inferential/safety claims. A descriptive map cannot establish cause or risk. In particular, a crash rate alone is not a safety diagnosis; exposure relationships and expected crash frequency may require specialized safety-performance methods and domain review.
For a small dependency-free safe-division helper, see [`rate_utils.py`](rate_utils.py). `safe_rate(numerator, denominator, scale)` returns an ordered list with `None` for missing/non-numeric/non-finite values or nonpositive denominators; it rejects unequal input lengths or invalid scale. Example: `map_data["events_per_10k_trips"] = safe_rate(map_data["events"], map_data["trips"], 10_000)`. The helper enforces arithmetic safeguards only; it cannot determine whether the chosen denominator is substantively appropriate or whether sparse rates are statistically reliable. Its checks in this build are self-authored, not independent validation.

### Diagnose transport map patterns before changing their appearance

If an unexpected gap, cluster, extreme rate, or corridor dominates the display, **investigate the geographic mechanism before editing the color scale**. Look at source records and locations; whether the underlying network is connected and directionally traversable; whether observations were assigned to segments or zones uniquely; spatial variability in traffic/service/exposure; whether time or mode definitions are mixed; and whether administrative borders truncate demand or routes. A high collision *count* at a busy junction and a high exposure-adjusted *rate* on a low-volume road are different scientific findings. Compare a second defensible denominator, spatial unit, time interval or map representation when the answer depends on that choice; do not select whichever makes the most striking map.

Follow geographic interpretation with cartographic design: inspect value distribution, zero and missing cases, small-area visibility, perceptual ordering and class-break artifacts. If a palette or class interval masks an extreme, change the encoding transparently, not the original data. If an apparent hotspot vanishes when changing legitimate support or classification, report scale/classification sensitivity instead of treating it as a cosmetic defect.

## 4. Classification, color, symbols and layout

First determine whether the audience needs exact values, relative rank, common thresholds, or distribution structure. Continuous color mapping preserves gradation; quantiles emphasize rank/equal-count groups; equal intervals give fixed numeric spans; natural-breaks methods fit within-dataset clusters; policy/engineering thresholds should be used when they are substantively defined. None is universally best. Inspect values and bin populations before accepting a default. Classification schemes can emphasize different patterns; data-derived breaks are not suitable for comparisons across maps unless the breaks are held fixed.

Use a sequential, perceptually ordered ramp for increasing magnitude; a diverging ramp only when a meaningful midpoint (often zero or a target) separates two directions; qualitative colors for unordered categories. Prefer clear lightness progression, adequate contrast, and redundant cues (labels, line style or symbols) where feasible. Reserve a visible style for no-data/suppressed areas and distinguish it from zero; ensure the legend explains that style (a continuous colorbar alone may not show missing-data categories). Avoid rainbow ramps, unexplained class counts, overlapping symbols, and basemaps that compete with the data. For transportation lines, use a clear hierarchy and restrained widths; consider filtering to relevant classes or showing inset/detail views rather than covering the map in dense linework.

For comparative maps, fix class boundaries, normalization, extent, and other design choices. GeoPandas continuous color defaults stretch the observed minimum-to-maximum, which can exaggerate variation or change meaning between panels; set a common, meaningful `vmin`/`vmax` (or fixed class breaks) for comparisons, and inspect degenerate/single-value ranges. Legends must explain what color/size/width means, with readable units and break values. State the observation period, source/date, geography and important caveats in map furniture or accompanying notes. A north arrow/scale bar is useful only when appropriate to the map/projection and audience; do not add decorative elements that obscure the message.

## 5. Implementation patterns and output

Use explicit parameters rather than hidden defaults. For a static GeoPandas/Matplotlib figure, make the base layer and order explicit, use a missing-value style, set the legend label, title, aspect/extent, figure size and output DPI. GeoPandas choropleth `scheme=` uses the optional `mapclassify` package; check installation/version or use explicit breaks/continuous normalization instead. For interactive web maps, verify the chosen renderer's CRS expectations and avoid exposing sensitive records or overloading the browser with raw geometry.

```python
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

fig, ax = plt.subplots(figsize=(10, 8))
map_data.plot(
    ax=ax, column="events_per_10k_trips", cmap="viridis", legend=True,
    vmin=0, vmax=50,  # illustrative only: set to meaningful/common limits
    missing_kwds={"color": "lightgrey"},
    legend_kwds={"label": "Events per 10,000 trips"},
)
areas.boundary.plot(ax=ax, color="#777777", linewidth=0.35, zorder=3)
ax.set_axis_off()
ax.set_title("Example measure by zone — period and geography")
fig.legend(handles=[Patch(facecolor="lightgrey", label="No data")],
           loc="lower left", bbox_to_anchor=(0.08, 0.02), frameon=False)
fig.subplots_adjust(bottom=0.18)
fig.savefig("transport_map.png", dpi=300, bbox_inches="tight")
```

This is a starting snippet, not a finished design: the numeric limits are examples, not defaults to reuse; choose them from the measure and comparison context. Adjust the separate no-data key and layer order so neither masks map details; ensure `map_data` has the stated column and missing-value behavior; add attribution/source and a scale element only if appropriate. For categorical fixed thresholds, construct bins explicitly and label them with precise intervals; do not rely on default labels if they hide units or endpoint semantics.

Write analytical outputs as well as an image when future audit/reuse matters. Use a format that preserves the required geometry, CRS, field types, and metadata (for example GeoPackage or GeoParquet where supported; Shapefile has format limitations). Specify the output layer/driver and test the target engine rather than assuming defaults. Keep the prepared data, class breaks, code, environment/dependency versions, data source citations, and choices such as join predicate and no-data treatment with the deliverable.

## 6. Verify the result (not just that code ran)

Before accepting a result:

1. **Data and measure:** reconcile row counts and IDs; validate key uniqueness and join cardinality; check types, units, periods, nulls, zeros, duplicate observations, geometry validity and extent. Recompute a sample of derived measures independently.
2. **Spatial correctness:** confirm CRS metadata and transformations; spot-check known locations and boundary cases; count unmatched and multiply matched features; ensure aggregation is not inflating totals. Test that split/weighted allocations conserve totals within the declared rounding/method policy.
3. **Statistical/cartographic correctness:** inspect min/max, outliers, denominator edge cases, class breaks and counts per class. Check legend labels/units/no-data and that fixed-break comparisons use the same scale. Test readability at final print/display size and, where possible, grayscale/color-vision accessibility.
4. **Output integrity:** reopen vector deliverables and check layer, CRS, geometry types, feature counts, schema and representative attributes. Open the exported image or interactive map and visually inspect it; confirm it is not clipped, blank, misprojected, unreadable, or missing a legend. Verify paths, file size and reproducible rerun in the target environment.
5. **Interpretation:** confirm the map answers the stated question, represents the correct unit and period, and does not imply more than the data supports. Document known coverage limitations and unresolved assumptions rather than hiding them.

## Geographic interpretation and recovery gate

Before sign-off, ask: **Would the result mean the same thing to a transportation geographer looking at this network, place and time?** For a transit desert, check service schedules, walk access and modal alternatives before assuming map emptiness means no mobility. For a crash cluster, check exposure and geocoding location type before assigning excess danger. For an anomalous segment, check route direction, geometry and measured period before changing display thresholds. For a boundary discontinuity, check missing cross-border trips, stops and links; distinguish an administrative artifact from a genuine service break. For an implausible OD line, check whether the map depicts connectivity, desire, or actual observed routes.

Document one or more tested explanations when the map contains a prominent or surprising finding, or state what evidence was unavailable. Preserve independent numeric checks, visual inspection, and source lineage as necessary but insufficient conditions for scientific validity.

## Geographic interpretation standard

For any mapped transportation difference, determine whether it reflects a real network, travel or service process, the number of exposed trips/people, observational coverage, or the choice of geographic units and map encoding. Review topology, mode, direction, period, numerator/denominator and cross-boundary links before declaring a hotspot or service gap. Compare raw records with the mapped aggregate and inspect meaningful sensitivity to classification and spatial support. Report what the evidence cannot establish; a reliable rendering alone does not establish accessibility, safety risk or cause. The applicable method and software references below support particular implementation choices, not every geographic interpretation.

## Common failures to catch

- `set_crs` used as if it transformed coordinates; guessed CRS or metric operations in degrees.
- `intersects`/nearest joins produce multiple assignments, or `within` leaves boundary observations unassigned; no audit of join counts.
- Segment/polygon intersections duplicate whole counts; unmatched records disappear in an inner join.
- Missing values filled as zero; exposure, denominator or time period mismatched; rates with zero or tiny denominators treated as stable rankings.
- Raw counts labeled “risk,” “rate,” “demand,” or “accessibility” without a defensible definition; crash rates treated as causal safety evidence.
- Independently classified maps compared by color despite different breaks; no-data shown as the lowest class; an outlier hides nearly all variation.
- Too many point/line symbols, unreadable legends, arbitrary colors, noisy basemaps, or a map that looks good only at an oversized preview.
- Export silently omits fields, CRS, layer, precision, or style; package/driver mismatch; final file never reopened.

## Evidence and scope

The package's recorded evidence links support the CRS, spatial join, choropleth classification, color-encoding, transportation crash-rate caution, and vector export guidance. These references are official GeoPandas/Matplotlib documentation and an FHWA-sponsored safety case study; they are not a substitute for mode-specific standards. No user dataset, target environment, independent evaluation set, or final rendered map was supplied or visually evaluated in this build. Treat examples as adaptable patterns and verify behavior against the installed versions and actual data.

## Decision rules and supporting evidence

### choose-map-form-from-question

When: Before plotting, identify the entity, measured variable, time interval, intended comparison, and whether the task is descriptive or inferential.

Action: Choose a map suited to the data: choropleth for a meaningful area-level rate/index; proportional symbols for counts at point locations; line/network map for segment attributes or service; origin-destination lines/flow maps only when endpoints and direction are meaningful; small multiples or time controls for temporal differences. Do not make polygon totals look like rates. Keep network segment measures attached to their segment unit unless explicitly aggregated.

Limits: Map form cannot repair biased/incomplete coverage, MAUP, ecological inference, privacy, or weak measure validity. Do not infer travel paths, demand or network connectivity from linework alone.

Check: Check that the map's geometric unit matches the variable's observation unit and that the title/legend state the quantity, unit, timeframe, and aggregation level. Reconcile totals or a sample of plotted values to source data.

Sources: [Choropleth maps — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/choropleth.html)

### crs-and-joins

When: Whenever spatial layers come from different files or any coordinate, area, distance, buffering, spatial join, or network assignment is required.

Action: Inspect CRS rather than guessing. Use set_crs only to declare the known CRS of coordinates lacking metadata; use to_crs to transform coordinates. Reproject to a suitable local projected CRS for metric operations, and ensure both inputs share CRS before spatial operations. Select and state the spatial predicate/nearest assignment rule; preserve unmatched records and inspect multi-match cases before summing.

Limits: Projection choice is geographic-extent and task-dependent; UTM estimate is not universally suitable. GeoPandas/GEOS geometric operations are planar and ignore Z. Boundary points, multipart features, overlapping polygons and nearest ties require explicit domain policy; don't dissolve/repair geometries without preserving provenance.

Check: Assert the expected CRS and coordinates before/after transformation; ensure inputs align. Check geometry validity/empties, feature counts, unmatched and duplicate join keys, multi-matches, boundary edge cases, and a few independently known locations. For area/distance results check projected units and plausible ranges.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### normalize-with-defensible-denominator

When: When comparisons between areas/segments with differing population, size, exposure, operating period, or opportunity are intended; especially when mapped raw totals appear to rank intensity.

Action: First decide whether totals answer the question or whether a rate/index is justified. Define numerator and a denominator that represents relevant exposure/opportunity over the same geography and period (e.g., per vehicle-distance for segment crash rates only when suitable traffic volume and length are available); report units. Keep numerator, denominator, and missingness visible. Treat zero/small denominators and sparse events explicitly; consider stabilized estimates/model-based measures when making safety or inferential claims, not raw ratio rankings.

Limits: No universal denominator: residents, area, network length, trips, passenger-km, service-hours, and vehicle-km answer different questions and can change rankings. A map of a ratio does not establish causal risk. FHWA describes crash rates as problematic alone for identifying safety deficiencies and discusses SPF/LOSS approaches; do not generalize a simple rate into safety diagnosis.

Check: Recalculate a sample and totals from raw numerator/denominator; compare numerator and denominator coverage/period; identify nonpositive and small denominators, missing values, suppressed counts, and extreme ratios. Explicitly state measure and limitations in legend/title or notes.

Sources: [INTERTEAM TECHNICAL MEMO](https://rosap.ntl.bts.gov/view/dot/50435/dot_50435_DS1.pdf)

### classify-and-encode-honestly

When: When numeric or categorical values are converted into color, symbol size, line width, or labels, especially for choropleths and maps intended for comparison.

Action: Choose classification consistent with analytical intent: continuous scale for precise gradients; quantiles for rank/equal-count emphasis; equal interval for fixed-value steps; natural-breaks/Jenks for within-dataset structure; fixed policy thresholds for meaningful benchmarks. Use same fixed breaks and normalization across maps compared in space/time. Use sequential perceptually ordered colors for ordered magnitudes, diverging only around meaningful midpoint, qualitative hues for unordered classes. Use size/width scaling transparently (often area, not radius, should track count for proportional symbols); reserve distinct styling for missing/no data, zeros, and suppressed values. Explicitly show units, break values and method.

Limits: No scheme is intrinsically correct; quantiles can create narrow/unequal value ranges, equal intervals can yield empty bins under skew, and natural breaks are data-dependent and unsuitable for direct comparisons across different datasets unless breaks are fixed. Avoid arbitrary break counts, rainbow ramps, and color alone for categorical distinctions.

Check: Tabulate chosen breaks, counts per bin, min/max and extrema; confirm no valid value is silently omitted and missingness is distinct. Compare map using fixed breaks where appropriate, check legend semantics against units, test color contrast in grayscale/color-vision simulation when possible, and inspect at intended output scale.

Sources: [Choropleth maps — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/choropleth.html), [Choosing Colormaps in Matplotlib — Matplotlib 3.8.0.dev996+g17f81ef499 documentation](https://matplotlib.org/devdocs/users/explain/colors/colormaps.html), [Choosing Colormaps in Matplotlib — Matplotlib 3.8.0.dev996+g17f81ef499 documentation](https://matplotlib.org/devdocs/users/explain/colors/colormaps.html)

### reproducible-render-and-export

When: When producing a final map, spatial dataset, or workflow that another analyst must rerun, review, or deliver in a specified format.

Action: Use explicit input paths, field names, CRS, aggregation/classification settings, styling and output format; record library versions and data provenance. Test on a small subset before full-scale run. Save outputs deliberately (figure plus processed data where appropriate); reopen vector outputs with GeoPandas, confirm layer/driver, CRS, geometry/counts, key attributes, and schema. Visually inspect raster/vector map at intended size; include title, legend, units, time, source, scale/extent and caveats as appropriate. Avoid undocumented reliance on defaults.

Limits: GeoPandas IO is mediated by GDAL drivers and pyogrio/Fiona; supported behavior varies by format, engine and installed version. Render checks cannot establish scientific validity; visual checks require an actual rendered image. Do not imply reproducibility when raw source data or environment is inaccessible.

Check: Rerun the pipeline in the target environment; reopen exported data and inspect CRS/schema/counts/geometry, inspect output image pixels or an interactive map directly, and compare summary counts/totals/checksums or known-value spot checks with expectations.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.to_file.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.to_file.html), [Choropleth maps — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/choropleth.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No user-specific data, geography, mode, audience, CRS, dependency versions, or delivery specification were supplied; examples are general templates.
- Only the safe_rate helper received executable self-authored cases. No independently supplied reference suite or unseen-task comparison was available.
- A tiny synthetic GeoPandas spatial-join, choropleth-rendering, CRS-aware GeoPackage round-trip, and visual-output inspection were performed; this does not validate every library version, projection, data schema, map design, or substantive transportation measure.
- Transportation safety/rate guidance is narrowly supported by an FHWA-sponsored highway-safety case study; consult relevant standards and domain specialists for safety-critical, equity, privacy, regulatory, causal, or multimodal decisions.
