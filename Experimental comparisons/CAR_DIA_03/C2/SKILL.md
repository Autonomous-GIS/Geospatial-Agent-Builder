# Python GIS for overlapping point mapping

## Purpose and scope

Use this skill when a Python GIS agent must inspect, represent, and validate point features that overlap or crowd one another on a map. The goal is to show the information relevant to the map's question—not to force every feature into visible separation. It applies to static maps and scale-dependent/interactive displays using GeoPandas, Shapely, PyProj, Matplotlib, Contextily, Datashader or comparable tools. It assumes locations and attributes are already available as points or can be created from documented coordinates.

This is cartographic guidance, not a substitute for geocoding validation, spatial-statistical inference, privacy review, or a full data-engineering workflow. No single technique or point-count threshold works for every extent, data precision, output size and audience. If important metadata are missing, state what can and cannot be inferred and keep useful descriptive work bounded by those limitations.

## GIScience reasoning: diagnose what overlap means

**Point overlap is first a geographic observation problem, then a rendering problem.** Do not automatically separate symbols, remove duplicates, increase opacity, or produce a heatmap. Investigate why records share or nearly share space and whether the overlap itself is scientifically meaningful.

Follow this sequence:

1. **Define the geographic entity.** Is each row an independent event, a visit to the same facility, a sensor reading, a species sighting, a household, an address, or a geocoded regional centroid? Identify the relevant geography, observation period, collection method and positional accuracy.
2. **Diagnose repeated locations.** Distinguish identical events inserted twice, genuine repeated observations at one place, different observations intentionally assigned to a common address or institution, and artificial co-location caused by geocoding to parcel/tract centroids or privacy generalization. Compare identifiers, attributes, source protocol, time and coordinate precision before any grouping.
3. **State the geographic question.** Are we preserving exact sites, measuring event multiplicity, comparing locations and neighborhoods, seeing spatial concentration, or diagnosing observation coverage? A visible dot need not represent a person or an event; the title and legend must match the source record.
4. **Choose a spatially honest representation.** Preserve true coordinates and use a smaller mark or transparency when individual records matter; encode counts at exact locations when multiplicity is central; choose grids only when a declared cell support answers the question; choose KDE only for a justified spatial intensity construct; disclose jitter because it depicts fictional display coordinates.
5. **Test geographic alternatives.** Ask whether an apparently dense place follows actual population/activity, a service or transport node, a reporting institution, geographic selection bias, geocoding precision, or a chosen cell/bandwidth. Compare raw records and, when warranted, relevant denominator/effort data and multiple meaningful scales.
6. **State the limits.** A dark blot or zoom cluster is not a statistically significant cluster, localized risk, or causal process. Positional uncertainty, temporal heterogeneity and incomplete coverage may limit any geographic interpretation.

The output must document observation unit, geocoding/coordinate provenance, spatial and temporal support, decision about duplicate versus co-located records, and why the visual treatment matches the geographic claim.

## Start with the map question and data

Before choosing a symbol, answer: Does the viewer need each event's location, the amount of co-location, a broad pattern at a fixed scale, comparisons between categories/time periods, or an analytical estimate of spatial intensity? Identify the intended extent, output dimensions and viewing/print scale. A display that works at city-block zoom may become an illegible mass at regional extent.

Inspect the layer before plotting:

```python
print(points.shape, points.crs)
print(points.geometry.geom_type.value_counts(dropna=False))
print(points.geometry.isna().sum(), points.geometry.is_empty.sum())
print(points.total_bounds)                 # only interpretable in known CRS
print(points.drop(columns="geometry").isna().sum())
```

Check record count, geometry type, null/empty geometries, duplicate identifiers, coordinate ranges and plausible study-area bounds. Distinguish duplicate records from repeated coordinates: the former may be data errors, while the latter can be valid separate events at the same reported location. Do not remove repeated coordinates merely because they overlap. Check unusual points and representative locations against source documentation or independent known places. If tabular longitude/latitude are used, establish coordinate order explicitly (commonly x=longitude, y=latitude) and construct geometry consistently, e.g. `gpd.points_from_xy(df.longitude, df.latitude)`.

