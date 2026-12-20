# Python GIS road-density measurement

## Purpose and scope

Use this skill to compute and explain road-length density for polygons, grids, or raster cells from line data, and to choose a different metric when the question is about network structure or access. Assume Python GIS libraries (GeoPandas/Shapely, PyProj, Rasterio, optionally OSMnx/NetworkX) and data that can be represented as road lines. No geography, schema, target scale, road-class filter, or definition of “road density” is specified: establish these with the requester when possible; otherwise state a conservative, explicit assumption and preserve descriptive results without overstating them.

**Core measure:** selected road-line length divided by an explicitly defined area on a stated spatial support. It measures mapped road infrastructure per area—not traffic, connectivity, safety, service, accessibility, or travel time.

## The meaning of road provision precedes density computation

**Road density measures mapped linework per geographical area only when road eligibility, corridor representation and denominator are explicitly defined.** It is not a proxy for actual movement, safety, service access or mobility equity unless an additional transport model justifies those links.

First establish the geographic question: density of the *physical road infrastructure* in landscape units, provision of streets near settlements, network accessibility for particular users, or comparison of regional transport investment. A motorway passing a residential neighborhood can raise kilometers per square kilometer without giving inhabitants a usable local connection. A tunnel or overpass can visually intersect roads without a legal turn. Parallel carriageways, ramps, trails, seasonal roads and incomplete rural inventory change what the numerator actually counts.

**Derive the spatial support from the phenomenon:** an administrative district measures road stock reported for its area; the same roads may supply access across borders, so clipping the graph can create artificial isolation. Full polygon area, habitable or land area, and populated settlements are different denominators. A coastal jurisdiction with large water area or forested county may appear artificially underprovided under an inappropriate denominator. Source mapping scale and missing minor tracks can also create spurious city–rural contrasts.

Choose road class/mode, single versus dual-carriageway counting, physical length or network metric, boundary clipping and appropriate projected/geodesic measurement only after those choices. For density maps, explain geographic variation in supply and land use without calling it observed traffic or equitable access.

**Decision record:** real transport purpose, eligible infrastructure and mapping completeness, geographic support/denominator, treatment of road borders and connectivity, selected ratio/units and interpretation constraints.

## Choose the measure before coding

- **Areal length density** `D = total selected road length / support area`: appropriate for amount of road infrastructure per area. Report units, e.g. km of line per km². Polygons are natural for administrative/statistical units; a regular grid provides consistent spatial support.
- **Intersection/graph measures** (intersection density, node degree, link density, circuity, connectivity) are about network structure. Use a graph workflow and topology/definition suited to the question; do not substitute these for line length per area.
- **Accessibility** requires origins/destinations, travel impedance or network costs, and a specified accessibility model. Road length density alone cannot answer it.
- **Raster presence/count** or a kernel-smoothed surface can show local patterns, but is not automatically length-per-area. A presence raster depends on cell size and pixel inclusion; a kernel surface depends on bandwidth and edge treatment. Use these when the desired construct is explicitly occupancy or smoothed intensity, not as a shortcut for exact zonal totals.

Record numerator, denominator, support, unit, and interpretation. Decide what counts as a road from objective and source attributes (classes, access status, paths, ramps, private roads, etc.). Do not impose a universal class filter. Define whether numerator means centerline length or carriageway-line length. Divided carriageways may have distinct lines; reciprocal directed graph edges may duplicate a bidirectional road. Neither dissolve nor delete coincident lines blindly: inspect identifiers, overlaps, elevation/stacking, and source conventions. Compare total length and feature counts before/after any filter or deduplication.

## CRS, units, and geometry preparation

1. Read source metadata, vintage/coverage, schema, geometry types, CRS, and feature counts. Check CRS is present and truthful; `set_crs` labels known coordinates, while `to_crs` transforms them.
2. For planar GeoPandas/Shapely measurements, project both roads and supports to a suitable CRS for the study extent, with suitable distortion and known linear units. A CRS is not suitable merely because it is projected. For broad extents, high-accuracy work, or poor local projection fit, use a justified geodesic measurement workflow or partition the analysis appropriately.
3. GeoPandas `.length` and `.area` are planar measurements in CRS units; using degrees as planar length/area is invalid. Keep numerator and denominator units consistent: with metres, `km/km² = length_m * 1000 / area_m²`. State unit conversions explicitly. GeoPandas planar operations ignore the third dimension; bridges/tunnels and vertical separation do not affect length.
4. Check empty, missing, invalid and unexpected geometries; handle multipart lines without accidentally discarding parts. Geometry repair can change data and should be logged and compared. Geometric validity does not certify road classification or network topology.

