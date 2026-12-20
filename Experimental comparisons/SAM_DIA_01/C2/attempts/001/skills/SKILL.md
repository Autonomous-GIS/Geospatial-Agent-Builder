# Python GIS road-length measurement

## Purpose and scope

Use this guidance to compute and explain lengths of road vector features and totals grouped by attributes or regions. It assumes a future task will provide GIS data but may omit schema, CRS, units, geographic extent, road definition, and required accuracy. Inspect before deciding; state unresolved assumptions. This is geometric feature length, not routed travel distance, network cost, 3D slope distance, surveyed ground distance, or an authoritative legal measurement. Source positional accuracy and map scale often dominate numerical precision.

## GIScience diagnosis: what geographic quantity is road length?

**Road length is a measurement of a selected representation of transport infrastructure, not a universal physical total.** Before checking formulas, decide whether the scientific quantity is centerline kilometers, unique route corridor length, inventory of separate carriageways, in-jurisdiction road length or travelable network distance. These can legitimately differ with identical coordinates.

1. **Identify feature semantics.** Ask whether each line represents one road centerline, one directed edge, one traffic lane, a dual carriageway, a survey segment or a generalized map feature. Bridges, ramps, tunnels, ferries, private roads, access limitations and historical network changes may alter what belongs in the total.
2. **Select the geographic support.** Determine whether the question is about entire features, road portions physically inside an area, or administrative ownership of whole roads. A line crossing multiple jurisdictions can be counted once, split proportionally by intersection length, or assigned wholly by policy—but the rules answer different questions.
3. **Define measurement accuracy.** Check source capture scale, positional accuracy, digitization/generalization and whether planar/geodesic/3D length matters. Precision beyond coordinate and lineage quality creates false confidence; correct units do not guarantee survey-quality length.
4. **Generate competing diagnoses for anomalies.** Extra length might be intentional dual-carriageway representation, overlap, route segmentation, boundary duplication or erroneous duplicates. Missing length might reflect omitted road classes, cut-off edges, incorrect CRS, or clipped geometry. Diagnose with attributes, a map and source specifications before removing records.
5. **Specify the defensible result.** Describe included road types, geometry model, CRS/ellipsoid, regional attribution, units, exclusions and uncertainties. Do not label all summed linework as unique drivable road mileage unless verified against that definition.

A completed measure must connect the numeric total back to its geographic inventory definition. Computational speed, clean geometry and many decimal places do not establish fitness for that definition.

## Decision path

1. **Clarify what “road length” means.** Identify input layer, road classes/filters, intended unit, output grain (per feature/class/region), treatment of bridges/tunnels/dual carriageways/private roads, and accuracy requirements. Do not infer semantics from field names alone. Report the inclusion rule and excluded records.
2. **Inspect the data before measuring.** Read with GeoPandas; inspect `gdf.crs`, bounds, geometry types, counts, attributes, nulls, empties, invalid geometries, duplicates, and extreme or zero-length features. Verify coordinates plausibly lie in the CRS area of use. A missing CRS or suspected mislabeled CRS is a blocker to reprojection, not a cue to guess. `set_crs` assigns metadata; it does not transform coordinate values. Use `to_crs` only when the source CRS is already correct.
3. **Choose measurement method.** For a local/regional dataset, use a suitable projected CRS whose area of use covers the roads and whose distortion is acceptable. A local official CRS is often preferable. `gdf.estimate_utm_crs()` is a candidate based on bounds for suitable local extents, not a universal selection for broad, polar, multi-zone, or sensitive work. Check CRS axis units; projected coordinates can be feet, not metres. For broad extents or when projection distortion matters, use ellipsoidal geodesic segment lengths with a correct geodetic datum/ellipsoid. Never interpret planar length in longitude/latitude degrees as linear distance.
4. **Measure each included feature first.** Keep a stable feature identifier. `GeoSeries.length` returns planar lengths in CRS units; it is appropriate for line/multiline geometries in a suitable projected CRS. Convert units explicitly (e.g., metres to km by dividing by 1,000). Do not dissolve before per-feature calculation. For multi-part lines, length is the sum of component lengths; do not explode unless required. GeoPandas/Shapely operations are planar and ignore Z.
5. **Aggregate only after measurement.** For attribute groups, use the intended field(s), preserve missing-category policy, and sum the per-feature measurement column. For region totals, decide whether each whole road is assigned by a rule (e.g., midpoint or authoritative route jurisdiction) or whether the line is split/clipped at region boundaries and each in-region segment counted. A simple `intersects` spatial join can associate one road with multiple regions; summing its full length in each can double-count. If boundaries overlap/gap or exact attribution matters, resolve the policy before calculation.
6. **Validate and communicate.** Preserve a copy of source geometry, processing CRS, units, software/library versions, selection, exclusions, geometry treatment, aggregation method, and assumptions. State totals at sensible precision, not more digits than input positional accuracy supports.

