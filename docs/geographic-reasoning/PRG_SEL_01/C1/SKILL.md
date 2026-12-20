# Scalable Vector Processing in Python GIS

## Purpose

Use this skill to plan, implement, and verify reliable vector-processing workflows in Python, especially when datasets are too large or complex for naïve in-memory processing.

The central rule is:

> **Reduce data before loading it, use spatial indexes to avoid unnecessary comparisons, and choose storage and execution tools that match the workload.**

This skill covers file-based and database workflows using GeoPandas, Shapely, Pyogrio, GDAL/OGR, GeoParquet, and PostGIS.

---

## 1. Core concepts

### 1.1 Vector data and geometry

Vector datasets contain features with:

- **Geometry:** points, lines, polygons, or geometry collections.
- **Attributes:** tabular properties associated with each feature.
- **Coordinate reference system (CRS):** the meaning and units of coordinate values.

A dataset can have a declared CRS that is wrong, missing, or inconsistent with another input. Never assume that matching coordinate values mean matching coordinate systems.

Common geometry operations include:

- **Selection:** retain features matching attribute or spatial conditions.
- **Spatial join:** associate features based on spatial relationships.
- **Overlay:** construct new geometries from intersections, unions, or differences.
- **Dissolve:** combine features by shared attribute values.
- **Buffer:** create distance-based geometries.
- **Reprojection:** transform coordinates between CRSs.
- **Validation or repair:** identify or correct malformed geometries.

Many of these operations create new geometries and can use substantially more memory than the input data.

### 1.2 Coordinate reference systems

- `set_crs(...)` assigns or corrects CRS metadata. It **does not** transform coordinates.
- `to_crs(...)` transforms coordinates into another CRS.
- Geographic CRSs usually use angular units. Do not treat their coordinates as planar metres.
- Distance, length, area, and buffering require a suitable projected CRS when planar measurements are intended.
- For regional work, choose an appropriate local or regional projected CRS. For broad or global work, choose a method appropriate to the analysis; a single planar CRS may not be suitable.

Verify CRS before every cross-layer spatial operation:

```python
if left.crs is None or right.crs is None:
    raise ValueError("Both inputs must have a known CRS")

right = right.to_crs(left.crs)
```

A bounding box used for filtering must be in the coordinate system expected by the reader or spatial index.

### 1.3 Exact operations and candidate filtering

Spatial indexes accelerate work by finding **candidate** features whose bounding boxes overlap. They do not, by themselves, establish that geometries intersect.

A typical spatial workflow is:

1. Use a spatial index or storage-level filter to find candidates.
2. Apply the exact geometry predicate to those candidates.

Libraries such as GeoPandas often perform both stages automatically for supported operations. For custom code, do not mistake bounding-box overlap for an exact spatial relationship.

---

## 2. Choose the right execution strategy

| Workload | Recommended approach |
|---|---|
| Small data that comfortably fits memory | GeoPandas and Shapely |
| Large files with a selective spatial or attribute filter | Filter while reading with Pyogrio/GDAL |
| Large sequential transforms with independent chunks | Read and process bounded chunks |
| Repeated queries, joins, or updates on large data | PostGIS or another spatial database |
| Large analytical datasets with columnar access | GeoParquet, optionally partitioned |
| Very large or distributed workloads | Database query engine or distributed system after assessing partitioning and operation semantics |

“Fits in memory” means the full processing workload fits, not merely the input file. Joins, overlays, copies, temporary arrays, and output construction can multiply memory use.

Do not introduce distributed processing by default. First check whether pushdown, indexing, chunking, and a suitable storage format solve the problem more simply.

---

## 3. Inspect inputs before processing

Inspect each input’s:

- CRS
- Geometry type or geometry-type mix
- Feature count
- Attribute columns and types
- Extent or bounds
- Null and empty geometries
- Geometry validity
- Storage format and driver
- Whether IDs are unique and stable

Example:

```python
import pyogrio

info = pyogrio.read_info("input.gpkg")
print(info)
```

For GeoPandas data already loaded:

```python
print(gdf.crs)
print(gdf.geometry.geom_type.value_counts(dropna=False))
print(gdf.geometry.isna().sum())
print(gdf.geometry.is_empty.sum())
print((~gdf.geometry.is_valid).sum())
```

Use metadata inspection where possible before reading full geometry and attribute arrays.

---

## 4. Read efficiently

### 4.1 Prefer selective reads

Use the earliest available filter to reduce I/O and memory:

1. Database `WHERE` clause or SQL query.
2. File-driver attribute filter.
3. Bounding-box filter.
4. Column selection.
5. In-memory filtering.