## Vector workflow (recommended for exact polygon/grid totals)

Clip/intersect each road with each support, then sum the length of the resulting line fragments by support. Do not allocate a full segment to a zone by centroid when it crosses a boundary. Use a spatial index/overlay for larger inputs; for very large data, partition by spatial tiles or use a database/GDAL workflow while retaining the same intersection semantics. Avoid duplicate totals from overlapping zones when reporting across zones; clarify whether overlapping support is intended.

Illustrative GeoPandas pattern. It assumes `roads` has a `geometry` and any desired filters already applied; `zones` has unique `zone_id` and polygon geometries; both are transformed to an appropriate projected CRS in **metres**. Select road classes and duplicate treatment before this step, not inside a hidden helper.

```python
import geopandas as gpd

# Preconditions: roads and zones have known CRS; transform both to a suitable
# projected CRS whose linear units are metres. Example only: choose CRS for area.
roads = roads.to_crs(target_crs)
zones = zones.to_crs(target_crs)

roads = roads.loc[
    roads.geometry.notna()
    & ~roads.geometry.is_empty
    & roads.geometry.geom_type.isin(["LineString", "MultiLineString"])
].copy()
zones = zones.loc[
    zones.geometry.notna()
    & ~zones.geometry.is_empty
    & zones.geometry.geom_type.isin(["Polygon", "MultiPolygon"])
].copy()
if zones["zone_id"].duplicated().any():
    raise ValueError("zone_id must uniquely identify each support")

# Intersection fragments are clipped at zone boundaries; keep line geometry,
# avoiding zero-length point-only contacts. Geometry repair, if needed, is a
# separately documented preprocessing decision.
fragments = gpd.overlay(
    roads[["geometry"]], zones[["zone_id", "geometry"]],
    how="intersection", keep_geom_type=True,
)
fragments["length_m"] = fragments.geometry.length
length_by_zone = fragments.groupby("zone_id")["length_m"].sum()

out = zones.copy()
out["area_m2"] = out.geometry.area  # replace only if documented denominator differs
out["road_length_m"] = out["zone_id"].map(length_by_zone).fillna(0.0)
if (out["area_m2"] <= 0).any():
    raise ValueError("Non-positive support area")
out["road_density_km_per_km2"] = 1000.0 * out["road_length_m"] / out["area_m2"]
```

For a reusable implementation with input checks for CRS, metric units, geometry types, IDs, and validity, see [`road_density.py`](road_density.py); it implements this projected-metre vector workflow and documents its shared-boundary behavior. It assumes road class/deduplication decisions are already made. For land-only density or another denominator, intersect area with a suitable land/valid-data mask and state that policy. Do not silently replace full polygon area with land area. Partial edge cells require a defined full-cell versus clipped-valid-area denominator. Roads on a shared boundary need an explicit convention: independent per-polygon intersection may count the boundary line in both adjacent zones; decide whether boundary roads are assigned once, split by rule, or counted in each polygon, and ensure comparisons use the same convention.

## Raster workflow

Use raster processing when the output must align to a raster grid or the question explicitly asks for pixel-based/local intensity. Define CRS, transform, resolution, extent, NoData/valid mask, and line-to-pixel allocation before calculation. Rasterizing line geometries as binary presence is **not** length allocation. Rasterio’s default burns pixels whose centers are within polygons or selected by Bresenham for lines; `all_touched=True` includes every touched pixel. This changes included pixels, and simple rasterization can overwrite earlier shapes. A count of touched pixels is resolution- and rule-dependent, not conserved road length.

For genuine raster road length per area, implement or select a method that allocates each line’s length among cells using explicit geometric intersection/length weighting, including consistent edge conventions; then divide each cell’s assigned length by its valid area. Compare a small test raster against vector intersection totals. Kernel density is a separate smoothing method: disclose bandwidth, kernel/weighting, edge correction, and units; do not label a visual intensity surface as exact zonal length density.

### Geographic road-density counterexamples

Inspect a coastal or water-rich area, a divided highway, a settlement served from across the administrative boundary, and a disconnected network that is actually a grade-separated crossing when present. Verify that road inclusion, line duplication and geographic area explain the density map, and investigate whether apparent low provision is a mapping gap or a physical transport deficit. Compare density against an access/network measure only when the user asks about actual reachability; do not infer travel opportunity from a correctly computed length ratio.

## Verification, expected result, and common failures

