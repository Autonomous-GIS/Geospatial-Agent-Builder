# Python GIS population proximity estimation

## Capability and limits

Estimate population inside geometric distance bands around point, line, or polygon features, compare scenarios, and communicate what the numbers mean. Inputs may be census or administrative polygons with population attributes, gridded population counts/densities, or geocoded population points. The objective is a defensible estimate—not merely a GIS overlay.

A proximity estimate is conditional on the population source, spatial allocation, distance definition, and aggregation policy. It is not a count of known individuals, a measure of actual service use, or proof of causal exposure. If “near”/“accessible” is ambiguous, establish (or explicitly assume) the distance type, threshold and units, feature geometry, population date, boundary rule, and whether overlap is counted once or once per facility. Ask a focused question when the ambiguity changes the requested result materially; otherwise state a bounded default such as straight-line distance in a suitable local projected CRS.

## Geographic population and interaction before distance bands

A count of people "near" a feature depends on how **people occupy space and whether the studied phenomenon actually interacts through geometric distance**. Before choosing buffers or population overlays, identify what proximity is supposed to mean: environmental exposure, realistic service reachability, nearby residents for an outreach campaign, or population in a planning corridor.

1. **Define the process:** Euclidean separation is a defensible geometric description but not an automatic model of travel, sound, air pollution, water transport or hazard exposure. For processes constrained by roads, rivers, barriers, wind or terrain, select an appropriate network, transport or process model rather than rebranding a buffer.
2. **Define the population support:** Source polygon totals, modeled population grids, point addresses and sample estimates have different uncertainty. Area weighting assumes uniform residence inside the source polygon; large rural polygons, water bodies and uninhabited areas can make it implausible. Use a validated population surface or ancillary settlement information when available.
3. **Derive distance and aggregation semantics:** Choose thresholds from a study design, policy criterion or declared scenario, not a computational default. Decide whether overlapping catchments count unique individuals once, all potential facility exposures, or one nearest assignment. Study boundaries do not block access or exposure unless the process says so.
4. **Diagnose geographic patterns:** Extreme counts can reflect major population centers, an administrative edge, a misplaced point, nonresidential land in denominator, an unrealistic buffer, or a true concentration. Check plausible alternatives before interpreting the estimate.
5. **State inference limits:** Area-weighted residents "within" a buffer are modeled counts, not geocoded individuals. Geometric coverage is not realized use or observed exposure.

**Scientific decision record:** phenomenon, source population and support/vintage, process-based distance model, threshold, overlapping catchment policy, allocation and settlement assumptions, and expected spatial sensitivity.

## Choose a measure that matches the question

- **Straight-line proximity:** Buffer features by a stated radius and estimate residents in the resulting geometry. For point sites the buffer is circular; line or polygon buffers mean distance from the geometry boundary, not from a representative point. A polygon's interior can itself be a catchment if that is what the question means.
- **Network distance or travel time:** Use a suitable routable network and explicit travel mode, impedance, directionality, barriers, and access assumptions. A Euclidean buffer or nearest-neighbor join does not answer this question. Report network coverage gaps and graph assumptions.
- **Per-feature population:** Estimate for every facility independently. Overlapping catchments intentionally count the same residents at more than one facility; therefore, summing facility totals is not unique coverage.
- **Unique population covered:** Dissolve catchments or allocate population to their union before summing.
- **Nearest facility:** Assign each population location/unit to the nearest facility under the stated metric, with a deliberate tie policy. This differs from “within R of one or more facilities.” Keep ties or resolve them deterministically; never silently select one tied row.

Use explicit stable IDs for features and population units. Describe whether the boundary rule is inclusive (`intersects`/distance ≤ threshold) or a strict interior rule; spatial predicates and buffer approximations may differ exactly at boundaries.

## Select and interpret population data