Example with Pyogrio:

```python
import pyogrio

gdf = pyogrio.read_dataframe(
    "large.gpkg",
    layer="features",
    columns=["feature_id", "class"],
    bbox=(xmin, ymin, xmax, ymax),
    where="class = 'target'",
    use_arrow=True,
)
```

The exact filtering support depends on the file format and driver. Confirm that a requested filter is applied by the reader rather than assuming it is.

For spatial filtering, the bounding box is a coarse filter. If exact geometry intersection is required, apply the exact predicate afterward:

```python
from shapely.geometry import box

region = box(xmin, ymin, xmax, ymax)
selected = gdf[gdf.geometry.intersects(region)]
```

Ensure the bounds and `region` use the same CRS as the geometries.

### 4.2 Use efficient formats and engines

- **GeoPackage:** useful for portable single-file vector storage and modest editing workflows.
- **GeoParquet:** useful for columnar analytical workflows and selective attribute reads. Support for spatial metadata and filtering depends on the software stack.
- **FlatGeobuf:** useful in some workflows requiring spatially indexed, portable vector files.
- **PostGIS:** useful for large, repeated, concurrent, or relational spatial workflows.
- **Shapefile:** has field-name, type, encoding, and size limitations; avoid as a general-purpose analytical format when alternatives are available.

For GeoPandas file I/O, Pyogrio is often a fast option:

```python
import geopandas as gpd

gdf = gpd.read_file("input.gpkg", engine="pyogrio")
```

Use Arrow-backed reading where supported and beneficial. Benchmark representative data; performance depends on driver, geometry complexity, filters, storage, and environment.

### 4.3 Avoid unnecessary columns and geometry copies

Read only needed attributes. Drop large or unused columns before joins and transformations. Avoid repeatedly copying entire GeoDataFrames when a filtered or projected subset will suffice.

---

## 5. Process in bounded chunks when operations are independent

Chunking is appropriate when each feature or chunk can be processed without needing a complete global view—for example, attribute transformations, per-feature geometry calculations, or independent filtering.

Example using Pyogrio sequential reads:

```python
import pyogrio

path = "large.gpkg"
layer = "features"
chunk_size = 100_000
offset = 0

while True:
    chunk = pyogrio.read_dataframe(
        path,
        layer=layer,
        skip_features=offset,
        max_features=chunk_size,
        use_arrow=True,
    )
    if chunk.empty:
        break

    # Apply an operation that is valid independently per chunk.
    chunk = chunk[chunk["status"] == "active"]

    # Write to a distinct output part, or use a storage system
    # with a documented append/transaction strategy.
    chunk.to_parquet(f"output/part-{offset:012d}.parquet")

    offset += len(chunk)
```

Important constraints:

- `skip_features` may be slow for some drivers because later chunks can require scanning earlier records.
- Offset-based chunking is unsafe if the source changes during the run.
- For databases, prefer keyset pagination using a stable unique key rather than large offsets.
- Write chunks to distinct files or use a deliberate append strategy. Do not assume repeated writes safely append.
- Keep a manifest or log of completed chunks so a long job can be resumed and audited.

### Operations that are not automatically chunk-safe

Chunking by arbitrary row ranges can change results for:

- Global dissolve or union.
- Duplicate detection across the entire dataset.
- Spatial joins where candidate features can lie in different chunks.
- Clustering or connected-component analysis.
- Statistics requiring global aggregation.
- Topology operations involving features across chunk boundaries.

For these tasks, use spatial partitioning with overlap and reconciliation, a database, or an algorithm explicitly designed for distributed/global processing. Define how cross-partition results are reconciled before implementing the workflow.

---

## 6. Use spatial indexes effectively

### 6.1 GeoPandas spatial joins

GeoPandas `sjoin` uses spatial indexing where available:

```python
import geopandas as gpd

if points.crs != polygons.crs:
    polygons = polygons.to_crs(points.crs)

joined = gpd.sjoin(
    points,
    polygons[["zone_id", "geometry"]],
    how="left",
    predicate="within",
)
```

Choose predicates according to the question:

- `within`: a geometry is inside another; boundary behavior is excluded for points on polygon boundaries.
- `contains`: inverse of `within`; boundary behavior is likewise important.
- `covered_by` / `covers`: includes boundary points where supported.
- `intersects`: any shared portion, including touching boundaries.
- `dwithin`: distance threshold where supported; use a suitable CRS and confirm units.

The result can contain multiple rows per input feature if it matches multiple features. Check and handle this intentionally; do not silently assume one-to-one matching.

### 6.2 Custom candidate searches with Shapely

Shapely 2 `STRtree` can return candidate indices for exact testing:

