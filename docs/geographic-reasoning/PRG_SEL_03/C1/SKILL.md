# Python GIS Skill: Vector Spatial Extraction

## Purpose

Use this skill to select, assign, or cut vector features according to their spatial relationship to other geometries. It covers feature selection, spatial joins, clipping, overlay intersections, distance-based extraction, and result validation using Python, GeoPandas, and Shapely.

The key distinction is:

- **Select features:** Keep original features that satisfy a spatial condition. Their geometries are not cut.
- **Spatial join:** Keep features and attach attributes from spatially matching features. One input feature may appear multiple times.
- **Clip or intersection:** Cut geometries to the overlapping area. Output geometries may be smaller or split into multiple parts.

Choose the operation based on the desired output, not just on the name of the task.

---

## Core concepts

### Coordinate reference systems

Spatial operations require coordinates that mean the same thing in both inputs.

- Confirm that both layers have a defined CRS and that their CRS values match before joining, clipping, or overlaying.
- Use `to_crs()` to transform coordinates.
- Use `set_crs()` only to assign a CRS when the coordinates are already known to be in that CRS. It does not transform coordinates.
- For area, distance, or buffering, use an appropriate projected CRS whose units are suitable for the study area. Geographic CRS coordinates are typically in degrees, not meters.

### Spatial predicates

Predicates define the relationship being tested. Their boundary behavior matters.

| Predicate | Meaning | Typical use |
|---|---|---|
| `intersects` | Geometries share any point, including boundaries | General overlap selection |
| `within` | Left geometry lies inside the right geometry; boundary-only contact does not count | Features strictly inside a zone |
| `contains` | Left geometry contains the right geometry; boundary-only contact does not count | Inverse of `within` |
| `covers` / `covered_by` | Like contains / within, but boundary points count | Boundary-inclusive containment, when supported |
| `touches` | Geometries share boundary points but interiors do not overlap | Adjacent features |
| `crosses` | Geometries cross in a way that produces a lower-dimensional intersection | Lines crossing polygons or other lines |
| `overlaps` | Same-dimensional geometries partially overlap, with neither wholly containing the other | Partial overlaps |

Predicate direction matters. In a spatial join, the predicate is evaluated from the left input geometry to the right input geometry. For example, `points` joined to `polygons` using `within` tests whether each point is within a polygon.

Check predicate support with `gdf.sindex.valid_query_predicates`, especially when using predicates such as `covered_by` or `dwithin`.

### Spatial index

GeoPandas uses a spatial index to find likely matches efficiently. It first identifies candidate pairs based on bounding boxes, then applies the exact geometric predicate. A bounding-box match alone is **not** proof of a spatial match.

### Geometry validity and precision

Invalid geometries can cause predicates, clipping, or overlays to fail or return unexpected results. Coordinate precision, slivers, and nearly coincident boundaries can also affect results. Inspect and repair geometry only when appropriate; do not silently change source geometry without documenting the decision.

---

## Choose the right operation

| Goal | Recommended operation | What the output means |
|---|---|---|
| Keep source features that match at least one zone | `sjoin` followed by unique source IDs, or a spatial mask | Original source geometries and attributes |
| Attach zone attributes to each source feature | `gpd.sjoin` | Source geometry plus matching attributes; multiple rows can result |
| Keep only geometry inside a study area | `gpd.clip` | Geometry cut to the mask |
| Create explicit overlap pieces with attributes from both layers | `gpd.overlay(..., how="intersection")` | New intersection geometries and attributes from both inputs |
| Select features within a distance | `dwithin` join where supported, or buffer then intersect | Features meeting a distance threshold |
| Find the nearest feature | `gpd.sjoin_nearest` | Nearest match; ties can produce multiple rows |

If a source feature intersects several zones, a spatial join may produce several rows for that feature. If the goal is just to retain the feature once, deduplicate using a stable source ID.

---

## Standard workflow

