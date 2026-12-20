# Python GIS road-density measurement

## Capability and boundaries

Use this skill to operationalize, calculate, and QA geometric road-network density from vector road centerlines and polygon analysis units (e.g., grids, buffers, neighborhoods, administrative areas) in Python. It does not equate road density with traffic, access, connectivity, intersection density, or network centrality. If those are the real objective, choose a matching metric instead.

Assume GeoPandas/Shapely/pyproj are available, but versions, schemas, road classification, geographic extent, and definition are task-specific. Inspect installed versions and actual data before relying on an API signature. If a crucial definition is missing, ask if possible; otherwise state a bounded, explicit default rather than implying there is one universal road-density statistic.

## Geographic decision: what road system does density represent?

**Road density quantifies the amount of mapped eligible road centerline per defined area; it does not by itself measure connectivity, travel opportunity or infrastructure accessibility.** Before using length/area, describe the real transportation landscape and the planning or ecological question: intensity of the mapped network, land consumption, local accessibility proxy, rural infrastructure, or variation in mapped coverage. If the question needs intersection density, actual reachable routes, traffic, access to destinations or street connectivity, choose a different metric rather than forcing road length/area.

Specify which road objects belong to the phenomenon: one centerline per route versus two divided carriageways, ramps, tracks, unpaved links, pedestrian ways, service roads and private access. Set eligibility rules from the problem and data definitions, not generic tags or the desire for smoother density. Determine the analysis support—equal-area grid, road-neighborhood buffer, administrative unit or other geography—and whether coastlines, uninhabitable water or terrain should be included in the denominator. This choice changes the meaning of density.

Treat patterns as **hypotheses**: a high value could reflect dense streets, small irregular polygons, many mapped service roads, duplicate carriageways or differing mapping completeness; a low value could reflect wilderness, sparse settlements, rugged terrain or missing inventory. Do not infer mobility inequity or causal geographic mechanisms from a single descriptive density ratio.

**Parameter decision record:** actual road objects included, meaningful analysis polygon, land/water denominator, CRS measurement rationale, boundary/overlap attribution, road source completeness, and appropriate interpretation. Retain all competing plausible explanations for pronounced spatial differences.

## 1. Decide what “density” means

For a common polygon statistic, define

\[
D_i = \frac{\sum_j L(R_j \cap A_i)}{Area(A_i)}
\]

where \(A_i\) is analysis polygon *i*, and \(R_j\) is each road feature retained by the eligibility rule. The numerator is **length of road centerline inside the unit**, not road surface area or total feature length assigned by a centroid. With lengths in km and areas in km², report km/km² (dimensionally equivalent to km⁻¹). This is a descriptive ratio, not a measure of traffic or service.

Before processing, establish why the road metric fits the geographic process and what the area support represents. Then report road source/date and local coverage; eligible road classes and exclusions (including private tracks, paths, ramps, divided carriageways); whether parallel/double digitizations count; meaningful unit boundaries and land/water denominator; output units; and treatment of overlapping units. Do not create a road-class rule without evidence or user direction. A divided highway represented by two centerlines contributes twice the length unless the metric is explicitly normalized/deduplicated.

**Choose the method based on the estimand:**

- **Exact polygon ratio:** use for “road length per area in each zone,” comparisons by polygon, and totals with explicit boundary clipping.
- **Raster line kernel density:** use only if the task asks for a smoothed local-neighborhood surface. This is not the same as polygon length/area: kernel shape, search radius, weighting, cell size, edge handling, and units influence the output. Report these choices. A larger radius smooths over a broader neighborhood; select it for the analytical scale, not to make a map look attractive.
- **Other measures:** intersection density, road length per population, road density inside buffers, and network-access measures have distinct numerators/denominators or concepts. Name them precisely; do not substitute silently.

## 2. Choose spatial measurement and boundary rules

