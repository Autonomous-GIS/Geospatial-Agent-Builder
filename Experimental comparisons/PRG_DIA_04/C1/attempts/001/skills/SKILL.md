# Spatial Relationship Management for Python GIS

## Purpose

Use this skill to identify, represent, persist, and verify spatial relationships between GIS features in Python. It applies to point-in-polygon assignment, adjacency, overlap analysis, distance-based matching, nearest-feature lookup, and construction of reusable relationship tables.

The goal is to produce relationships that are:

- Spatially correct for the intended question.
- Explicit about coordinate reference systems, predicates, and tolerances.
- Traceable to stable feature identifiers.
- Reproducible and verifiable.
- Suitable for downstream analysis, databases, or graph models.

## When to use this skill

Use this skill when asked to:

- Find which polygons contain, touch, overlap, or are near other features.
- Join attributes based on spatial location.
- Build tables linking features from different datasets.
- Identify nearest features or features within a distance.
- Compare geographic coverage or detect gaps and overlaps.
- Preserve spatial relationships for repeated use or downstream analysis.

First clarify the intended relationship if it is ambiguous. “Nearby,” “inside,” “adjacent,” and “overlapping” have different spatial meanings and should not be treated as interchangeable.

---

## Core concepts

### Geometry relationships

A spatial predicate evaluates the relationship between two geometries. Common predicates include:

| Predicate | Meaning | Typical use |
|---|---|---|
| `intersects` | Geometries share any point, including boundary contact | Broad candidate matching; overlap or touch checks |
| `within` | The first geometry lies entirely inside the second | Assign points to containing polygons |
| `contains` | The first geometry contains the second | Find points or features inside a container |
| `covers` / `covered_by` | Like contains/within, but includes boundary cases | Boundary-inclusive containment |
| `touches` | Geometries share boundary points but their interiors do not intersect | Polygon adjacency |
| `overlaps` | Geometries share some interior area, but neither fully contains the other | Partial polygon overlap |
| `crosses` | Geometries cross in a way that creates a lower-dimensional intersection | Line crossings and some network checks |
| `disjoint` | Geometries share no points | Separation; often more useful after candidate reduction |
| `dwithin` | Geometries are within a specified distance | Proximity searches |

Predicate details depend on geometry type and topological definitions. Test edge cases that matter to the task, especially features lying exactly on boundaries.

### Direction matters

Some predicates are directional:

- `point.within(polygon)` and `polygon.contains(point)` describe the same relationship.
- `polygon.within(point)` does not.
- `covers` and `covered_by` are also directional.
- `intersects` and `touches` are symmetric.

For GeoPandas spatial joins, the predicate is evaluated as **left geometry predicate right geometry**. Choose the join side and predicate accordingly. A reliable practice is to state the intended relationship in words before coding, for example: “each address point is within a service-area polygon.”

### Spatial join versus overlay

- Use a **spatial join** to associate features or attributes while retaining the input geometries. A join can produce multiple rows when a feature matches multiple features.
- Use an **overlay** when the output should contain the actual intersected, clipped, or differenced geometries. Common operations include intersection, union, difference, and symmetric difference.
- Use a **nearest join** when the task requires the closest candidate, not all candidates within an area.
- Use a **relationship table** when the goal is to store links between feature IDs rather than to create a new geometry layer.

### Relationships are often many-to-many

Do not assume one feature maps to exactly one other feature. A point on a shared boundary may match multiple polygons under a boundary-inclusive predicate. A polygon can intersect many other polygons. Preserve all valid matches unless the requirements explicitly call for a single match and define a tie-breaking rule.

---

## Recommended workflow

### 1. Define the relationship

Record:

- The left and right datasets.
- The meaning and direction of the relationship.
- The predicate or distance threshold.
- Whether boundary matches count.
- Whether multiple matches are allowed.
- What to do with unmatched features.
- Whether the output is a join, a geometry overlay, or a relationship table.

Do not silently resolve ambiguity by selecting the first match.

### 2. Read and inspect data

Check that both layers loaded and have usable geometries, identifiers, and CRS information.

```python
import geopandas as gpd

left = gpd.read_file("left.gpkg", layer="features")
right = gpd.read_file("right.gpkg", layer="features")

print(left.crs, right.crs)
print(left.shape, right.shape)
print(left.geometry.geom_type.value_counts(dropna=False))
print(right.geometry.geom_type.value_counts(dropna=False))
print(left.geometry.isna().sum(), right.geometry.isna().sum())
print(left.geometry.is_empty.sum(), right.geometry.is_empty.sum())
print(left.geometry.is_valid.sum(), right.geometry.is_valid.sum())
```