1. **Clarify the intended result.** Decide whether to select features, attach attributes, or cut geometries.
2. **Inspect inputs.** Check layer names, geometry types, CRS, feature counts, null geometries, and invalid geometries.
3. **Align CRSs.** Reproject one layer to the other’s CRS. Use an appropriate projected CRS for distance or area work.
4. **Choose the predicate or operation.** Decide whether boundary contact should count and whether partial geometries should be retained.
5. **Run the extraction.** Use a spatial index-backed operation where practical.
6. **Check output semantics.** Look for duplicate matches, changed geometry types, empty or null geometries, and unexpected counts.
7. **Validate spatially.** Test the result against the intended predicate or mask and inspect representative features.
8. **Save and read back.** Write to a format that preserves the required geometry and attributes, then verify the saved output.

---

## Implementation patterns

### Load and inspect vector data

GeoPackage is generally a good choice for outputs because it supports multiple layers and avoids many Shapefile limitations. For large inputs, GeoPandas can use Pyogrio when installed.

```python
import geopandas as gpd

source = gpd.read_file("source.gpkg", layer="features")
zones = gpd.read_file("zones.gpkg", layer="study_areas")

print("Source:", len(source), source.crs, source.geom_type.value_counts(dropna=False))
print("Zones:", len(zones), zones.crs, zones.geom_type.value_counts(dropna=False))

if source.crs is None or zones.crs is None:
    raise ValueError("Both input layers must have a known CRS.")

if source.crs != zones.crs:
    zones = zones.to_crs(source.crs)
```

Do not infer or assign a CRS solely because the coordinates look plausible. Confirm it from authoritative metadata or the data provider.

### Select source features that match any zone

Use this when the output should retain whole source geometries and attributes, with each source feature returned only once.

```python
import geopandas as gpd

# Preserve a stable business key if one exists. Resetting the index avoids
# ambiguity when the input has duplicate index values.
src = source.copy().reset_index(drop=True)
mask = zones.copy().reset_index(drop=True)

if src.crs is None or mask.crs is None:
    raise ValueError("Both inputs must have a known CRS.")
if src.crs != mask.crs:
    mask = mask.to_crs(src.crs)

temporary_id = "_extract_source_id"
if temporary_id in src.columns:
    raise ValueError(f"Rename or remove the reserved column {temporary_id!r}.")

src[temporary_id] = range(len(src))

matches = gpd.sjoin(
    src,
    mask[["geometry"]],
    how="inner",
    predicate="intersects",
)

matched_ids = matches[temporary_id].unique()
selected = src.loc[src[temporary_id].isin(matched_ids)].drop(columns=temporary_id)
```

Replace `intersects` with the appropriate predicate when boundary behavior or containment matters. If zone attributes are required, include them in the right-hand input to the join. Give fields distinct names before joining if both inputs contain overlapping attribute names.

### Attach matching zone attributes

Use a spatial join when the output needs attributes from both datasets.

```python
joined = gpd.sjoin(
    source,
    zones[["zone_name", "geometry"]],
    how="inner",
    predicate="intersects",
)
```

An `inner` join returns only matching source-zone pairs. A `left` join retains unmatched left-hand features with missing right-hand attributes. If one source feature matches multiple zones, it appears once per match. Decide whether that duplication is meaningful or whether the result should be aggregated or deduplicated.

### Clip geometries to a mask

Use clipping when geometries must be limited to the study area.

```python
clipped = gpd.clip(source, zones)
```

Clipping creates geometries restricted to the mask. Features outside the mask are dropped; partially overlapping features are cut. A clipped output can contain geometry types different from the input or multipart geometries. Inspect the output before imposing a geometry-type filter.

### Create explicit intersection pieces

Use `overlay` when the output needs the geometry of each overlap along with attributes from both inputs.

```python
intersection = gpd.overlay(
    source,
    zones,
    how="intersection",
    keep_geom_type=False,
)
```