Check source documentation and fields before calculating: count versus density; units and area denominator; reference year; source geography and coverage; CRS and resolution; adjustment or model; and NoData meaning. Distinguish zero population from missing/unmapped cells. WorldPop count products, for example, describe values as people per pixel and document model/vintage and NoData semantics—these properties are product-specific, not universal. A data grid's cell size is not a guarantee of person-level positional accuracy.

### Polygon counts

A census polygon count is a total over that polygon, not a uniform distribution of residents inside it. If no better sub-area surface exists, areal weighting estimates a partial-zone contribution as:

`estimated_people = polygon_population * area(polygon ∩ catchment) / area(polygon)`

This assumes uniform density within each source polygon. It is a transparent baseline, not a claim about actual residential locations; it may be poor for large, heterogeneous, water-rich, industrial, or sparsely inhabited polygons. Use the most detailed appropriate counts available. Where defensible ancillary data exist, a dasymetric method can allocate counts using settlement, residential land use, buildings, or other population-related weights; disclose the weights and their assumptions, and do not imply that a finer output grid guarantees greater accuracy. Avoid arbitrary centroid assignment near catchment boundaries: it assigns a whole polygon's count to a proxy point and can create sharp artifacts.

### Raster counts and densities

For **population-per-cell counts**, summing full pixel values for pixels whose centers fall in a catchment is a discrete approximation; “all touched” counts whole pixels and commonly overstates boundary contributions. Neither is fractional allocation. For partial pixels, weight each count by the fraction of cell area intersecting the catchment, an assumption that distributes residents uniformly within the cell. For **density per unit area**, integrate density over intersected cell area with consistent units; do not sum densities as if they were counts. Geographic-coordinate raster cells do not have a uniform ground area across latitude. Use an area-appropriate projection or geodesic cell/intersection areas when needed. Preserve masks/NoData separately from zero, and document partial-cell and edge handling.

For large rasters, process only windows intersecting each zone and use an appropriate fractional-coverage zonal method; inspect its count/density semantics and boundary convention. Rasterio provides raster access and masks, but rasterizing a polygon to a binary mask by itself does not perform fractional area allocation. Keep the raster's transform, pixel alignment, NoData mask, and CRS intact when masking/reprojecting; avoid resampling population counts without an explicit conservation-aware method.

The portable helper `area_weighting.py` implements only the arithmetic after intersection areas are known: `areal_weighted_count(population, intersection_area, source_area)`. It assumes area units are consistent and geometry/CRS/intersection correctness has already been established; it raises `ValueError` for non-finite/negative inputs, zero source area, or material intersection overshoot. Use it fail-fast in production, and keep the source-area uniformity assumption visible. Its companion `area_weighting_cases.json` contains self-authored arithmetic/boundary/invalid-input checks, not GIS overlay benchmarks.

## Distance and geometry discipline

GeoPandas and Shapely geometry measurements are planar: distances and buffer radii use coordinate units, and geographic longitude/latitude coordinates are not metres. Confirm each layer's declared CRS and units. `set_crs` assigns metadata; it does not transform coordinates. Use `to_crs` to transform. For local/regional analyses choose a projection suitable for the study area and distance/area objective, and check distortion over the extent; do not rely on Web Mercator for accurate measurement. For broad or global extents, consider geodesic methods or a fit-for-purpose tiled approach. Use distance thresholds in the output CRS units (convert explicitly).

Validate geometries and inspect empty, null, invalid, duplicate and out-of-coverage features before overlay. Repair only when justified and record what was changed; do not silently discard features or use a blanket `buffer(0)` fix. Keep vector and raster CRSs distinct as needed: transform vectors to the raster CRS for raster extraction, while calculating metric buffers in a suitable distance CRS. GeoPandas nearest joins may return multiple rows for equidistant features, including intersecting geometries; aggregate only after understanding this multiplicity.

## Practical Python patterns