1. Confirm that each layer has a known, plausible CRS and that road and polygon coordinates actually match the metadata. `set_crs()` assigns metadata; it does not transform coordinates. Use `to_crs()` to transform known coordinates.
2. Do not measure directly in longitude/latitude degrees. GeoPandas geometry length and area are expressed in CRS units; a geographic CRS therefore does not yield meters or square meters. For a local/regional study, choose a projected CRS appropriate to the area of use and measurement objective. Prefer suitable local projections for distance and an equal-area option when area accuracy is the priority; quantify expected distortion for the study extent. A projected CRS is not automatically suitable. For large/global/high-latitude extents, use a justified geodesic workflow (e.g., `pyproj.Geod.geometry_length` for lines) and suitable geodesic polygon area, or partition carefully. Do not mix planar lengths with an unrelated area model without documenting it.
3. Align the layers in the measurement CRS **before** intersection. Clip/intersect each line with each polygon so only the in-unit portion is counted. A spatial join alone identifies spatial relationships; it does not apportion line length at the boundary.
4. Define boundary allocation. For disjoint adjacent polygons, a boundary-coincident line may be assigned to both by closed-set intersection; this may duplicate length. Decide whether to assign by a documented rule, split/offset, or accept and disclose the convention. For overlapping buffers or polygons, a road can count in each unit; unit totals are not globally additive.
5. Use polygon area as specified by the estimand. A clipped road numerator paired with the full declared polygon area is ordinary areal density; do not accidentally use only the road-covered or clipped area. Exclude water/voids only when the question explicitly defines a land-area denominator and a suitable land mask is available.

## 3. Vector implementation pattern

Filter road classes and resolve known duplicate records according to source semantics **before** calculation. Keep a stable, unique polygon key. Fail fast on unknown CRS, invalid/empty polygon geometries, unexpected geometry types, duplicate/null keys, zero-area units, or unit ambiguity. Inspect valid output rather than silently repairing or dropping records. The function below is an illustrative, tested pattern for projected planar measurement and returns polygon attributes plus area, clipped road length, and density. It expects polygon units not to have invalid geometry; it intentionally does not decide road eligibility or deduplicate roads for you.

```python
import geopandas as gpd
import pandas as pd
from pyproj import CRS


def road_length_density(roads, areas, area_id, target_crs):
    """Planar km of clipped linework per km² of polygon, in target_crs.

    Preconditions: input CRS metadata are correct; target_crs is an appropriate
    projected CRS; roads have already been filtered/deduplicated as intended.
    Overlapping polygons intentionally count a road in each intersected unit.
    """
    if roads.crs is None or areas.crs is None:
        raise ValueError("Both inputs must have a known CRS")
    if area_id not in areas.columns:
        raise KeyError(f"Missing area ID field: {area_id}")
    if areas[area_id].isna().any() or areas[area_id].duplicated().any():
        raise ValueError("Area IDs must be non-null and unique")
    if areas.empty:
        raise ValueError("No analysis polygons supplied")

    crs = CRS.from_user_input(target_crs)
    if not crs.is_projected:
        raise ValueError("Planar workflow requires a projected target CRS")
    axes = crs.axis_info
    if len(axes) < 2 or axes[0].unit_conversion_factor is None:
        raise ValueError("Cannot determine target CRS linear units")
    m_per_unit = float(axes[0].unit_conversion_factor)
    if axes[1].unit_conversion_factor is None or abs(
        float(axes[1].unit_conversion_factor) - m_per_unit
    ) > 1e-12:
        raise ValueError("Target CRS horizontal axes must use matching units")

    a = areas.to_crs(crs).copy()
    r = roads.to_crs(crs)[[roads.geometry.name]].copy()
    if not a.geometry.is_valid.all() or a.geometry.is_empty.any() or a.geometry.isna().any():
        raise ValueError("Analysis polygons must be non-empty and valid")
    if not a.geom_type.isin(["Polygon", "MultiPolygon"]).all():
        raise ValueError("Analysis units must be Polygon or MultiPolygon")
    if a.geometry.area.le(0).any():
        raise ValueError("Analysis polygons must have positive area")
    if not r.empty:
        if r.geometry.isna().any() or r.geometry.is_empty.any() or not r.geometry.is_valid.all():
            raise ValueError("Road geometries must be non-empty and valid")
        if not r.geom_type.isin(["LineString", "MultiLineString"]).all():
            raise ValueError("Road features must be LineString or MultiLineString")

    a["area_km2"] = a.geometry.area * (m_per_unit ** 2) / 1_000_000
    if r.empty:
        a["road_km"] = 0.0
    else:
        # Roads first: keep line output and discard point-only touches.
        pieces = gpd.overlay(r, a[[area_id, a.geometry.name]],
                             how="intersection", keep_geom_type=True)
        pieces["_length_km"] = pieces.geometry.length * m_per_unit / 1_000
        totals = pieces.groupby(area_id)["_length_km"].sum()
        a["road_km"] = a[area_id].map(totals).fillna(0.0)
    a["density_km_per_km2"] = a["road_km"] / a["area_km2"]
    return a
```