Use stable source identifiers, such as `parcel_id` or `site_id`. If none exist, create and persist an identifier before processing. Row order or a transient DataFrame index is not a durable identifier.

### 3. Confirm and harmonize coordinate reference systems

Spatial operations require compatible coordinate systems. Reproject one dataset to the other’s CRS before comparing geometries.

```python
if left.crs is None or right.crs is None:
    raise ValueError("Both layers must have a known CRS.")

if left.crs != right.crs:
    right = right.to_crs(left.crs)
```

A CRS assignment and a reprojection are different:

- `set_crs(...)` declares what the existing coordinates mean. Use it only when the CRS is known but missing or incorrectly recorded.
- `to_crs(...)` transforms coordinates from the current CRS to another CRS.

Do not use a geographic CRS such as longitude/latitude for planar distance or area calculations. Reproject to a suitable projected CRS for the location and purpose. For regional or global tasks, select an appropriate projection or use geodesic methods where necessary.

### 4. Check geometry quality

Invalid, empty, or missing geometries can cause incorrect or failed operations.

```python
bad = left.geometry.isna() | left.geometry.is_empty | ~left.geometry.is_valid
print("Problem geometries:", int(bad.sum()))
```

Repair only when appropriate, and retain an audit of what changed:

```python
left["geometry_original"] = left.geometry
left["geometry"] = left.geometry.make_valid()
```

`make_valid()` can change geometry types or return multipart or collection geometries. Check the resulting types and whether downstream operations accept them. `buffer(0)` is sometimes used as a repair workaround, but it can alter geometry and should not be applied blindly.

### 5. Use a spatial index or a GeoPandas operation

GeoPandas spatial joins and Shapely spatial operations generally use spatial indexing to reduce candidate comparisons. Prefer these over nested Python loops for ordinary datasets.

For very large data, consider a spatial database such as PostGIS, partitioning, spatial tiling, or a deliberate candidate-generation strategy.

### 6. Build the relationship output

Keep stable IDs and make the relationship explicit. For reusable results, prefer a long-form table with one row per related pair.

### 7. Verify results

Check counts, unmatched records, duplicates, geometry integrity, CRS, and representative examples. Do not treat “the code ran” as evidence that the relationship is correct.

---

## Implementation patterns

### Attribute association with a spatial join

Example: assign each address point to all service areas that contain it.

```python
# Ensure the identifier columns exist and are stable.
if "address_id" not in left.columns:
    raise ValueError("Expected stable address_id in left layer.")
if "area_id" not in right.columns:
    raise ValueError("Expected stable area_id in right layer.")

joined = gpd.sjoin(
    left[["address_id", "geometry"]],
    right[["area_id", "geometry"]],
    how="left",
    predicate="within",
)

# Keep a clean relationship table.
relationships = (
    joined.loc[joined["area_id"].notna(), ["address_id", "area_id"]]
    .drop_duplicates()
    .reset_index(drop=True)
)
```

Notes:

- The example uses `left` as the point layer and `right` as the polygon layer, so `within` means point-within-polygon.
- `how="left"` retains unmatched left-side features in the joined result. Unmatched rows have null right-side attributes.
- A spatial join may duplicate a left feature if it matches multiple right features.
- GeoPandas versions may retain index columns with names such as `index_right`. Do not use these generated indices as durable identifiers.

If boundary points should count as belonging to a polygon, test whether the installed spatial-index backend supports `covered_by` for the left geometry, or reverse the join and use `covers`. Confirm the boundary behavior with explicit test geometries.

### Polygon adjacency

For polygon adjacency, `touches` is often the appropriate predicate when shared boundaries count and area overlap does not.

```python
adjacency = gpd.sjoin(
    polygons[["polygon_id", "geometry"]],
    polygons[["polygon_id", "geometry"]].rename(
        columns={"polygon_id": "neighbor_id"}
    ),
    how="inner",
    predicate="touches",
)

pairs = (
    adjacency.loc[
        adjacency["polygon_id"] != adjacency["neighbor_id"],
        ["polygon_id", "neighbor_id"],
    ]
    .drop_duplicates()
)
```

This can produce both `(A, B)` and `(B, A)`. If the relationship is undirected, canonicalize pairs:

```python
pairs["id_1"] = pairs[["polygon_id", "neighbor_id"]].min(axis=1)
pairs["id_2"] = pairs[["polygon_id", "neighbor_id"]].max(axis=1)
pairs = pairs[["id_1", "id_2"]].drop_duplicates().reset_index(drop=True)
```