Typical stack: GeoPandas + Shapely for vector operations; Rasterio plus NumPy for raster access/masks; optional exact/fractional zonal extraction or network-routing software when the question requires it. Confirm installed package versions and API behavior; do not assume a helper's defaults implement fractional weighting.

Areal-weighted polygon example (illustrative; requires aligned, valid data and a suitable projected CRS):

```python
import geopandas as gpd

pop = gpd.read_file("population.gpkg")  # one row per non-overlapping source polygon
sites = gpd.read_file("sites.gpkg")    # stable facility ID and point/line/polygon geometry
assert pop.crs is not None and sites.crs is not None

# For a local study; choose/confirm this projection is suitable and uses metres.
crs = pop.estimate_utm_crs()
pop = pop.to_crs(crs)
sites = sites.to_crs(crs)

pop["src_area"] = pop.geometry.area
zones = sites[["site_id", "geometry"]].copy()
zones["geometry"] = zones.geometry.buffer(1000)  # 1 km, only because CRS units are metres
parts = gpd.overlay(
    pop[["population", "src_area", "geometry"]], zones,
    how="intersection", keep_geom_type=False
)
parts["allocated"] = (
    parts["population"] * parts.geometry.area / parts["src_area"]
)
per_site = parts.groupby("site_id", as_index=False)["allocated"].sum()
```

This is an area-weighted estimate; it assumes uniform population within each polygon. `estimate_utm_crs()` is not a universal answer for broad or multi-zone studies, and the `1000` radius must match the projection's units. Ensure source polygons are not duplicated/overlapping and counts are valid nonnegative numbers. For unique coverage, dissolve the buffered zones and run the allocation once against that union, not by summing `per_site`. `overlay` can split geometries and duplicate source attributes; preserve IDs and verify results. If using raster population, do not substitute a binary mask into this polygon-count formula: select a cell-count or density integration method with the raster's documented semantics.

For nearest vector features, `GeoDataFrame.sjoin_nearest(..., distance_col=...)` is convenient after reprojection to appropriate linear units. Inspect duplicate/tied matches before aggregating. For Euclidean distance bands, a spatial index or `dwithin` join can avoid constructing buffers for simple point-to-point checks, but use a polygon buffer/overlay when zone geometry or area allocation is needed. Check API/version support for the chosen predicate.

### Geographic evidence and falsification tests

Check a catchment crossing an artificial administrative border, a large mostly uninhabited source polygon, overlapping facility buffers and a feature separated from residents by an actual barrier when applicable. Compare source population density/land-cover evidence against a uniformly area-weighted result; if these conflict materially, report uncertainty or use a supported alternative. A plausible numerical sum does not validate a population allocation. For pronounced gradients or apparent underserved populations, inspect border truncation, source census vintage, residential geography, metric/mode and missing grid cells before attributing the pattern to people or services.

## Expected results and verification

Return a result with stable feature ID, estimated population, units, population source and vintage, threshold and units, distance type/CRS, allocation approach, overlap/tie policy, and relevant coverage/NoData flags. Counts may be fractional under area weighting; round only for presentation and retain unrounded values for calculations. Keep missing/unmapped estimates distinct from zero. A map of catchments and input coverage is a useful diagnostic, not proof of accuracy.

Verify the method as well as the code:

1. **Input audit:** CRS/units, valid geometries, unique IDs, population field type/range/nulls, raster metadata/transform/NoData, study-area coverage, and data vintage.
2. **Small hand-check:** Build a toy case where a polygon or raster cell is half covered and verify the expected allocation; test a point exactly on the threshold, no-data cell, zero count, overlapping buffers, and tied nearest features.
3. **Conservation:** When a complete non-overlapping partition of source population is allocated, compare allocated totals with source totals over the same coverage. Explain differences due to clipping, NoData, boundary rules or differing universes; do not force equality by rescaling unrelated coverage.
4. **Invariants:** Nested buffers should not decrease a facility's estimated population when source/method/masks are fixed. Unique coverage should not exceed comparable total population. Per-facility sums may exceed unique coverage when catchments overlap. Negative totals or impossible units are errors.
5. **Independent spot checks:** Compare a small area to a separately calculated overlay or authoritative source, inspect edge cases and unexpected zeros/high counts on a map, and verify distance values against known coordinates or a trusted network route.
6. **Sensitivity:** Where decisions may depend on the result, compare plausible thresholds, population vintages/products, areal weighting versus validated ancillary allocation, or Euclidean versus network access. Present differences as method sensitivity, not as a confidence interval unless uncertainty was formally modeled.

