---
name: tiled-vector-processing
description: Reusable guidance for designing, implementing, and validating tiled vector-data workflows in Python GIS.
---

# Tiled Vector Processing in Python

## Purpose

Use this skill to plan, implement, review, or troubleshoot workflows that divide vector data into spatial tiles for processing. The goal is to make processing scalable without silently changing the meaning of the result.

“Tiled vector processing” can mean either:

1. **Spatially partitioning vector features** so they can be processed in manageable batches or in parallel.
2. **Producing vector map tiles**, commonly Mapbox Vector Tiles (MVT), for display.

These tasks overlap in some implementation details but have different output semantics. Establish which one is intended before choosing a workflow.

## Core rule

A tiled workflow should produce the same result as the corresponding non-tiled workflow, except for explicitly intended differences such as clipping features to tile bounds, quantizing coordinates for MVT, or retaining tile fragments instead of merged features.

Before processing, define:

- The operation and its exact semantics.
- The working CRS and units.
- What a “tile” means: assignment, clipping, or output partition.
- Whether features crossing tile boundaries may be duplicated or fragmented.
- How boundary-touching features are treated.
- Whether results must be merged back into whole features.
- The acceptable geometric and numeric tolerances.

If these are unspecified, ask for clarification or document reasonable assumptions.

---

## 1. Identify the processing model

### Feature partitioning

Each feature is assigned to a tile, usually by a stable rule such as the tile containing its representative point. This is appropriate for operations that treat each feature independently, for example:

- Attribute calculations.
- Per-feature geometry measurements.
- Classification or filtering.
- Simplification of independent features, if no cross-feature context is required.

A feature is generally processed once. This model is **not** sufficient when an operation depends on nearby or intersecting features.

### Spatial replication

A feature is routed to every tile whose processing area it intersects. This is appropriate for:

- Spatial joins.
- Intersections, differences, and other overlays.
- Neighborhood calculations.
- Raster sampling or other spatial operations with a defined local footprint.

Replication requires a strategy to prevent duplicate or incomplete output.

### Geometry clipping

Features are intersected with tile polygons so each output contains only geometry within its tile. This is appropriate when the desired result is explicitly tiled or when clipped pieces are intermediate data.

Clipping changes geometry. Retain source IDs and, when needed, fragment IDs so pieces can be traced or reconstructed.

### Vector map tile generation

MVT generation is a rendering-oriented process. It commonly includes reprojection to Web Mercator, clipping to tile bounds plus a buffer, coordinate quantization, and encoding. MVT output is not a lossless substitute for the source dataset.

---

## 2. Select the processing stack

Use the simplest stack that supports the required scale and semantics.

### GeoPandas, Shapely, and PyProj

Good for single-machine workflows and moderate datasets.

- **GeoPandas**: tabular vector data, I/O, spatial joins, overlays, CRS metadata.
- **Shapely 2.x**: geometry operations and vectorized geometry functions.
- **PyProj**: CRS transformations and geodesic calculations.
- **Pyogrio** or **Fiona**: vector I/O backends.

Prefer columnar formats such as GeoParquet for repeated processing when available. Use GeoPackage or a database when interoperable storage or transactional updates are needed.

### Dask-GeoPandas

Useful when partitioned, out-of-core processing is required. Verify that the chosen operation is supported by the installed versions and that partitioning preserves the required spatial relationships. A distributed dataframe partition is not automatically a spatial tile: poor partitioning can create excessive shuffling or incorrect assumptions about locality.

### PostGIS

Often a good choice for large datasets, concurrent access, spatial indexing, and transactional processing. Use an appropriate spatial index, inspect query plans, and ensure that spatial predicates and CRS transformations are applied correctly. `ST_Intersects`, `ST_Intersection`, and related functions can express tile workflows, but do not eliminate the need to define duplication and boundary rules.

### GDAL/OGR

Useful for format conversion, filtering, reprojection, and streaming operations. Confirm whether a command clips geometries, merely filters features by extent, or performs an exact spatial predicate; those behaviors are not interchangeable.

---

## 3. CRS, units, and tile grids

### Choose a suitable working CRS