### CRS and units

A CRS tells software how coordinate numbers relate to places on Earth; it is not decorative metadata. `set_crs(...)` attaches/overrides CRS metadata without transforming coordinates, while `to_crs(...)` transforms coordinates from a known source CRS. Never use `set_crs` to make layers appear to line up. Establish a missing CRS from trustworthy provenance before assigning it. Coordinate ranges can reveal implausibility but rarely identify a unique CRS. If it remains unknown, say so, avoid distances/buffers and avoid claiming geographic alignment.

For map projection, use a projection appropriate to the region and purpose. Geographic longitude/latitude coordinates are angular degrees, not metres; do not use them for planar distance, fixed-width bins, or jitter distances. Use an appropriate local projected CRS for regional distance-based work. Web tiles through Contextily default to EPSG:3857; transform plotted features to 3857 or request tile warping to the map CRS. Web Mercator is a display compatibility choice, not a general measurement CRS. Check that an optional basemap does not obscure the data and include provider attribution/terms.

### Geographic diagnosis before symbol choice

Inspect a sample of raw points grouped by exact location and by source/period, and map positional quality where known. Check if the apparent pile-up is at a reporting center, at rounded coordinates, on an administrative centroid, or at a true repeated-event site. If available, compare population/exposure/observation effort before interpreting darker areas as excess occurrence. If no such metadata exist, label the pattern *recorded locations* and keep interpretation descriptive.

**Do not optimize visibility by breaking geography.** A deterministic jitter can reveal multiplicity but destroys display-level positional truth, a cluster marker changes unit with zoom, a fixed hex grid defines a new spatial support, and smoothing invents a continuous field estimate from discrete records. Decide among them by the measurement question, geographic accuracy and intended scale, not by which plot looks least crowded.

## Choosing an overlap representation

Select based on what must remain true in the picture. Methods can be combined (for example, a clustered overview plus a zoomed point detail), but explain the change in visual unit.

| Method | Prefer when | What it communicates / cautions |
|---|---|---|
| Direct point symbols | Point count is modest, points remain legible at target scale, or exact locations are central | One mark per record, though symbols can still occlude. Draw small/important points last or use a deliberate order, and avoid a thick outline. |
| Partial transparency (alpha) | The points should remain in place and moderate overplotting is the issue | Repeated overdraw often appears darker. The effect depends on alpha, color, draw order, background, marker size and output resolution; it is not a calibrated count scale. At extreme density it becomes a dark blot. |
| Count at exact coordinates | Many distinct records share exactly the same reported coordinates, and viewers need co-location counts | Group exact coordinates and display one symbol labelled/encoded by count, while retaining the original data separately. Do not round coordinates by convenience: rounding merges nearby locations and needs a justified precision/tolerance. |
| Jitter / symbol offset | Co-located points must be individually visible and displacement is acceptable, or locations are nominal/category positions | This deliberately moves display marks. State that positions are offset, use deterministic offsets/seed, retain a link to original coordinates, and never imply the displayed offset is a real location. Avoid for navigation, accurate measurement, sensitive locations, and analyses. |
| Fixed grid, hexbin, or pixel aggregation | The question is how many events fall in map cells/pixels at a stated resolution, especially for dense/large data | Aggregation is explicit and scale-dependent; the cell or pixel is the unit. Select a meaningful CRS and cell size. Report counts, not invented point locations. Make sure the extent includes all intended data. |
| Cluster markers | Interactive maps need an overview that resolves into individual features as users zoom | Cluster count/centroid is a display summary at current zoom and algorithm settings, not a statistically meaningful cluster or fixed-area count. Zoom thresholds and memberships can change. |
| Kernel density surface (KDE) | The map asks for smoothed spatial intensity, and the analyst can justify kernel, bandwidth, units and edge treatment | Produces a modeled smooth surface, not raw counts or a significance test. Bandwidth strongly changes pattern; use projected coordinates with meaningful distance units and explain normalization (events/area, weighted intensity, etc.). |
| Facets/small multiples | Category or time comparisons are more important than showing all observations together | Use consistent extent and comparable encodings across panels. Do not let different axes/scales imply differences that are only styling. |