Common failures include measuring degrees as metres; confusing counts with density; treating NoData as zero; using whole-cell raster sums as exact fractional totals; assuming uniform population without disclosure; clipping away catchment areas at study boundaries; counting overlapping facilities as unique coverage (or vice versa); losing IDs or inflating totals after a many-to-many spatial join; discarding nearest ties; applying a local projection over an inappropriate extent; and reporting spurious precision. Diagnose and describe limitations rather than hiding them with rounding or unexplained rescaling.

## Evidence and validation status

The package's recorded decision rules point to GeoPandas distance documentation, Shapely buffer semantics, WorldPop product metadata, and Leyk et al. (2019) on gridded population product fitness-for-use and allocation assumptions. These sources support specific claims, not every recommendation above. The arithmetic helper's self-authored tests cover partial/full/zero allocation, tiny floating-point overshoot, and invalid inputs; they do not validate CRS choice, geometric overlay, raster extraction, network routing, or real-world population accuracy. No independently supplied reference suite or end-to-end GIS benchmark has passed; verify local library versions, inputs, and output on task-specific cases.

## Decision rules and supporting evidence

### choose_metric_before_tools

When: When a request says population 'near', 'within reach', 'served', or 'exposed' but does not uniquely define a measurement.

Action: Determine the geographic interaction first (simple separation, plausible travel, hazard/exposure transport or policy-defined neighborhood) and how source population is distributed. Then choose the metric—buffer, network catchment, per-feature population, unique coverage or nearest assignment—and derive thresholds and overlap policy from the substantive question rather than an available Python tool. Specify feature geometry, threshold, boundary inclusion, population source/vintage, and whether the statistic is total or people uniquely covered. Ask only if the missing choice changes the result materially; otherwise state a narrow assumption and label it.

Limits: A Euclidean buffer is not route accessibility, use, or service capacity. Nearest assignment is not the same as all facilities within a threshold. Do not imply person-level precision from area-level or modeled population data.

Check: Write the metric in the result description and verify operation, threshold, and aggregation implement that exact quantity; test on overlapping catchments and a boundary case.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.buffer.html)

### distance_crs_method

When: Before creating buffers, measuring distances, nearest joining, or overlaying population against distance zones.

Action: Confirm every vector layer's CRS; transform coordinates with to_crs, never relabel with set_crs as a substitute. Use a suitable local projected CRS with distance units matching the threshold for regional planar buffers; assess distortion/choose an appropriate projection for larger extents, or use geodesic calculations. For travel accessibility use a routable network and impedance definition, including barriers and travel mode, rather than Euclidean buffers. Reproject vectors to raster CRS for raster masking, while preserving proper units for vector distance.

Limits: GeoPandas/Shapely geometry operations are planar and do not model earth curvature or the third dimension. A projected CRS can still distort; EPSG:3857 is generally not a measurement CRS. Global/dateline-spanning work needs explicit geodesic or tiled strategy. Network routes depend on graph completeness and access assumptions.

Check: Inspect CRS identifiers and axis units, check threshold conversion, compute a known pair distance against a trusted/geodesic reference, and check representative buffer dimensions at study-area edges.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### population_surface_semantics

When: When sourcing or overlaying population polygons, a population raster, or a derived population grid.