```python
import numpy as np
from shapely import STRtree

tree = STRtree(target_geometries)
candidate_indices = tree.query(source_geometry)

matches = [
    i for i in candidate_indices
    if source_geometry.intersects(target_geometries[i])
]
```

Shapely 2 tree behavior and APIs differ from older Shapely versions. Confirm the installed version before adapting examples, especially if using predicates or array-based queries.

Use one spatial tree for repeated queries against an unchanged target set. Rebuilding the index for every input feature defeats much of its benefit.

### 6.3 Spatial index limitations

- Indexes operate on geometry bounds, so large or irregular geometries can produce many false candidates.
- Invalid geometries may cause unexpected predicate behavior or errors.
- An index does not remove the need to apply the correct exact predicate.
- Reprojection can change geometry bounds; build or query indexes in the same CRS.
- Spatial indexing reduces unnecessary comparisons but does not guarantee low memory use if the candidate set is large.

---

## 7. Perform geometry operations safely

### 7.1 Check validity before topology-heavy operations

Invalid polygons can cause failures or unexpected results in intersections, unions, buffers, and overlays.

```python
invalid = gdf[~gdf.geometry.is_valid]
```

Repair only when appropriate for the data and task. In Shapely 2, `make_valid` is available:

```python
import shapely

gdf["geometry"] = shapely.make_valid(gdf.geometry.array)
```

A repair can change geometry type, split a polygon into multiple parts, or produce geometry collections. After repair, inspect geometry types, empty results, and feature semantics. Do not treat repair as a harmless formatting step.

### 7.2 Control precision deliberately

Floating-point coordinates can create slivers or near-duplicate boundaries. Precision reduction may help, but it changes geometries. Choose a precision based on source accuracy and intended output scale; document and validate the choice.

Avoid arbitrary rounding of coordinates as a substitute for a geometry-precision strategy.

### 7.3 Manage geometry type changes

Operations can produce:

- `MultiPolygon` instead of `Polygon`
- `GeometryCollection`
- Empty geometries
- Multipart results
- Different geometry types in one layer

Check output types against the target format and downstream requirements. If extracting parts or converting types, preserve feature IDs and attributes with an explicit policy.

### 7.4 Buffer and measurement units

Buffer distances use the units of the coordinate system in planar operations. Reproject to a suitable CRS before buffering in metres or calculating planar area and length. For large geographic areas, select an appropriate geodesic or regional method instead of assuming planar measurements are adequate.

---

## 8. Use databases for large or repeated workloads

PostGIS is often preferable when data is too large for reliable in-memory processing, multiple users need access, or the same spatial predicates are run repeatedly.

Typical setup:

```sql
CREATE INDEX features_geom_gix
ON features
USING GIST (geom);

ANALYZE features;
```

Example query:

```sql
SELECT a.id, b.zone_id
FROM observations AS a
JOIN zones AS b
  ON ST_Intersects(a.geom, b.geom)
WHERE a.status = 'active';
```

For performance:

- Filter attributes before expensive spatial operations when possible.
- Ensure geometry columns have compatible SRIDs.
- Create spatial indexes and refresh statistics.
- Inspect query plans with `EXPLAIN` or `EXPLAIN ANALYZE`.
- Avoid fetching all rows into Python when the database can filter, join, aggregate, or export the result.
- Consider transaction size and database resource limits for large writes.

Use `ST_Transform` to transform coordinates; `ST_SetSRID` only assigns metadata, like GeoPandas `set_crs`.

---

## 9. Write outputs deliberately

Choose an output format based on intended use, not merely convenience.

- Preserve CRS and geometry types.
- Use stable, unique identifiers when needed.
- Avoid lossy field-name or field-type conversions.
- Prefer GeoParquet or a spatial database for analytical workflows where appropriate.
- Use GeoPackage or another suitable format for portable interchange.
- Write to a temporary path first when partial output would be misleading, then validate and publish the completed result.
- For chunked outputs, record part names, schemas, CRS, row counts, and processing status.

Inspect output metadata after writing. A file being created successfully does not prove that the CRS, schema, geometry types, or feature count are correct.

---

## 10. Common errors and how to prevent them

### CRS mistakes

**Symptoms:** empty joins, implausible distances, misplaced output, or huge buffers.

**Prevention:** inspect CRS, compare CRSs before operations, transform with `to_crs`/`ST_Transform`, and verify extents afterward. Do not use `set_crs` as reprojection.

### Wrong predicate

**Symptoms:** missing boundary features, duplicate matches, or unexpected matches.

**Prevention:** translate the analytical question into a precise predicate and test representative boundary cases. Distinguish `intersects`, `within`, and boundary-inclusive predicates.