Transparency is often the least disruptive first option for overlap. When a darkness-to-count interpretation is important, a count aggregation with an explicit legend is more auditable than alpha blending. Conversely, a grid can hide fine-scale structure; use it only when the cell-size question is acceptable. Datashader rasterizes to a regularly sampled array and display pixels; its aggregation choice and canvas extent/size define the product. For large data this avoids drawing every vector marker, but the raster image should not be described as preserving individual points.

## Python implementation patterns

### Simple GeoPandas / Matplotlib point map

```python
import geopandas as gpd
import matplotlib.pyplot as plt

# `points` must already have a verified CRS and Point geometries.
# Optional: choose a local projected CRS for the study region.
plot_gdf = points.to_crs("EPSG:XXXX")  # replace with a justified CRS, not a guess
fig, ax = plt.subplots(figsize=(9, 8), layout="constrained")
plot_gdf.plot(
    ax=ax, color="#1769aa", markersize=9, alpha=0.45,
    edgecolor="none", zorder=3,
)
ax.set_aspect("equal")
ax.set_title("Events (individual point records; transparency shows overdraw)")
ax.set_axis_off()
fig.savefig("points.png", dpi=200)
```

The placeholder CRS must be replaced. GeoPandas `markersize`/Matplotlib `scatter(s=...)` is a typographic area in points squared, not a map distance. Pick symbol size for the final export dimensions, not only an interactive notebook. For a numeric attribute, use an intentional normalization, colorbar/legend and missing-value treatment; for categories use a categorical legend. Avoid encoding many unrelated attributes with size, color and opacity simultaneously.

### Co-located-coordinate counts

For point records whose coordinates are exactly equal, group by coordinate values to summarize multiplicity without moving them:

```python
xy = points.geometry
coords = points.assign(_x=xy.x, _y=xy.y)
counts = coords.groupby(["_x", "_y"], dropna=False).size().rename("n").reset_index()
```

Use the grouped coordinates as a derived display layer, not as a replacement for source records. If coordinates are floating-point representations of nominally identical locations, equality may fail; only snap/round/group with an explicitly justified positional precision and report it. Preserve a stable record identifier or source group mapping when drill-down is needed. Check `counts["n"].sum() == len(points)` after excluding invalid rows consistently.

A dependency-free audit helper is included as [`overlap_utils.py`](overlap_utils.py). `summarize_exact_coordinate_overlaps([(x1, y1), ...])` returns valid/invalid record counts and exact-coordinate groups; `None` and non-finite coordinates are excluded and counted invalid. It never snaps nearby points, so use projected coordinates only if a chosen precision-based grouping has already been justified; do not confuse exact-coordinate reporting with proximity clustering. This helper was checked against self-authored duplicate, close-but-distinct, null, and empty-input fixtures; those checks are not independent validation of all geospatial workflows.

### Fixed bins / Matplotlib hexbin

For regular grids, project first and state the grid resolution in map units. `ax.hexbin(x, y, gridsize=..., mincnt=1)` gives a hexagonal count display; `gridsize` is tied to the plotted extent and output, so inspect actual cell footprint rather than treating it as a physical distance. For square bins or explicit cell bounds, use `numpy.histogram2d` or a GIS grid assignment; define half-open cell boundaries consistently and decide whether to include outer-edge points. Test that in-extent bin counts sum to the number of valid input points in the extent. Do not colorize an unweighted presence grid but call it counts.

### Contextily basemap (optional)

```python
import contextily as cx
plot_web = points.to_crs("EPSG:3857")
fig, ax = plt.subplots(figsize=(9, 8))
plot_web.plot(ax=ax, color="#d62728", markersize=8, alpha=0.65, zorder=2)
cx.add_basemap(ax, source=cx.providers.CartoDB.Positron, attribution=True)
ax.set_axis_off()
```