Do not use `intersects` for polygon adjacency without further checks: it also matches overlaps and containment.

### Proximity relationships

Use a projected CRS with appropriate linear units before computing planar distances.

For GeoPandas versions and spatial-index backends that support `dwithin`:

```python
distance = 500  # Units of the projected CRS, e.g. meters

nearby = gpd.sjoin(
    sites[["site_id", "geometry"]],
    assets[["asset_id", "geometry"]],
    how="inner",
    predicate="dwithin",
    distance=distance,
)
```

Check the installed GeoPandas and spatial-index capabilities before relying on this predicate. If unavailable, generate candidates using a suitable spatial index or buffers, then calculate and filter exact distances.

For only the nearest feature, use `sjoin_nearest`:

```python
nearest = gpd.sjoin_nearest(
    sites[["site_id", "geometry"]],
    assets[["asset_id", "geometry"]],
    how="left",
    max_distance=distance,
    distance_col="distance",
)
```

Nearest joins may return multiple equally near features. Define a tie policy if exactly one result is required. Avoid using “first row” as an undocumented tie-breaker.

### Geometry overlay

Use overlay when the actual shared or resulting geometry is needed.

```python
intersection = gpd.overlay(
    zones[["zone_id", "geometry"]],
    parcels[["parcel_id", "geometry"]],
    how="intersection",
    keep_geom_type=False,
)
```

`keep_geom_type` affects whether lower-dimensional results, such as line or point intersections, are retained. Choose it deliberately. Overlay may split features and produce many output geometries; this is expected when boundaries subdivide the inputs.

### Distance calculations

For point-to-feature or feature-to-feature distances, calculate distances only in a suitable projected CRS unless using an explicitly geodesic method.

```python
left_projected = left.to_crs("EPSG:32618")   # Example only; select for the data location.
right_projected = right.to_crs(left_projected.crs)

distance_value = left_projected.geometry.iloc[0].distance(
    right_projected.geometry.iloc[0]
)
```

The example CRS is not globally appropriate. Select a CRS suitable for the study area and required accuracy. Document the units and CRS alongside any distance threshold or output distance.

---

## Persisting relationship results

A durable relationship table should typically include:

- `source_id`: identifier from the first dataset.
- `target_id`: identifier from the second dataset.
- `relationship_type`: optional predicate or business relationship name.
- `distance`: optional measured distance and documented units.
- `created_at` or `run_id`: optional provenance fields.
- Source dataset versions or dates when reproducibility requires them.

Prefer a long-form table with one row per related pair over storing lists of IDs in a single cell.

Before writing the table:

```python
relationships = relationships.drop_duplicates(
    subset=["source_id", "target_id"]
)

if relationships[["source_id", "target_id"]].isna().any().any():
    raise ValueError("Relationship identifiers must not be null.")
```

Use an explicit output format and layer name. For spatial outputs, GeoPackage is often suitable for local interchange; a database is preferable when concurrent access, large-scale querying, or transactional updates are required. Preserve CRS and field types when writing.

---

## Common errors and how to avoid them

### Mismatched or missing CRS

**Symptom:** Results are empty, implausible, or distances are wildly wrong.  
**Cause:** Coordinates are compared in different CRSs, or a CRS is missing or misdeclared.  
**Action:** Verify CRS metadata and coordinate ranges. Reproject with `to_crs`; do not use `set_crs` as a substitute for transformation.

### Distance calculations in degrees

**Symptom:** A threshold such as `500` is used on longitude/latitude coordinates.  
**Cause:** The units are angular degrees, not meters.  
**Action:** Reproject to a suitable projected CRS or use geodesic distance calculations.

### Incorrect predicate direction

**Symptom:** A point-in-polygon query returns no matches despite apparent overlap.  
**Cause:** `within` or `contains` was applied in the wrong left/right direction.  
**Action:** Write the relation as `left_geometry.predicate(right_geometry)` and confirm the join orientation.

### Boundary cases omitted or duplicated

**Symptom:** Features on shared boundaries are unmatched or belong to two polygons.  
**Cause:** Strict containment excludes boundaries, while inclusive or intersecting predicates can match multiple polygons.  
**Action:** Define boundary policy, use the appropriate predicate, and implement an explicit tie or assignment rule if one polygon is required.

### Treating a spatial join as one-to-one