Action: Read metadata first: population measure, count versus density, unit and area denominator, year/reference date, geography, adjustment/model, CRS, resolution, and NoData semantics. For census polygons, allocate overlap counts as P_i * area(zone∩polygon)/area(polygon) only if uniform density inside each polygon is acceptable; this conserves population only across a complete, non-overlapping partition and does not locate people within polygon. Prefer appropriately validated dasymetric/population grids or residential-weighted methods when justified. For raster totals, sum fractional cell contributions using an explicit cell-overlap rule; if values are density per area, multiply by intersected area with correct units. Do not sum densities as if counts. Preserve NoData as unknown/unmapped, not automatically zero.

Limits: A population grid is a modeled allocation; nominal pixel size does not guarantee location-level accuracy. Do not infer count or density semantics from file extension or apparent values. Fractional cell allocation assumes population uniform within cell; no-data treatment and clipping can change sums.

Check: Check metadata, nodata mask and pixel units; create a toy polygon/cell intersection with hand-calculated fractions; reconcile area-weighted sums against source totals over matched, complete coverage and flag losses or gains rather than forcing totals.

Sources: [The spatial allocation of population: a review of large-scale gridded population data products and their fitness for use](https://doi.org/10.5194/essd-11-1385-2019), [WorldPop :: Population Counts](https://hub.worldpop.org/geodata/summary?id=49931), [WorldPop :: Population Counts](https://hub.worldpop.org/geodata/summary?id=49931)

### overlap_and_counts

When: When multiple facilities/catchments or nearest-service assignments are calculated.

Action: Compute per-feature totals separately from unique population coverage. For unique coverage, dissolve catchments (or allocate population cells/polygons against the union) and count each location once. For nearest assignment, use an explicit distance/network criterion and deterministic tie handling or retain all tied facilities; do not silently drop ties. Retain stable feature IDs through joins and aggregate after spatial operations to avoid duplicate rows inflating counts.

Limits: Per-site sums can exceed total resident population because catchments overlap. Dissolving is appropriate for unique coverage but erases site attribution. Nearest point/facility and nearest population polygon are different constructs; centroids are not reliable substitutes for polygons where distances matter.

Check: Use a synthetic test with two overlapping facility buffers and a population unit lying in both; confirm per-facility results count it twice if requested, union coverage counts once, and ties are preserved or resolved per declared policy.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### uncertainty_and_checks

When: When reporting population proximity estimates or comparing datasets/scenarios.

Action: Treat the estimate as conditional on population data's spatial, thematic and temporal accuracy, source vintage, spatial support, redistribution model, geographic coverage, and resolution. Report data source/version/date, threshold, CRS/distance model, allocation method, NoData treatment, overlap policy, and whether counts are fractional estimates. Run sensitivity checks for thresholds and plausible allocation/distance alternatives when decisions may change; validate against source totals over comparable coverage and inspect extreme or zero results.

Limits: An exact numerical output from code is not proof of accuracy. Totals may legitimately differ when mask boundaries, NoData, different vintages, or adjusted population bases differ. Do not force conservation across mismatched coverage or characterize modeled grids as ground truth.

Check: Audit metadata and map; compare independently computed totals for a small area or reference, check conservation/monotonicity invariants where mathematically expected, inspect failures spatially, and document remaining uncertainty.

Sources: [The spatial allocation of population: a review of large-scale gridded population data products and their fitness for use](https://doi.org/10.5194/essd-11-1385-2019), [The spatial allocation of population: a review of large-scale gridded population data products and their fitness for use](https://doi.org/10.5194/essd-11-1385-2019)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The executable checks are self-authored arithmetic tests for areal-weighting allocation only; they do not validate GeoPandas/Shapely overlays, CRS selection, raster cell extraction, routing, or accuracy against observed population.
- No independently supplied reference suite, external review, or unseen-task evaluation has passed; the published skill is provisional and task-specific data/library validation remains necessary.
- The cited evidence supports selected source-specific claims and is not a universal validation of every method recommendation.