`overlay` can produce multiple output pieces from a single input feature. Choose `keep_geom_type` deliberately: setting it to `True` can drop results whose geometry type differs from the input type, such as line or point intersections created from polygon operations.

### Select features within a distance

Distance values are expressed in CRS units. Reproject to a suitable projected CRS before applying a meter-based distance.

Where supported by the GeoPandas version and spatial index, a distance predicate can be used:

```python
nearby = gpd.sjoin(
    source_projected,
    zones_projected[["geometry"]],
    how="inner",
    predicate="dwithin",
    distance=500,  # CRS units, such as meters
)
```

If `dwithin` is unavailable, buffer the zones in a projected CRS and use `intersects`:

```python
buffered_zones = zones_projected.copy()
buffered_zones["geometry"] = buffered_zones.geometry.buffer(500)

nearby = gpd.sjoin(
    source_projected,
    buffered_zones[["geometry"]],
    how="inner",
    predicate="intersects",
)
```

A buffer approximates a distance area according to the geometry engine’s planar calculations. Choose an appropriate projection and document the distance units and buffer assumptions.

### Find the nearest feature

Use nearest joins when each feature should be associated with its closest candidate rather than every intersecting candidate.

```python
nearest = gpd.sjoin_nearest(
    source_projected,
    zones_projected[["zone_name", "geometry"]],
    how="left",
    max_distance=5000,  # CRS units
    distance_col="distance",
)
```

Nearest joins can return multiple rows when there are ties. A `max_distance` restricts the search; without it, even distant features may receive a nearest match. Use a suitable projected CRS for meaningful planar distances.

---

## Geometry handling guidance

- **Null and empty geometries:** Identify them before processing. Decide whether to exclude, repair, or report them; do not treat them as ordinary non-matches without noting the exclusion.
- **Invalid geometries:** Check with `gdf.geometry.is_valid`. If repair is justified, use a supported repair method such as `make_valid`, record how many geometries were changed, and recheck the resulting geometry types. Repair can split or alter geometries.
- **Do not use `buffer(0)` as an automatic universal repair.** It can change geometry and may not produce the intended result.
- **Multipart output:** Clipping and overlay can create multipart features. Keep them if they are valid for the task, or explicitly explode them if one row per part is required.
- **Mixed geometry output:** Overlay operations can create mixed types. Inspect `geom_type` and filter only when the requested deliverable requires a particular type.
- **Z coordinates:** Many planar operations do not use elevation for topology. Do not assume 3D-aware spatial extraction unless the processing library explicitly supports it.

---

## Performance guidance

- Use spatial joins, clipping, and overlay instead of nested Python loops over every pair of features.
- Read only required layers and columns when possible. Some formats and drivers allow attribute or spatial filters during reading.
- For very large datasets, consider bounding-box filtering as a coarse prefilter, then apply the exact spatial operation. A bounding-box-only result is not an exact extraction.
- Keep the right-hand layer of a join limited to needed attributes to reduce memory use.
- Check for a usable spatial index and compatible geometry libraries. If performance is unexpectedly poor, verify that a spatial index is available and that the operation is not being run in a Python-level pairwise loop.
- For large outputs, consider writing in batches or using a database-backed workflow, while preserving stable IDs and validation checks.

---

## Common errors and how to avoid them