Check the `overlay` signature and `keep_geom_type` behavior for the installed GeoPandas version. For large files, use spatial indexing, study-area filtering, and chunked processing while preserving the same geometry semantics; do not replace exact clipping with centroid joins just for speed. If geometry repair is necessary, keep a repair log, compare before/after counts and area/length, and inspect affected features. For large-area/geodesic work, this planar helper is **not** appropriate: implement and verify that separate method explicitly.

## 4. Expected result and interpretation

For each polygon, the expected fields are its stable ID, measured area, clipped road length, and the quotient in declared units. A valid polygon with no eligible roads should have road length and density **0**, not a missing value. With a 1 km² polygon containing 1 km of eligible centerline, the ratio is 1 km/km². High values mean more mapped centerline per measured area, not necessarily better access, more traffic, or a complete/accurate road inventory. Small denominators and narrow/irregular units can make ratios volatile; report unit size and data resolution when relevant.

### Diagnose geographic patterns before accepting the arithmetic

Inspect high-, low- and zero-density units against the underlying road network, settlement pattern, water/terrain and road-class coverage where reliable information exists. Test whether atypical values reflect genuine network form or geometry duplication, boundary coincidence, partial road inventory, tiny polygon area, cross-boundary clipping or changed inclusion rules. Compare at a second defensible analysis-unit scale only when it affects conclusions; describe MAUP and sensitivity without selecting whichever grid yields a stronger contrast.

A density value of zero is meaningful only if an eligible road inventory adequately covers the polygon; missing data must not masquerade as no roads. Even if counts and clipped lengths reconcile perfectly, geographic validity is incomplete until the road types, study-unit support and completeness meet the user's question.

## 5. Verify before release

- **Inputs:** record source, date, CRS, coordinate plausibility, geometry types, null/empty/invalid counts, ID uniqueness, duplicate candidates, class distribution, and spatial coverage. Confirm road data extends beyond the study boundary enough to avoid a clipped network-data edge artifact.
- **Units:** document CRS axis units and every conversion. Check dimensions: (km of line)/(km² area) = km/km². Do not call square meters “meters” or apply a linear conversion factor only once to area.
- **Geometry / attribution:** inspect representative intersections, especially boundary-crossing, boundary-coincident, multipart, point-touch, and no-road cases. Confirm clipping yields only line length and that each piece is assigned to the intended polygon key. Avoid index-based joins when indices may change after overlay; join on stable IDs.
- **Conservation:** for non-overlapping, exhaustive units, compare summed per-unit clipped length against the road length clipped to the dissolved union of those units. Explain expected differences from overlapping units, boundary coincidence, excluded classes, or gaps. Compare area totals with the source polygons and expected study footprint.
- **Independent test:** create a tiny synthetic polygon and line whose in-polygon length and area are hand-computable; include a line crossing the polygon edge, a zero-road polygon, and (if relevant) overlaps/duplicates. Verify expected numbers and units to tolerance appropriate to floating-point geometry operations.
- **Plausibility:** inspect a map and sorted high/low values; investigate zeros, outliers, slivers, road-rich/road-free units, and abrupt study-boundary changes. Compare to a trusted reference or independent dataset only when its date, classification, scale, and coverage are comparable.

Internal checks establish consistency, not completeness or positional accuracy. State remaining data limitations; do not report unsupported causal or accessibility conclusions. Save parameters, software versions, CRS, input provenance, class filters, geometry-repair actions, and code with the output.

## Evidence and checked scope

The references linked with this skill support GeoPandas overlay semantics, CRS transformations and CRS-unit measurements, pyproj geodesic line length, and the conceptual difference between line kernel density and polygon ratios. The code pattern is intended for a local projected planar workflow and must be run against the target environment/version. `road_density.py` also contains a JSON-friendly synthetic-case adapter for executable smoke tests; it is not a production file reader. No source establishes a universal road classification, CRS, boundary allocation, grid size, or acceptable distortion threshold; those remain task decisions. Internal QA and synthetic tests do not establish real-world network completeness.

## Decision rules and supporting evidence

### metric-distinguish-kde