**Symptom:** Output has more rows than the left dataset.  
**Cause:** A left feature matched multiple right features.  
**Action:** Determine whether multiple matches are valid. If not, apply a documented rule such as smallest area, highest priority, nearest distance, or stable ID ordering.

### Using `intersects` as a synonym for adjacency

**Symptom:** Overlapping polygons are reported as neighbors.  
**Cause:** `intersects` includes shared boundaries, interior overlap, and containment.  
**Action:** Use `touches` for boundary adjacency, or calculate shared-boundary length when “adjacent” requires a minimum shared edge.

### Invalid or empty geometry

**Symptom:** Topology errors, missing matches, or unexpected geometry types.  
**Cause:** Invalid, empty, or null geometries.  
**Action:** Inspect and repair where appropriate; record changes and re-check validity after repair.

### Relying on generated row indices

**Symptom:** Relationships change after sorting or rewriting data.  
**Cause:** DataFrame row indices were treated as persistent feature IDs.  
**Action:** Use stable identifiers from the source data.

### Ignoring duplicate pairs

**Symptom:** The relationship table contains repeated links.  
**Cause:** Repeated input records, multi-part processing, or symmetric joins.  
**Action:** Define whether duplicates are meaningful; otherwise deduplicate using the pair of stable IDs.

### Assuming every installed version supports every predicate

**Symptom:** A predicate such as `dwithin`, `covers`, or `covered_by` is rejected.  
**Cause:** GeoPandas or the spatial-index backend does not support it.  
**Action:** Check package versions and supported predicates; upgrade if appropriate or use a compatible alternative.

---

## Verification checklist

### Input checks

- Both layers have a known CRS.
- CRS compatibility is confirmed before spatial operations.
- Stable, non-null identifiers exist.
- Null, empty, and invalid geometries are counted and handled.
- Geometry types are appropriate for the operation.

### Output checks

- The output predicate and distance threshold match the stated intent.
- The output CRS is correct and documented.
- Unmatched and multiply matched features are counted.
- Relationship pairs are unique where expected.
- Distance fields use known, documented units.
- Geometry outputs are valid where validity is required.
- Any geometry repair, filtering, or tie-breaking is recorded.

Example diagnostics:

```python
left_count = len(left)
matched_ids = relationships["source_id"].dropna().unique()
match_count = relationships.groupby("source_id").size()

print("Left features:", left_count)
print("Matched left features:", len(matched_ids))
print("Unmatched left features:", left_count - len(matched_ids))
print("Left features with multiple matches:", int((match_count > 1).sum()))
print("Relationship rows:", len(relationships))
```

### Spatial spot checks

For a sample of output pairs:

1. Retrieve the original geometries by stable ID.
2. Re-evaluate the intended predicate directly with Shapely or GeoPandas.
3. Inspect a map or export a sample for visual review.
4. Check edge cases: boundary points, tiny slivers, overlaps, multipart geometries, and equal-distance ties.

A direct predicate check can help verify a pair:

```python
from shapely import STRtree

# For a selected pair, use the original geometries rather than join indices.
left_geom = left.loc[left["source_id"] == selected_source_id, "geometry"].iloc[0]
right_geom = right.loc[right["target_id"] == selected_target_id, "geometry"].iloc[0]

assert left_geom.within(right_geom)  # Use the predicate intended by the task.
```

For non-strict boundary-inclusive relationships, verify the corresponding predicate, such as `covered_by` or `covers`, rather than changing the assertion to a looser test without explanation.

---

## Assumptions and limits

- Planar predicates operate on the supplied coordinate representation; they do not automatically account for Earth curvature.
- Spatial predicates describe geometric topology, not business rules. A GIS relationship may still require domain-specific filtering.
- Geometries may be generalized, outdated, or inaccurate. A geometrically valid match is not necessarily a real-world association.
- Boundary handling is a policy choice and should be explicit.
- Spatial joins can increase row counts and do not guarantee one-to-one matching.
- Spatial indexes accelerate candidate searches but do not replace exact predicate evaluation.
- Geographic distance and area accuracy depend on the selected CRS or geodesic method.

## Expected outcomes

A successful workflow produces one or more of:

- A spatially joined GeoDataFrame with documented match semantics.
- A relationship table containing stable feature-ID pairs.
- A nearest-match table with distances and a defined tie policy.
- An overlay layer containing actual intersection or difference geometries.
- Diagnostics describing unmatched features, multiple matches, geometry issues, CRS, and processing choices.

The result is ready for reuse only when its predicate, CRS, units, identifier scheme, boundary policy, and verification checks are documented.