- Use a **projected CRS with appropriate linear units** for planar distance, buffering, area, grid construction, and metric tolerances.
- Do not assume longitude and latitude coordinates are metres.
- Use geodesic methods when measurements over a large region or across the antimeridian require them.
- For a geographically extensive dataset, a single projected CRS may introduce unacceptable distortion. Consider regional partitions, an equal-area CRS for area, or geodesic calculations.

Check CRS metadata before processing. A missing CRS is not equivalent to a known CRS, and assigning a CRS is not the same as transforming coordinates.

```python
import geopandas as gpd

gdf = gpd.read_file("input.gpkg")

if gdf.crs is None:
    raise ValueError("Input CRS is unknown; determine it before processing.")

work = gdf.to_crs("EPSG:26910")  # Example only: choose for the area of use.
```

Use `set_crs` only to assign correct metadata to coordinates that are already in that CRS. Use `to_crs` to transform coordinates.

### Define the grid explicitly

Record:

- CRS.
- Tile width and height.
- Grid origin.
- Row/column indexing convention.
- Whether tile bounds are half-open or closed for assignment.
- Any processing halo or clipping buffer.

A tile size is meaningful only in the grid CRS units. For reproducibility, derive tile IDs from a fixed origin rather than from a dataset’s changing extent.

### Avoid floating-point boundary ambiguity

A feature exactly on a grid line can be considered adjacent to more than one tile under inclusive geometric predicates. Decide how to handle this:

- For **single-tile assignment**, use a deterministic ownership rule, such as half-open intervals: include the left/bottom edge and exclude the right/top edge, except at the outermost grid edge.
- For **spatial replication**, allow candidates in adjacent tiles, then use exact predicates and a defined output-ownership or deduplication rule.
- Do not use arbitrary coordinate rounding to force boundary assignment unless that tolerance is documented and tested.

---

## 4. Choose the correct spatial routing method

### Single-tile assignment for independent features

A representative point can assign a feature to one tile. A centroid is not always inside a polygon, so prefer a point-on-surface for polygonal features when the assignment must be interior. For mixed geometries, define a consistent representative-point policy.

Do not use representative-point assignment for an overlay or neighborhood operation unless the logic proves that each result depends only on the assigned feature.

### Candidate tile enumeration for spatial operations

For a feature with bounds `(minx, miny, maxx, maxy)`, enumerate every tile that could intersect those bounds, then perform an exact geometry predicate. Bounds are only a coarse filter; they are not proof of intersection.

Use a spatial index when testing many geometries against many tiles. GeoPandas operations often use spatial indexes internally, but confirm behavior and performance for the installed version and workload.

### Halos for neighborhood operations

A halo is an expanded processing area around a tile. It allows an operation to see nearby data across tile edges.

Use a halo when the operation has a known maximum spatial influence, such as:

- A buffer with a known maximum distance.
- A fixed-radius neighbor search.
- A local smoothing or raster sampling window.

Set the halo at least as large as the maximum required influence in the working CRS. Process with the halo, but emit results according to a separate ownership rule so overlapping halos do not create duplicate outputs.

A halo is not a general solution for unbounded operations such as unconstrained nearest-neighbor searches, global dissolves, or connectivity across arbitrarily large distances. Those need a global strategy, iterative expansion, or a database/distributed algorithm designed for the operation.

---

## 5. Operation-specific guidance

### Spatial joins

For joins such as “find all points within polygons”:

1. Route or index both datasets so all potentially matching pairs are considered.
2. Use the exact intended predicate (`within`, `contains`, `intersects`, `covers`, or another explicitly chosen relation).
3. Decide how boundary points should match. For example, `within` and `covers` differ on boundary inclusion.
4. Preserve stable IDs from both inputs.
5. Deduplicate pairs if replication causes the same pair to be evaluated in multiple tiles.

A join result can legitimately contain multiple rows per input feature. Do not deduplicate by geometry alone; use the intended key pair and relationship semantics.

### Overlay and intersection

For `intersection`, `difference`, `union`, or identity operations:

- Ensure all potentially interacting features are brought together, including across tile boundaries.
- Preserve source IDs before overlay.
- Expect one input feature to produce multiple output pieces.
- Decide whether tile boundaries should remain as seams in the output.
- If the final result should be whole geometries, reassemble by a meaningful key and dissolve/union only when that matches the intended semantics.