### Bounding-box filtering treated as exact

**Symptoms:** output includes features that do not actually intersect the requested area.

**Prevention:** apply an exact geometry predicate after the bounding-box prefilter.

### Memory exhaustion

**Symptoms:** process termination, swapping, or extreme slowdowns.

**Prevention:** push filters into the reader or database, read fewer columns, chunk independent operations, avoid unnecessary copies, and estimate output and intermediate sizes.

### Invalid geometries

**Symptoms:** topology exceptions, missing results, or inconsistent overlay output.

**Prevention:** inspect validity, repair only under an explicit policy, and verify types and counts after repair.

### Unintended many-to-many joins

**Symptoms:** output row count is unexpectedly large.

**Prevention:** calculate or inspect match counts per input feature; define a rule for multiple matches, such as retaining all, selecting by priority, or reporting ambiguity.

### Schema and format limitations

**Symptoms:** truncated field names, changed types, dropped attributes, or write failures.

**Prevention:** choose an appropriate output format, inspect the driver’s constraints, and validate the written schema.

### Chunk boundaries alter global results

**Symptoms:** missed joins, duplicated dissolve results, or inconsistent aggregates.

**Prevention:** determine whether the operation is globally dependent. Use spatial partitioning with halos and reconciliation, a database, or a global algorithm when necessary.

---

## 11. Verify correctness

Verification should test both **data integrity** and **analytical meaning**.

### 11.1 Basic integrity checks

For input and output, compare:

- Feature counts and expected count changes.
- CRS and bounds.
- Geometry null, empty, and invalid counts.
- Geometry-type distributions.
- Attribute schema and key uniqueness.
- Duplicate IDs or unexpected duplicate matches.

Example:

```python
def summarize(gdf):
    return {
        "rows": len(gdf),
        "crs": str(gdf.crs),
        "bounds": tuple(gdf.total_bounds),
        "null_geometries": int(gdf.geometry.isna().sum()),
        "empty_geometries": int(gdf.geometry.is_empty.sum()),
        "invalid_geometries": int((~gdf.geometry.is_valid).sum()),
        "types": gdf.geometry.geom_type.value_counts(dropna=False).to_dict(),
    }
```

### 11.2 Operation-specific checks

- **Filter:** confirm a sample of included and excluded features satisfies the predicate.
- **Spatial join:** inspect match-count distributions; test known boundary and non-boundary cases.
- **Overlay:** check expected area relationships and investigate slivers or empty results.
- **Dissolve:** verify group counts and compare aggregate area or length where meaningful.
- **Buffer:** test representative distances and confirm CRS units.
- **Reprojection:** confirm the target CRS and check that transformed bounds are plausible.
- **Chunked processing:** reconcile per-chunk input and output counts with totals; verify no chunks were omitted or duplicated.
- **Database queries:** inspect query plans and compare a small sample with an independent Python result.

### 11.3 Independent checks

For high-impact workflows, compare a manageable sample against an independent method or trusted reference. For example, compare a database spatial join with a GeoPandas join on a small subset after aligning CRS, predicate, and boundary semantics.

A plausible map alone is not proof of correctness.

---

## 12. Recommended agent workflow

1. **Clarify the analytical question.** Identify the exact predicate, measurement units, output schema, and expected cardinality.
2. **Inspect inputs.** Check CRS, geometry validity, schema, extent, storage, and stable IDs.
3. **Select a strategy.** Choose in-memory, pushdown filtering, chunking, database, or partitioned processing based on workload and operation dependencies.
4. **Reduce work early.** Filter rows, columns, and spatial extent before expensive processing.
5. **Implement with explicit semantics.** Make CRS transformations, predicate choice, geometry repair policy, and multiple-match behavior clear.
6. **Write safely.** Use an appropriate format, stable output schema, temporary outputs where practical, and resumable chunk tracking for long jobs.
7. **Verify.** Check counts, CRS, bounds, geometry health, schema, and operation-specific invariants.
8. **Report assumptions and limitations.** State what was processed, which predicates and CRS were used, what checks passed, and any known caveats.

---

## 13. Assumptions and environment notes

- Code examples assume modern GeoPandas, Shapely 2, and Pyogrio where those packages are used.
- Driver capabilities, Arrow support, filtering behavior, and append semantics vary by format and installed library versions.
- Check package versions and test the chosen I/O path on a small representative sample before launching a large run.
- Spatial operations are planar unless explicitly implemented otherwise; units and distortion depend on the CRS.
- Geometry repair, precision reduction, reprojection, and format conversion can alter data. Treat them as analytical decisions and record them.