## Implementation patterns

### Projected planar lengths

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg", layer="roads")
if roads.crs is None:
    raise ValueError("Source CRS is missing; establish it from authoritative metadata first")

# Choose after checking extent, CRS area of use, and required accuracy.
metric_crs = "EPSG:326xx"  # PLACEHOLDER: replace with a defensible local CRS
projected = roads.to_crs(metric_crs)
# Confirm metric_crs uses metres. If its units are feet, convert explicitly.
projected["length_m"] = projected.geometry.length

# Example attribute summary; choose a real grouping field and missing-value policy.
by_class = projected.groupby("road_class", dropna=False)["length_m"].sum()
```

Never use the placeholder CRS literally. `estimate_utm_crs()` may help suggest a candidate for compact areas; inspect and record the returned CRS rather than accepting it blindly. `.length` is planar: in geographic degrees its result is not a road distance, and a projected CRS does not by itself guarantee low distortion.

### Optional tested helper

The package includes `road_length.py`. After independently choosing and transforming to a suitable projected CRS, call `planar_length_m(gdf)` to return a Series in metres; it rejects geographic CRSs and non-line geometries, and maps missing/empty geometries to NaN. `sum_by(gdf, group_columns)` sums an existing `length_m` column while retaining null grouping keys. This helper checks CRS type/unit conversion and geometry types, **not** whether the CRS is geographically appropriate or metadata truthful. See the verification section and helper's cases; these are self-authored checks, not independent GIS validation.

### Ellipsoidal geodesic alternative

```python
from pyproj import Geod