Clipping each input independently to a tile and then overlaying can be valid if the tile coverage is complete and the final fragments are handled correctly. It can be wrong if the operation needs context beyond the tile or if boundary artifacts are retained unintentionally.

### Buffering

Buffers require projected units unless geodesic buffering is explicitly implemented. A buffer can extend beyond its source tile, so route it to output tiles based on the buffered geometry or use a sufficient halo. Buffer approximation and precision depend on the geometry library and parameters; record these when results must be reproducible.

### Dissolve and connected geometry

A per-tile dissolve is not necessarily equivalent to a global dissolve. Features that connect across tile boundaries may remain separate in tile-local outputs. To obtain global components, use a reconciliation phase that merges boundary-connected pieces or use a global spatial database operation.

### Simplification

Independent simplification can create mismatched edges or gaps between adjacent polygons. If shared boundaries must remain identical, use a topology-preserving or shared-arc workflow rather than independently simplifying each tile. Validate for gaps, overlaps, and changed coverage.

### Map vector tiles (MVT)

For MVT:

- Reproject to the tile scheme CRS, commonly Web Mercator.
- Query features against tile bounds expanded by the intended buffer.
- Clip to the buffered extent, then quantize to the tile’s integer coordinate extent.
- Encode using a supported implementation such as GDAL/OGR’s MVT driver or a dedicated Python library.
- Set layer names, attributes, extent, and buffer deliberately.
- Test rendering at tile edges and at multiple zoom levels.

MVT buffer pixels are not the same as a metric processing halo. Quantization and clipping are expected transformations; verify visual and attribute behavior rather than expecting geometry equality with source data.

---

## 6. Geometry and attribute hygiene

Before processing, inspect:

- Null or empty geometries.
- Invalid geometries.
- Unexpected geometry types.
- Duplicate or missing stable IDs.
- CRS and coordinate ranges.
- Z or M dimensions if downstream operations do not support them.

Geometry repair can change geometry type or structure. Apply it only with a documented policy and report how many features changed or failed. Shapely’s `make_valid` availability and output behavior depend on the Shapely/GEOS versions. Do not silently discard repaired parts or non-polygonal components.

After operations:

- Check for null and empty outputs.
- Check validity where required.
- Verify geometry types.
- Decide how to handle geometry collections and multipart results.
- Preserve source IDs and relevant attributes.
- Avoid relying on row order as a stable identifier.

Use a precision grid only when justified by the data’s accuracy and the operation’s tolerance. Snapping or rounding can remove slivers, merge boundaries, or alter topology. Record its units and value.

---

## 7. Implementation pattern: tile clipping with source tracking

The following illustrates a straightforward clipping workflow. It assumes the tile polygons are in the same suitable projected CRS as the input. This creates clipped fragments; it does not automatically reconstruct whole source features.

```python
import geopandas as gpd

features = gpd.read_parquet("features.parquet")
tiles = gpd.read_file("tiles.gpkg")

if features.crs is None or tiles.crs is None:
    raise ValueError("Both inputs must have a known CRS.")

if features.crs != tiles.crs:
    tiles = tiles.to_crs(features.crs)

if "source_id" not in features.columns:
    features = features.reset_index(drop=True)
    features["source_id"] = features.index.astype("int64")

# Use an explicit stable tile identifier; do not rely on row position.
if "tile_id" not in tiles.columns:
    raise ValueError("Tiles must include a stable tile_id.")

# Spatial join generates candidate feature/tile pairs. The exact predicate
# and treatment of boundary-touching geometries are application-specific.
pairs = gpd.sjoin(
    features[["source_id", "geometry"]],
    tiles[["tile_id", "geometry"]],
    how="inner",
    predicate="intersects",
).drop(columns=["index_right"])

tile_geom = tiles.set_index("tile_id").geometry
pairs["tile_geometry"] = pairs["tile_id"].map(tile_geom)

# Join back to source geometry and clip. Keep identifiers for traceability.
source_geom = features.set_index("source_id").geometry
pairs["source_geometry"] = pairs["source_id"].map(source_geom)

pairs["geometry"] = pairs.apply(
    lambda row: row["source_geometry"].intersection(row["tile_geometry"]),
    axis=1,
)

clipped = gpd.GeoDataFrame(
    pairs[["source_id", "tile_id", "geometry"]],
    geometry="geometry",
    crs=features.crs,
)

clipped = clipped.loc[
    clipped.geometry.notna() & ~clipped.geometry.is_empty
].copy()
```