Check installed Contextily/API version and provider availability, attribution, terms and network access. A basemap is optional context; it does not validate input locations. For offline or restricted environments, omit it or use a licensed local raster.

### KDE / distance-based methods

Transform points to an appropriate projected CRS with units suited to the kernel bandwidth before using e.g. `scipy.stats.gaussian_kde` or GIS density tools. Select bandwidth based on analytical purpose and data scale, not visual convenience alone. A KDE value is not automatically events per square kilometre: it depends on weights, normalization and bandwidth. Assess sensitivity across plausible bandwidths, deal with study-area boundaries/edge effects, and state the units and interpretation. If the task only asks to make overlaps visible, KDE may be an unnecessary analytical transformation.

## Common failure modes

- **CRS assigned instead of transformed (or guessed).** Result: displaced features, absurd bounds, wrong scale. Verify provenance; use `to_crs` when source CRS is known.
- **Latitude/longitude treated as planar metres.** Result: invalid buffers, jitter, distance thresholds and bin sizes. Use an appropriate projected CRS for such operations.
- **CRS mismatch with tiles or context layers.** Result: blank/offset backgrounds. Match the plotting CRS or explicitly warp raster tiles; compare known control locations.
- **Opacity treated as exact counts.** Alpha compositing is nonlinear/appearance-dependent and saturation hides differences. Use aggregation with a scale and count legend if quantitative reading is required.
- **Jitter/rounding applied silently.** Result: fictional positions or merged nearby events. Preserve raw geometries and label the display transformation; choose precision based on data accuracy and purpose.
- **Bins/KDE hide parameter dependence.** Cell size, extent, pixel size and bandwidth change visible pattern. State parameters, use meaningful spatial units, inspect alternatives, and do not infer statistical significance from a smooth/dark patch.
- **Duplicates removed blindly.** Identical coordinates can represent real separate events. Investigate IDs, time and source semantics; distinguish duplicate rows from co-located records.
- **Markers overwhelm map or basemap.** Use small symbols, no/thin edges, suitable draw order, restrained contextual layers, or switch to raster/bin aggregation. Check final-size rendering.
- **Unbounded map extents or silent row loss.** Check plotted valid-row count, extent, filter logic and the number outside any map window/grid. Report exclusions.
- **Comparisons use inconsistent scales.** Use the same map extent, CRS and symbol/color normalization across panels if values are to be compared.

## GIScience diagnosis and recovery checks

When an export shows artificial concentrations, disappearance of sites, or abrupt empty regions, carry out a cause-first investigation: (a) compare raw record counts and unique IDs to coordinate groups, (b) inspect provider geocoding method and positional precision, (c) check study-window/boundary exclusions and sampling effort, (d) examine at least two appropriate viewing or analytical scales, and (e) assess whether the representation or the observations produced the apparent pattern.

- A pile-up caused by a single address/centroid is not automatically a spatial hotspot: preserve and label the shared geocode support, and report the geographic limitation.
- A gap caused by unavailable observations is not evidence of an absence of events: map available observation coverage or qualify the conclusion.
- A hotspot appearing only after arbitrary jitter, pixelization or bandwidth changes is display-dependent: show original observations and disclose sensitivity.
- A rate/risk interpretation requires relevant denominators and an appropriate design; do not convert raw density into risk by re-labeling a legend.

Recovery means correcting source interpretation or choosing a defensible display, **not** discarding valid events or manufacturing locations. Record the diagnosed issue, checks performed, resolution and unresolved uncertainty. Distinguish geographic causes of apparent concentration (real repeated activity, uneven sampling, institutional reporting, or generalized coordinates) from cartographic causes (overplotting, symbol size, grids and smoothing). Require the interpretation to match the geographic evidence, not merely the appearance of the export.

## Expected outcomes and verification