A typical polygon/grid result has one row/cell per support, a nonnegative road-length total, an area denominator, and a density with declared dimensions. Supports with no selected roads should have zero density (if valid area exists), not missing values; no-data/zero-area supports should remain missing or be excluded with an explicit reason. Values vary with road classification, data completeness, projection, support size, and denominator policy; there is no universal expected density range.

Verify in layers:

- **Semantics:** record data vintage, road-class selection, centerline/carriageway interpretation, and duplicate/overlap diagnostics. Compare feature count and total line length before/after filtering, clipping, and any repair. Inspect suspicious overlaps and sample attributes/geometries.
- **CRS/dimensions:** assert CRS exists and is the chosen projection; check axis units and study-area fit. Check a known segment length and polygon area or compare sampled lengths against a geodesic/independent estimate. Confirm density units algebraically.
- **Spatial accounting:** test a synthetic line crossing two adjacent polygons: clipped pieces should sum to the original in-scope length, subject to the stated boundary convention. Test lines outside the study area, point-only touches, multipart lines, polygon holes, overlapping zones, partial cells, and zero-road zones. Reconcile clipped road length with an independently computed study-area clip; differences should be explained by filters, duplicates, boundaries, or data gaps.
- **Output:** check no negative values, no infinities, and no division by zero; summarize min/median/max and zero-support counts. Plot roads, support boundaries, and output together; inspect edge artifacts, spatial misalignment, holes/NoData, unexpected hotspots, and a few high/low results. A plausible map is not sufficient validation.
- **Interpretation:** state that density describes mapped network amount per chosen area, not necessarily access or real-world completeness. Missing metadata are a limitation, not an automatic bar to bounded descriptive analysis. Avoid causal claims and false precision.

Common errors: calculating `.length` in longitude/latitude degrees; mismatching metre and kilometre units; summing whole roads assigned by centroid; counting a road crossing multiple zones in full in every zone; treating a presence raster as length; silently changing denominator to land area; double-counting directed edges or conflating divided carriageways; using `set_crs` instead of reprojection; ignoring overlaps/data coverage; and interpreting density as accessibility.

## Reporting checklist

Report metric and formula; data source/date/coverage; class/filter and line-representation policy; projected CRS and units; spatial support and resolution; clipping/boundary convention; denominator (full area, land area, or valid area); zero/NoData handling; key validation/reconciliation results; and interpretation/known limitations. Save the processed result with CRS and field units intact.

## Evidence and implementation notes

GeoPandas documentation defines planar length in CRS units and warns that geographic degrees are invalid for this measurement; its overlay guide describes intersection-based set operations. Rasterio documents pixel inclusion and `all_touched` behavior for rasterization. OSMnx code notes that undirected graph representation avoids duplicate directed edges for a two-way street but may still count divided carriageway centerlines. Consult the version-specific documentation for the software installed; these semantics do not validate input completeness or road meaning.

## Decision rules and supporting evidence

### metric-select-by-question

When: The request says road density but does not define numerator, denominator, support, or whether the interest is amount, connectivity, or accessibility.

Action: Determine whether the geographic question concerns physical mapped road stock, actually connected roads for a travel mode, or services reachable by residents; decide the road classes, source completeness and meaningful landscape denominator accordingly. Resolve or state a bounded assumption before calculation. For amount of road infrastructure, define length of selected road centerlines per area on polygons or grid cells. Offer intersection density/connectivity, access measures, and kernel smoothed surfaces only when they fit the stated question; label them as distinct metrics.

Limits: Road length/area is not connectivity, service availability, traffic, or travel time. Do not choose class filter, spatial resolution, or denominator policy without objective/data support; record assumptions and avoid false precision.

Check: Write numerator, denominator, support, units, and interpretation. Hand-check a fixture with known total road length and area; if the intended construct is ambiguous, contrast the primary measure with a relevant alternative.