This example prioritizes clarity over performance. For large inputs, avoid Python row-wise geometry loops: use vectorized Shapely operations or GeoPandas overlay/intersection methods supported by the installed versions. Also consider processing one tile at a time and writing each result as a separate partition.

The `intersects` predicate can return a feature for multiple adjacent tiles, including tiles touched only at an edge or point. That may be correct for candidate routing but may create empty or zero-area clipped fragments. Filter according to the intended output semantics, not by an undocumented arbitrary threshold.

---

## 8. Scalable execution and output management

### Process tiles independently where possible

A robust batch pattern is:

1. Read or query the features needed for one tile, including its halo if required.
2. Process the tile.
3. Apply deterministic output ownership and duplicate handling.
4. Write to a unique temporary output.
5. Validate the partition.
6. Atomically publish or rename it.
7. Record tile status and counts.

Do not allow parallel workers to write to the same file or shared database rows without a concurrency plan. Use separate partition files, database transactions, or a controlled writer.

### Reduce unnecessary data movement

- Read only required columns and spatial extents.
- Use spatial indexes and database predicates.
- Avoid repeatedly transforming the same dataset.
- Keep geometry operations in a common CRS.
- Use GeoParquet or other suitable partitioned storage for repeated analytical workflows.
- Inspect partition sizes: extremely small tiles increase overhead; extremely large tiles defeat the purpose of tiling.

### Make runs reproducible

Record:

- Input paths or dataset identifiers and versions.
- Software versions, including GeoPandas, Shapely, GEOS, PyProj, and GDAL as relevant.
- CRS, grid origin, tile size, halo, predicates, precision, and geometry-repair policy.
- Processing parameters and output schema.
- Counts of input, routed, rejected, repaired, empty, and output features.
- Any failed tiles and whether they were retried.

Use deterministic tile IDs and stable feature IDs. Do not rely on nondeterministic processing order for output identity.

---

## 9. Common errors and how to avoid them

| Error | Why it causes trouble | Prevention |
|---|---|---|
| Treating tile filtering as clipping | A spatial filter may return whole features that merely intersect a tile. | Confirm whether the operation selects, clips, or transforms geometries. |
| Assigning every feature to one tile before an overlay | Interacting features in different tiles may never be compared. | Replicate by spatial candidates, use a halo, or use a global spatial operation. |
| Processing adjacent tiles independently with no halo | Neighborhood effects and boundary-crossing geometry are missed. | Derive halo from the operation’s maximum spatial influence. |
| Keeping all replicated results | The same feature or relationship may be emitted more than once. | Define ownership or deduplicate using stable keys and operation semantics. |
| Deduplicating by geometry equality alone | Distinct features can share geometry; equivalent geometry can serialize differently. | Deduplicate by stable source IDs and result identity where possible. |
| Using degrees as metres | Buffers and distances are wrong or geographically inconsistent. | Reproject or use an appropriate geodesic method. |
| Assigning a CRS instead of transforming | Coordinates are mislabeled, producing misplaced features. | Use `to_crs` for transformation; use `set_crs` only for known coordinate values. |
| Using a centroid for every assignment | A polygon centroid can fall outside a concave polygon or inside a hole. | Use a point-on-surface when an interior representative point is required. |
| Assuming tile-local dissolve is global dissolve | Components crossing tile boundaries remain split. | Reconcile boundaries or perform a global dissolve. |
| Fixing invalid geometry without auditing changes | Repairs can split, collapse, or change geometry types. | Track repairs and validate output types and counts. |
| Rounding coordinates to solve seams | Rounding may create or remove topology and slivers. | Use a documented precision model and test its effects. |
| Ignoring edge semantics | Boundary-touching features may be duplicated, omitted, or joined differently. | Specify predicates and tile ownership conventions explicitly. |
| Treating MVT as analytical output | Clipping and quantization alter geometry. | Preserve source data separately and treat MVT as a display product. |

---

## 10. Verification and correctness checks