# Only after confirming roads are transformed to lon/lat on this datum.
roads_ll = roads.to_crs("EPSG:4326")
geod = Geod(ellps="WGS84")  # Replace if the source datum/measurement spec requires another ellipsoid.
roads_ll["length_m"] = roads_ll.geometry.map(
    lambda geom: None if geom is None or geom.is_empty
    else geod.geometry_length(geom)
)
```

`Geod.geometry_length` yields metres for Shapely geometries. Confirm installed pyproj/Shapely versions support the called API. Do not mistake transformation to a geographic CRS for geodesic treatment of every source segment: `to_crs` transforms vertices and treats connecting segments as straight in their source coordinate space, not as geodesics. Sparse long segments, dateline crossings, or projection boundaries may need densification or a method matched to how the source line was defined.

For region summaries where road length is apportioned by the portion inside each region, use a carefully defined overlay/intersection workflow in a suitable projected CRS: intersect roads with polygons, calculate the resulting segment lengths, then group/sum. Check for overlapping polygons or boundary rules to prevent duplicated length. Do not use this approach when the requested meaning is whole-route assignment.

### Geographic error-recovery procedure

If the measured length is unexpectedly high, compare source and measured linework by road class, carriageway direction and study boundary: look for parallel routes legitimately digitized twice, overlapping duplicate submissions, disconnected segments and aggregation of whole features into every intersecting area. Verify whether a road's drawn line is a generalized representation; do not mechanically collapse distinct carriageways into a single centerline without redefining the inventory.

If length is unexpectedly low, inspect missing classes, excluded null or multipart geometries, clipped road ends, wrongly assigned boundary pieces and CRS distortion before changing calculations. A line lying *on* a jurisdiction boundary requires a documented ownership or splitting convention; an intersection with no positive-length overlap does not contribute a road segment under a clipped-length definition. Use before/after maps and a few hand-measured segments as evidence, retaining original geometry and IDs.

## Geometry and measurement semantics

- A missing geometry (`None`/NA) means unknown geometry; an empty geometry is a geometry object with no coordinates. Check both (`isna()` and `is_empty`) and report separately. Do not silently turn either into zero.
- Invalidity, duplicates, overlaps, multipart structure, and zero length have different meanings. Do not automatically `make_valid`, snap, deduplicate, dissolve, explode, or drop records. Examine candidate changes, define the intended network semantics, preserve original identifiers/geometries, and compare before/after totals.
- A dataset may represent road centerlines, divided carriageways, digitized edges, or multiple representations. Summing features measures represented geometry, so two carriageway centerlines may legitimately count twice if the request is lane/roadway inventory rather than unique route distance.
- A 2D line length is not 3D distance. Elevation values in Z do not make GeoPandas/Shapely length a terrain-following length.
- A clipped road segment may intersect a region more than once or land on a shared boundary. Pick one consistent attribution convention, and test boundary-touching and multipart cases.

### Geographic equivalence check

Beyond arithmetic reconciliation, verify that grouped lengths count the same type of road and use the same geographic extent. Test a road crossing two administrative units, a boundary-following line, a pair of directed/parallel representations, a bridge crossing another road in 2D, and a multipart feature where those cases are relevant. These cases should demonstrate that regional attribution and deduplication match the stated inventory semantics. Explain any discrepancy between planar and ellipsoidal calculations using projection/geometry evidence rather than forcing two different distance models to agree. Report a scientifically reasonable precision level based on source quality.

## Verification checklist (use as diagnostics, not ceremony)

- **CRS:** Confirm source CRS is known and truthful; inspect area of use, bounds, target units, and study coverage. Ensure reprojection changed coordinates and CRS metadata together. Reject implausible transformed bounds.
- **Feature accounting:** Reconcile source count with included/excluded/null/empty/invalid/type counts. Preserve exclusion IDs and reasons. Check per-feature lengths are finite and nonnegative; inspect zero and extreme values on a map or against records.
- **Units and invariants:** Verify output units from CRS axis metadata or API documentation. Check `sum(per_feature_lengths)` equals ungrouped total and grouped sums (including all categories) within floating-point tolerance. For region clips, grouped totals should match the sum of clipped line lengths, not necessarily original road total if roads fall outside regions or are intentionally assigned once.
- **Independent spot checks:** Choose representative short/long and multipart features. Compare a projected result with an ellipsoidal geodesic calculation or trusted control, explain expected distortion, and check against the task's tolerance. A discrepancy is a prompt to inspect CRS, line interpretation, and vertices, not merely average the answers.
- **Grouping:** Check missing group keys, category counts, unexpected many-to-many spatial matches, and whether sums double-count shared or overlapping features.
- **Reproducibility:** Record input layer/source, feature filter, CRS identifiers (prefer authority/WKT), ellipsoid if used, unit conversions, relevant library versions, output precision, date, and processing choices.

## Common failure modes and expected outcomes

| Failure | Likely consequence | Better response |
|---|---|---|
| `.length` in EPSG:4326 | Values in degrees, not metres/kilometres | Project appropriately or calculate geodesic lengths |
| `set_crs` used to “reproject” | Coordinates unchanged but mislabeled | Recover true source CRS, then use `to_crs` |
| Arbitrary EPSG chosen from memory | Scale distortion or invalid area of use | Choose with extent, area of use, units, and accuracy in mind |
| Feet treated as metres | Systematic unit-scale error | Inspect axis unit and convert explicitly |
| Geodesic call on projected x/y | Nonsense distances | Transform to correct lon/lat and select matching ellipsoid |
| Full line length summed for every intersecting polygon | Duplicated regional totals | Use explicit whole-route allocation or clip and measure in-region parts |
| Nulls, duplicates, or overlaps silently removed | Untraceable change in inventory | Count, inspect, document and compare alternatives |
| Too many decimal places | False precision | Round final reporting to source/accuracy context |

A successful result is a traceable set of per-feature lengths and requested summaries, with explicit units, measurement model, inclusion and grouping rules, and checks that totals reconcile. If source CRS or network semantics cannot be established, state the ambiguity and provide only clearly bounded descriptive results; do not fabricate authoritative values.

## Decision rules and supporting evidence

### prefer-suitable-planar-crs

When: Roads are in a compact or regional extent and a defensible local projected CRS is available, with acceptable scale distortion for the task.

Action: Transform a copy of the GeoDataFrame to an appropriate projected CRS, then use geometry.length; confirm the projected CRS linear units and convert explicitly (for example, feet to metres if required). Use estimate_utm_crs only as a candidate for a local dataset, not as a universal answer. If accuracy is sensitive, broad-area, polar, or crosses projection zones, use a fit-for-purpose CRS or ellipsoidal geodesic measurement and compare controls.

Limits: Never use planar .length on longitude/latitude degrees as a road distance. CRS metadata must be trustworthy; to_crs transforms coordinates but cannot correct mislabeled coordinates. GeoPandas/Shapely planar length ignores Z. Reprojection transforms vertices and treats connecting segments as straight in source coordinates, so sparse/long segments and dateline or projection-boundary crossings may need densification or specialist handling.

Check: Inspect declared CRS, axis units, area of use, and total bounds; ensure study extent falls within selected CRS. Confirm measured outputs are finite/nonnegative and expressed in intended units. Spot-check representative short/long roads using an independent geodesic calculation or known control; quantify differences against task tolerance and inspect unusual crossing cases.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html), [GeoPandas 1.1.3+0.gf5fe3ff.dirty documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.estimate_utm_crs.html), [GeoPandas 0.10.1+0.gf9e1681.dirty documentation](https://geopandas.org/en/v0.10.1/docs/reference/api/geopandas.GeoDataFrame.to_crs.html)

### select-road-features-with-audit

When: A length request depends on selecting roads or handling null, empty, multipart, duplicated, or anomalous features.

Action: Define the feature inclusion rule from the requested road definition and available attributes; inspect geometry types and counts. Keep a per-feature length before any dissolve or overlay. Treat null/unknown and empty geometries separately, and report them rather than silently substituting zero or dropping them. Review duplicate candidates and invalid geometries; only repair/deduplicate after establishing intended network semantics and preserving an audit trail.

Limits: Geometry validity alone does not decide whether a feature is a road, a duplicate, a divided carriageway, overlapping representation, or an erroneous record. A multipart line length is the sum of its components; do not explode/dissolve unless the output requires it. Repairs may alter geometry or type. Do not interpret topological overlap as duplicate without domain evidence.

Check: Record source feature count, included count, null and empty count, geometry-type counts, excluded IDs/reasons, and any repair or duplicate policy. Check that line/multiline features have finite nonnegative lengths; inspect extreme values and compare totals with/without disputed records.

Sources: [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html), [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html)

### compute-geodesic-when-fit

When: A suitable local projected CRS is unavailable or its distortion is unacceptable; or task explicitly requests ellipsoidal/geodesic surface length.

Action: Use pyproj.Geod.geometry_length on line geometries whose coordinates have first been transformed into longitude/latitude on the intended geodetic datum; select the ellipsoid consistent with that datum. For GeoDataFrame data, transform to an appropriate geographic CRS (not set_crs) before applying, then document ellipsoid and units. Consider segment densification where source segments represent projected straight paths rather than geodesics.

Limits: Geodesic length is not automatically the right answer if source segments represent straight lines in a projected CRS or observed road shape with intermediate vertices; coordinate datum/axis order must be correct. It is not 3D road-surface length or network travel distance. In pyproj documentation, geometry_length returns metres; do not apply a metre conversion twice.

Check: Test a known geodesic control and one representative road; confirm coordinates are longitude/latitude, intended ellipsoid is used, and returned units are metres. Compare projected and geodesic results for sample features and explain differences in relation to projection distortion and line-segment interpretation.

Sources: [Geod - pyproj 3.7.2 documentation](https://pyproj4.github.io/pyproj/stable/api/geod.html), [Geod - pyproj 3.7.2 documentation](https://pyproj4.github.io/pyproj/stable/api/geod.html)

### aggregate-with-units-and-attribution

When: Per-feature road lengths need to be summarized by road attributes or administrative areas.

Action: Compute per-feature lengths first in one declared measurement model and unit. Aggregate the length column by requested attribute keys, explicitly retaining or excluding null keys. For regions, determine whole-feature assignment versus portion-in-region length: use a documented unique assignment criterion or intersect/clip linework with polygon boundaries and measure clipped segments. Audit spatial join multiplicity; reconcile grouped sums to the relevant per-feature or clipped-feature baseline.

Limits: Do not sum per-feature length multiple times due to many-to-many joins, overlapping polygons, duplicated roads, or unhandled shared-boundary cases. Do not compare totals in different units/CRSs or silently coerce missing group values. Regional allocation of whole roads is not the same statistic as road length physically inside each region.

Check: Check each feature ID occurs exactly as intended in the grouping table; report unmatched and multiple region matches. Confirm grouped totals reconcile with the included feature total for attribute groups, or with total clipped length for portion-in-region summaries. Validate units and missing-key handling.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html), [GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/v1.1.4/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### verify-measurements-and-report-limitations

When: Any road length result is being delivered, especially when CRS, geometry quality, spatial attribution, or accuracy is uncertain.

Action: Validate CRS and units, account for included/excluded features, inspect geometry anomalies and length outliers, reconcile per-feature and grouped totals, and independently spot-check representative features against a trusted geodesic calculation or control. Document source, CRS/ellipsoid, unit conversions, assumptions, processing and tolerances. If critical metadata are unknown, report bounded descriptive results or withhold claims requiring authoritative accuracy.

Limits: A passing script or internal sum invariant is not proof of geographic correctness. An independent geodesic check can differ because of projection distortion or segment interpretation. Numerical precision cannot overcome source-data positional uncertainty; do not imply surveying/legal accuracy unless supported.

Check: Run independent checks on selected controls; validate coordinate ranges, CRS units and area of use; test invariants with explicit inclusion universe; inspect unmatched/multiple region assignments. Preserve a reproducible audit record and state residual uncertainties.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html), [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- All executable checks were self-authored analytic and misuse cases; no independently supplied reference suite or external review was available.
- Tests validate helper behavior for CRS category/unit conversion, missing/empty geometry, and geometry type; they do not establish correct CRS selection, network semantics, projection suitability, or authoritative source accuracy.
- No unseen-task evaluation or measured comparison against a baseline was performed.
- The example EPSG:326xx is explicitly a placeholder and must be replaced after extent/area-of-use assessment.