A correct workflow should make the actual visual unit explicit, keep the coordinate reference defensible, preserve an auditable relationship to original records, and make overlap legible at the intended output scale. It should not manufacture precise locations, counts, density or statistical claims.

Run both data checks and visual checks:

1. **Input audit:** report total records, valid Point geometries, null/empty/invalid counts, duplicate IDs, coordinate ranges, CRS and filtering/exclusion counts. Check whether repeated coordinates are records or errors.
2. **CRS check:** verify the source CRS independently, inspect the target CRS units and area of use, compare bounds before/after transformation and check a known location. For an invertible transformation, test a round trip within appropriate numeric tolerance.
3. **Conservation check:** for exact-coordinate grouping or bins, verify the sum of grouped/bin counts equals the number of eligible points (and document excluded/out-of-window points). For one-mark-per-record output, confirm the plotted data length matches valid records.
4. **Encoding check:** test a tiny fixture with two identical coordinates and one distinct coordinate. Exact grouping must produce counts 2 and 1; a count grid must place observations into the expected cell and conserve totals. Verify size, colorbar and legend encode the stated variables and units.
5. **Visual inspection:** render and inspect the actual exported image at delivery dimensions and at intended zoom. Look for clipping, unexpected empty margins, edge strokes obscuring tiny marks, saturation, illegible legends, displaced context and too-small symbols. Compare at another useful scale if the map is scale-dependent.
6. **Interpretation check:** ensure title, legend and caption say whether dots are records, symbols are grouped counts, pixels are counts, marks are jittered, clusters are zoom-dependent, or the surface is smoothed intensity. Include grid size/bandwidth/cluster parameters and relevant limitations. Do not claim significance/causation from visual clustering.
7. **Reproducibility:** record source data/version, CRS choices, filtering, transformation, symbol and aggregation parameters, plotting library versions, output size and tile source/attribution. Keep raw source geometries untouched or preserve a copy before display-specific operations.

## Assumptions and limits

This guidance assumes coordinate values and point meanings can be checked against source metadata, and that the agent can inspect or render a map. It does not prescribe a default CRS, cell size, opacity, marker size, KDE bandwidth, clustering algorithm or output style. Determine these from geography, positional precision, display scale, data semantics and user objective. If those are unknown, offer a transparent exploratory view and state the unresolved choices rather than presenting it as a definitive density analysis.

## Evidence status

Source-backed implementation details include GeoPandas CRS semantics, Matplotlib scatter alpha and marker-size units, Contextily's default Web Mercator tile CRS, and Datashader's pixel/grid rendering. The representation choices are conditional guidance, not a universal empirical ranking. No independent evaluation cases or comparative solver outcomes were available when this skill was built; verify the task-specific map and do not treat this skill itself as proof of correctness.

## Decision rules and supporting evidence

### crs_assign_vs_transform

When: A point layer has missing, doubtful, or incompatible CRS metadata before plotting or spatial analysis.

Action: Check source documentation and coordinate ranges against known locations. Use set_crs only to attach a verified CRS to unchanged coordinates; use to_crs to transform coordinates when the current CRS is known. If CRS cannot be established, disclose uncertainty and avoid metric operations or basemap alignment claims.

Limits: Coordinate ranges can reject implausible CRSs but do not uniquely identify a CRS; never assign a convenient CRS solely to make data overlay. Projection choice/distortion depends on extent and purpose.

Check: Compare CRS metadata, coordinate ranges and study area to an independent known location. For transformation, check target CRS, transformed bounds and representative transformed coordinates; test round-trip residuals within numerical tolerance.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### point_render_choice

When: Several records overlap or dense points obscure individual locations at the target output scale.

Action: Choose the least transformative technique that answers the question: direct marks for sparse point-level location; modest alpha and small symbols for retaining records while revealing repeated overdraw; display-coordinate jitter only for exact co-locations when disclosure of displacement is acceptable; deterministic bin/pixel counts or local clustering when summary at current scale is the goal. Compare at intended viewing extent and resolution.