Sources: [osmnx/osmnx/stats.py at main · gboeing/osmnx](https://github.com/gboeing/osmnx/blob/main/osmnx/stats.py)

### inspect-road-representation

When: Road data are loaded and before filtering or summing length, especially if source is a graph export, divided roads, or mixed transport line layer.

Action: Inspect metadata, classes, geometry types, duplicate/coincident features, and sampled records. Define a justified inclusion filter and whether physical centerline length or each carriageway's line length is intended. Remove/reconcile duplicate segments only using stable IDs/topology or explicit evidence; keep ramps/private roads/trails conditional on scope.

Limits: Undirected graph treatment can remove reciprocal directed edges but not necessarily divided-road dual centerlines. Do not dissolve coincident roads blindly: distinct stacked roads or separate carriageways may be meaningful.

Check: Compare feature counts and total length before/after each transformation and filter; sample suspicious overlaps and ensure the chosen representation matches the numerator definition.

Sources: [osmnx/osmnx/stats.py at main · gboeing/osmnx](https://github.com/gboeing/osmnx/blob/main/osmnx/stats.py)

### projected-consistent-units

When: Calculating line lengths, polygon areas, grid cell areas, or buffer distances with GeoPandas/Shapely.

Action: Confirm CRS metadata are set correctly; transform roads and supports into a suitable local/regional projected CRS with appropriate distance/area properties and linear units. Convert length and area to compatible units before dividing; use geodesic measurement when extent/projection distortion or high-accuracy needs make planar estimates inappropriate.

Limits: Never merely assign a CRS to make coordinates look projected; set_crs describes known coordinates, to_crs transforms them. A projected CRS is not automatically suitable at all extents; preserve documented choice and measure units.

Check: Assert source CRS exists, projected status and axis units; confirm study-area extent is appropriate, then validate one or more segment distances and polygon areas against known/geodesic estimates and verify output dimensions (e.g. km/km²).

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html)

### clip-and-denominator

When: Roads cross polygon/grid boundaries or study area has clipped edges, holes, water/excluded land, or partial cells.

Action: Use geometric intersection with each support (or preclip to the study boundary then intersect supports) and sum the clipped line portions, rather than assigning each whole road by centroid. Choose whether the denominator is full support area, land area, valid-data area, or another explicit measure; use the same policy in comparisons. Keep boundary allocation and edge treatment explicit.

Limits: Intersections may split features into multiple parts; count each segment once per support and avoid duplicate overlaps from overlapping zones. Land-area denominator requires an explicit authoritative land mask. A full area denominator may be appropriate for gross areal density, but is not interchangeable with land-only density.

Check: Test a line crossing two adjacent zones and check segment lengths partition once and sum to the original clipped length; test a road on the boundary, holes, partial/edge cells, and area-denominator arithmetic.

Sources: [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/set_operations.rst.txt)

### choose-vector-or-raster

When: Deciding between polygon/grid length statistics and a raster road-density surface.

Action: Prefer vector intersection and per-zone sum for exact polygon or cell length-per-area totals. For raster results, choose a meaningful pixel size and transform, define line-to-pixel allocation/length weighting explicitly, and divide assigned length by valid pixel area. Treat rasterization of lines as presence/burn-in, not automatically as length: a binary occupancy grid or count of touched pixels changes with resolution and inclusion rule. Use KDE only for smoothed visualization/relative intensity with bandwidth and edge treatment recorded.

Limits: Rasterio's default inclusion is pixel-center/Bresenham based and all_touched includes more pixels; neither is a length-conserving allocation. Later shapes can overwrite earlier values under replace behavior. Avoid inferring exact zone totals from presence rasters.

Check: Compare raster aggregate to vector total on a small known fixture; inspect pixel-size sensitivity and test all_touched variants; check transform, CRS, NoData mask, units, and conservation if method promises allocation.

Sources: [Vector Features — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/features.html)

### validate-and-interpret

When: Before reporting or exporting a road-density result.

Action: Check expected geometry types, valid/empty features, CRS, units, zero/negative denominator handling, and filter effects. Reconcile length totals before/after clip and aggregate; verify known-case calculations, map overlays, edge behavior, and a summary distribution. Report data vintage/coverage, class filter, projection, support/resolution, denominator, edge policy, and metric interpretation. Treat missing or uncertain metadata as a limitation; retain descriptive results only when assumptions can be bounded.

Limits: Visual plausibility alone is not validation. Topological validity does not prove semantic completeness; length totals may double-count overlaps or represent carriageway length. Do not infer causality or use density as a proxy for accessibility without analysis.

Check: Run synthetic geometry checks with known lengths/areas, invariants such as nonnegative density and aggregated road length reconciliation, compare to independent sample measurements, and inspect mapped outputs for omissions, edge artifacts, overlaps, and CRS misalignment.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The included helper and synthetic checks cover small planar vector cases in a projected metre CRS, not every GeoPandas/Shapely version, large-data performance, geodesic workflows, raster length-allocation algorithms, or all geometry edge cases.
- All executable cases were self-authored and passed; no independently supplied reference suite or unseen-task comparative evaluation was available.
- Metric selection, road-class filters, duplicate treatment, projection suitability, denominator choice, and boundary conventions remain dataset- and objective-specific.