| Error | Why it matters | Prevention |
|---|---|---|
| Inputs have different CRSs | Coordinates are compared as if they shared one coordinate space | Check CRS and use `to_crs()` before the operation |
| CRS is missing or incorrectly assigned | Results can be displaced or meaningless | Confirm CRS metadata; use `set_crs()` only when the existing coordinate values are known |
| Buffer or distance is calculated in degrees | The threshold is not in meters and varies geographically | Reproject to a suitable projected CRS first |
| Wrong predicate or reversed predicate direction | Features may be omitted or included unexpectedly | State the left and right layers and verify the boundary semantics |
| Using `sjoin` when clipped geometry is required | The output keeps full source geometries | Use `clip` or `overlay` |
| Assuming a spatial join has one row per source | Multiple spatial matches create duplicate source rows | Deduplicate by a stable source identifier or explicitly resolve multiple matches |
| Treating bounding-box matches as exact | Bounding boxes can overlap when geometries do not | Use an exact predicate after candidate filtering |
| Invalid geometries cause failures or topology artifacts | Predicates and overlays may error or behave unexpectedly | Inspect validity and repair only with a documented policy |
| `within` excludes boundary-only matches | A point or feature on a zone boundary may not be counted | Use a boundary-inclusive predicate when supported, or explicitly define a boundary policy |
| Overlay drops unexpected geometry types | Geometry-type filtering may remove valid lower-dimensional intersections | Set and validate `keep_geom_type` deliberately |
| Writing to Shapefile loses information | Field names, types, CRS metadata, and geometry support are limited | Prefer GeoPackage or another suitable format |
| Relying on an unnamed index as a unique ID | Index values may be duplicated or changed during processing | Use a stable key or create a temporary unique row ID |

---

## Verification and quality assurance

Validate both the operation and the saved artifact.

### Basic checks

```python
assert selected.crs == source.crs
assert selected.geometry.notna().all()
assert (~selected.geometry.is_empty).all()

print("Output features:", len(selected))
print("Geometry types:", selected.geom_type.value_counts(dropna=False))
```

Adapt these checks when null or empty geometries are an expected part of the source.

### Check selection semantics

For selection-only results, confirm that each output feature satisfies the intended predicate against at least one zone. Sample a few features and check them directly with Shapely or GeoPandas. For large datasets, use a second spatial join or another independent check on a representative sample.

Also verify that the output contains only source IDs. This helps detect accidental creation of new features or loss of source records.

### Check clipped or intersected geometries

For a clip result:

- Confirm that the output CRS matches the inputs.
- Check that geometries are non-empty and valid, or document expected exceptions.
- Confirm that output geometries lie within or on the mask, allowing a small tolerance where coordinate precision requires it.
- Compare output counts with the number of input features that could intersect the mask. Clipping may create more rows only if the workflow explicitly splits or explodes geometries.
- Inspect small slivers, unexpected multipart geometries, and geometry-type changes.

For area-based checks, use a suitable projected CRS. Small nonzero areas or lengths outside a mask may result from numerical precision; define and document an appropriate tolerance rather than requiring exact floating-point equality.

### Check spatial joins

- Count distinct source IDs as well as total joined rows.
- Identify source IDs with more than one match and decide whether those matches are expected.
- Check unmatched records for a left join.
- Confirm that any joined zone attributes correspond to the intended spatial relationship.

### Check the saved output

Write to an explicit layer and format:

```python
selected.to_file(
    "extracted.gpkg",
    layer="selected_features",
    driver="GPKG",
    index=False,
)
```

Read the output back and compare key properties:

```python
check = gpd.read_file("extracted.gpkg", layer="selected_features")

assert check.crs == selected.crs
assert len(check) == len(selected)
assert list(check.columns) == list(selected.columns)
```

Also verify that expected identifiers, attribute types, geometry types, and spatial bounds survived serialization. For critical deliverables, compare key counts and attributes before and after writing.

---

## Assumptions to state in deliverables

Document assumptions that can change the result:

- The CRS and units used for each operation.
- The predicate used and whether boundary contact counts.
- Whether the result contains original features, clipped geometries, or one row per spatial match.
- How multiple matches are handled.
- How null, empty, invalid, and mixed-type geometries are handled.
- Any distance, buffer, area, or numerical tolerance used.
- Any filtering, repair, reprojection, or geometry-type conversion applied.

A correct extraction is one whose output matches the stated spatial rule and output semantics—not merely one that runs without error.