Limits: Transparency darkening is compositing-dependent, not a calibrated count scale. Jitter changes plotted positions and is not suitable when exact location matters. Clusters/bins replace individual features at the selected scale and must be labeled as counts or groups.

Check: Confirm feature count or aggregate conservation, check that repeated exact coordinates produce expected visual evidence/counts, view final image at delivery size and zoom levels, and ensure legend/caption describes the chosen visual unit.

Sources: [18 Handling overlapping points | Fundamentals of Data Visualization](https://f0nzie.github.io/dataviz-wilke-2020/overlapping-points.html), [Matplotlib 3.11.1 documentation](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.scatter.html), [Grids — Datashader v0.19.1](https://datashader.org/user_guide/Grids.html)

### basemap_crs_alignment

When: Adding a Contextily web-tile basemap to a point layer plotted with GeoPandas/Matplotlib.

Action: Transform the plotted data to EPSG:3857 before plotting for the default tile behavior, or specify a valid destination CRS for Contextily tile warping. Add the basemap after plotting and preserve axis limits.

Limits: EPSG:3857 is not a general-purpose measurement CRS and distorts scale, especially far from equator; use a fit-for-purpose local projected CRS for distance/buffer/bin dimensions. Respect tile provider access, attribution and use terms.

Check: Check that data and basemap use the same map CRS, compare known control locations to the background and inspect extent/axis labels; verify attribution and provider terms.

Sources: [Reference Guide — contextily 1.7.2.dev1+gb372ac63c.d20260727 documentation](https://contextily.readthedocs.io/en/latest/reference.html)

### interpret_visual_density

When: A map uses darker transparency, point clusters, a binned raster, or a smoothed density surface to suggest concentrations.

Action: Describe exactly what visual encoding represents (individual marks, records per bin/pixel, cluster membership, or smoothed intensity) and its spatial support. Treat it as a descriptive display. To claim statistically significant clustering or explain a process, use a separately justified statistical design and null model; do not derive that claim from appearance alone.

Limits: The map cannot establish significance, causation, or true population density without appropriate data, exposure/denominator, sampling assumptions and statistical analysis. Smoothing parameters, pixel size, extent and rendering scale can change apparent pattern.

Check: Audit the caption and legend against the actual aggregation and data; state bin/pixel size, bandwidth or cluster parameters where applicable. Recompute aggregate totals or a known fixture and compare maps across defensible scales/parameters before describing a robust pattern.

Sources: [Grids — Datashader v0.19.1](https://datashader.org/user_guide/Grids.html), [18 Handling overlapping points | Fundamentals of Data Visualization](https://f0nzie.github.io/dataviz-wilke-2020/overlapping-points.html)

### symbol_scale_units

When: Encoding counts, values, or categories using Matplotlib scatter symbols for GeoPandas point coordinates.

Action: Pass explicit marker area `s` in points squared and a clear color/size legend; set linewidth and edgecolor deliberately for small marks. Do not pass a projected map distance directly as `s`. Use a perceptually legible size scale, and if count is encoded by symbol area, map value to area (not radius) and explain any nonlinear scaling.

Limits: Rendered symbols are screen/print units and do not represent geographic footprint unless a separate physical-size symbol method is intentionally used. Matplotlib defaults and edge strokes can obscure tiny markers.

Check: Inspect plot at intended export dimensions; test minimum and maximum value marker sizes, compare legend sizes to mapped values, and confirm unit meaning remains clear.

Sources: [Matplotlib 3.11.1 documentation](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.scatter.html), [Matplotlib 3.11.1 documentation](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.scatter.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable checks are self-authored controlled cases for exact-coordinate overlap summaries only; they do not test every GeoPandas, Matplotlib, Contextily, Datashader, KDE, CRS transformation, or visual rendering behavior.
- No independently supplied evaluation suite or observed comparison against a baseline was available; publication is not a claim of universal correctness or measured improvement.
- Method parameters such as CRS, grid size, transparency, KDE bandwidth, and clustering remain task- and scale-dependent; verify them against source metadata and intended map use.