When: When a request says road density but does not specify a definition, or asks for a smooth neighborhood surface rather than per-zone totals.

Action: Determine whether the geographic question truly concerns mapped centerline intensity, service/transport connectivity or a smoothed neighborhood landscape. Specify road eligibility and the geographic area denominator first; for per-zone centerline density, use eligible road length clipped to the defensible analysis area divided by its stated area. Use line kernel density only when a smoothed neighborhood raster is wanted; document radius/bandwidth, raster cell size, units, and weights.

Limits: Do not treat kernel-density pixels as interchangeable with exact polygon length/area ratios. Do not invent road-class filters.

Check: Identify output as either per-zone length/area or a kernel raster; manually verify a known per-zone case or inspect KDE units, radius, resolution, and smoothing.

Sources: [How Kernel Density works | ArcGIS Pro documentation](https://pro.arcgis.com/en/pro-app/latest/tool-reference/spatial-analyst/how-kernel-density-works.htm)

### spatial-crs-measurement

When: Before computing length or area from road and analysis-area geometries, especially when input CRS is geographic or layers have different CRS.

Action: Confirm both layers' CRS is known; transform coordinates with to_crs to a suitable projected CRS whose area of use and units fit the study. Do not merely assign/override a CRS to make layers match. Convert linear units deliberately; use an appropriate equal-area/area method for denominator and geodesic lengths (for example pyproj.Geod.geometry_length) when projection distortion is unacceptable for extent.

Limits: A projected CRS is not automatically distortion-free or suitable. Avoid measuring length or area directly in degrees. For large/global extent, one projection may not provide acceptable scale/area accuracy everywhere; partition carefully or use geodesic methods and appropriate geodesic area.

Check: Check input CRS metadata and coordinate plausibility; inspect target CRS projection, area of use, axis units and distortion; verify a sample length and area independently; ensure final ratio units are explicit.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.html), [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [https://pyproj4.github.io/pyproj/stable/api/geod.html](https://pyproj4.github.io/pyproj/stable/api/geod.html)

### implementation-clip-and-aggregate

When: For vector road centerlines and polygonal analysis units where each segment's in-polygon length should contribute to that unit's numerator.

Action: Use an intersection/clip of line geometries with polygons in a common measurement CRS, then sum clipped line lengths grouped by a stable unique polygon ID. Join totals back to the full polygon table so polygons without roads receive zero; divide by each unit's chosen polygon area. Spatial join alone only identifies relationships and does not split line lengths at boundaries.

Limits: For overlapping polygons, a segment can legitimately count in multiple units; totals are not globally conserved. Resolve duplicate road records before measurement if they're accidental, and distinguish carriageways/multilines if the estimand requires. Check installed GeoPandas overlay signature and geometry-type behavior.

Check: Create a synthetic road crossing a polygon edge: only the within-polygon length must contribute. Check row multiplicity and groupby counts, no lost polygon IDs, and expected zero for no-road zones.

Sources: [Set operations with overlay — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/set_operations.html), [Set operations with overlay — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/set_operations.html)

### quality-checks

When: After any road density calculation and before interpreting, exporting, or mapping the result.

Action: Perform numerical and spatial QA: enforce unit conversions; verify denominators are positive; compare total clipped road length to source length intersected with the dissolved study extent when units are disjoint; check IDs, nulls, geometry validity, duplicates, unexpected zero/extreme values, and edge/boundary behavior. Manually calculate a tiny synthetic geometry and inspect a map/sample overlays.

Limits: Internal consistency does not prove source network completeness, positional accuracy, classification correctness, or suitability for causal/accessibility interpretations. For overlapping units, repeated counted length is expected; do not require global sums to reconcile without accounting for overlap.

Check: For a test where 1 km of eligible road lies in a 1 km² polygon, expect 1 km/km²; verify with independent arithmetic and check a no-road polygon gives zero, not missing.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable verification consists of six self-authored synthetic cases; no independently supplied reference suite or external semantic review was available.
- The helper implements planar length-per-area for projected polygon/line inputs; it does not implement geodesic area/length, kernel-density raster generation, automatic road-class selection, or production-scale performance strategies.
- The documented boundary, duplicate-road, and road-class policies must be selected for each dataset and intended estimand; internal consistency checks do not establish network completeness or positional accuracy.
- GeoPandas, Shapely, and pyproj APIs should be checked against the deployment's installed versions and real input schemas.