Verification should test both **local validity** and **global equivalence or coverage**.

### A. Input and output accounting

Compare counts at each stage:

- Input features.
- Features with missing or empty geometry.
- Features routed to tiles.
- Candidate tile-feature pairs.
- Output features or fragments.
- Failed or skipped features.

Counts need not match when one feature legitimately becomes many fragments, but the changes should be explainable.

### B. CRS and extent checks

- Confirm that input and output CRS are present and correct.
- Check coordinate ranges for the expected region.
- Confirm that tile bounds cover the intended processing area.
- Verify there are no unintended gaps in the tile grid.
- Confirm that halos are not accidentally included in final clipped output.

### C. Geometry checks

For outputs requiring valid geometry, test:

- No unexpected null or empty geometries.
- Validity using the geometry engine available in the environment.
- Expected geometry types.
- Reasonable area and length ranges.
- No unintended geometry outside the permitted extent.

Do not require every intermediate geometry to be valid if the chosen operation legitimately produces a structure that will be normalized later; document the stage at which validity is required.

### D. Boundary and duplication checks

- Inspect features crossing tile boundaries.
- Test features exactly on tile edges and corners.
- Check whether tile fragments overlap or leave gaps.
- For feature partitioning, verify each source ID has exactly one owner where required.
- For joins, compare unique key-pair counts.
- For replicated processing, check that duplicates are removed only where the output semantics require it.

### E. Conservation and coverage checks

Choose checks appropriate to the operation:

- **Clipping**: the union of tile-clipped outputs should cover the source geometry within the tiled extent, subject to the documented precision and clipping rules.
- **Partitioning**: every eligible source feature should appear in exactly one tile.
- **Overlay**: compare tiled and non-tiled results on a representative sample or test dataset.
- **Buffering**: compare selected examples against an untiled computation using the same CRS and parameters.
- **MVT**: inspect rendered tile edges, feature continuity, layer properties, and expected attribute retention.

Area comparisons can help detect omissions or duplication, but area alone is not proof of geometric equality. For polygon coverage checks, compare symmetric differences or unions where feasible. Set a tolerance based on coordinate precision and the intended accuracy, not an arbitrary universal value.

### F. Tiled-versus-monolithic tests

For a manageable sample:

1. Run the operation once without tiling.
2. Run it using the tiled workflow.
3. Normalize output schema and geometry representation as needed.
4. Compare IDs, relationships, counts, and geometry differences.
5. Include cases near tile boundaries, invalid geometries if relevant, and geometries spanning multiple tiles.

This is one of the strongest tests for detecting missing halo, duplicate output, and incorrect ownership logic.

---

## 11. Recommended workflow checklist

Before implementation:

- [ ] Confirm whether the task is spatial partitioning, clipping, or MVT generation.
- [ ] Define operation semantics, predicate behavior, and boundary rules.
- [ ] Check input CRS, geometry types, stable IDs, and validity.
- [ ] Choose a working CRS and document its units.
- [ ] Specify grid origin, dimensions, tile size, and halo.
- [ ] Decide how features are routed and how outputs are owned or deduplicated.
- [ ] Estimate tile sizes and choose an appropriate storage and execution stack.

During implementation:

- [ ] Use spatial filtering only as a candidate-generation step unless exact filtering is confirmed.
- [ ] Apply exact predicates and geometry operations deliberately.
- [ ] Preserve source identifiers and required attributes.
- [ ] Write partitions safely and track per-tile status.
- [ ] Avoid unbounded or topology-sensitive operations as independent tile tasks without reconciliation.

After processing:

- [ ] Validate CRS, schemas, counts, geometry types, and empties.
- [ ] Test boundary cases and duplicate handling.
- [ ] Check coverage or tiled-versus-monolithic equivalence where feasible.
- [ ] Document tolerances, repairs, failed tiles, and known limitations.

## Expected outcome

A well-designed tiled workflow reduces memory use and enables parallel or incremental processing while preserving the defined spatial semantics. Its output may be whole features, tile-local fragments, spatial relationships, or display-oriented map tiles. The output should make that distinction explicit, retain traceable identifiers, document boundary and precision rules, and include enough validation evidence to show that tiling did not silently omit, duplicate, or distort results.