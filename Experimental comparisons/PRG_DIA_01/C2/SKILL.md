# Python GIS: tiled vector processing

## Purpose and scope

Use this guidance to partition vector data for scalable spatial processing **without accidentally changing the analytical result**. It applies to local Python workflows using GeoPandas/Shapely/pyproj, GDAL/OGR, or a spatial database. It covers tile design, feature selection/clipping, neighborhood dependencies, execution and validation. It does not prescribe a tile size, CRS, output schema, or library version: those depend on the data, operation, and installed stack.

Treat tiling as a computational decomposition, not automatically as a GIS operation. Before coding, identify: operation and expected semantics; input layers, stable feature IDs and schema; CRS and units; data volume/geometry complexity; storage and software versions; acceptable tolerance; and what “same result” means for that operation. If details are unavailable, state assumptions, build a small adversarial test, and avoid silently changing semantics.

## GIScience-first diagnosis: what should tiling preserve geographically?

**A spatial tile is a computational boundary, not a real boundary in the phenomenon.** Begin with the geographic process and the intended whole-study result. Then design the computation so that parallelism, indexing and file partitioning do not silently alter relationships across tile edges.

Reason through these steps before writing a tiled job:

1. **Define the scientific object and operation.** Is a record an independent geographic feature, a continuous field sample, a boundary, a connected transport or drainage network, or a neighborhood statistic? Identify the expected spatial/temporal support and what constitutes the same geographic result before and after tiling.
2. **Identify geographic dependencies.** Ask whether interaction follows Euclidean distance, a route/network, shared borders, hydrological flow, or a global/topological relation. Determine whether effects can cross tile edges, how far, and whether the dependency is bounded. Never choose halo width from performance convenience alone.
3. **Define boundaries and ownership semantically.** A road, river, habitat patch or administrative polygon can cross multiple tiles while representing one feature. Distinguish computing on replicated candidates, splitting geometry, and counting a feature once. Decide whether original geometry and identity must survive.
4. **Assess geographic reference and resolution.** Choose CRS, tiling geometry, coordinate precision and tolerances to match region, area/distance meaning, and output accuracy. Plan for distorted areas, antimeridian features, long linear objects and narrow gaps where relevant.
5. **Diagnose seams before optimizing.** Hypothesize errors: missing neighbors near tile edges, doubled cross-tile features, broken network connectivity, truncated buffers or incorrect area sums. Construct controlled cases that place relevant features on or across edges and corners.
6. **Prove geographic equivalence where possible.** Compare a small untiled baseline with tiled output on feature identity, coverage, boundary geometry, topology, measure totals, and neighborhood effects—not just job success or approximate visual appearance.

The documented decision record must include the geographic operation, spatial dependency model, permissible geometry changes, ownership/tie rules, CRS and scale, cross-edge tests and residual uncertainties. Optimize the spatial index or execution backend **after** these scientific invariants have been specified.

## Core concepts and method choices

### 1. CRS and units

A CRS defines how coordinate values relate to real locations. Verify every layer's CRS, extent, axis units and plausible location before deriving a grid or comparing layers. GeoPandas can perform planar coordinate operations even without CRS metadata, but that does not make the results spatially meaningful. `set_crs(...)` assigns/interprets metadata; it does **not** transform coordinate values. Use `to_crs(...)` to transform coordinates when the source CRS is known and a common working CRS is appropriate.

For metric tiles, distances, buffers, or area, choose a suitable projected CRS for the study area and measure. A projected CRS is not universally distortion-free or necessarily measured in metres. For global, polar, antimeridian, or geodesic tasks, select an appropriate geodesic/global method rather than forcing a local projection. GeoPandas geometry operations are planar and do not account for Z. Keep tiles and all queried geometries in the same working CRS; document any transformation and output CRS.

### 2. Choose partition semantics before the grid

These three patterns are not interchangeable:

- **Tile candidates / feature replication:** query features whose envelopes intersect tile (often followed by an exact predicate). A long feature can be selected in many tiles. Keep its stable source ID; deduplicate only if the operation's semantics call for it.
- **Single-tile ownership:** assign each feature to one deterministic tile using a task-appropriate rule (for example, a stable representative location for point-like assignment). Suitable for independent per-feature work or aggregation that can be reduced later. It does not mean that all interacting neighbors are in that tile.
- **Clip/split by tile:** intersect each geometry with the tile polygon when the product is explicitly tile-bounded geometry. A feature may produce multiple pieces, multipart results, or empties; carry source ID and tile ID. It changes feature geometry, unlike a spatial filter. Reassemble/dissolve only when required and only with a clear key and rule.

Define whether tile boundaries are half-open/closed for ownership and how exact edge and corner hits are treated. Common spatial predicates such as `intersects` include touching boundaries, so adjacent tiles can both return the same feature. Avoid arbitrary “keep first row” deduplication. For grid repeatability, fix CRS, origin, tile width/height and ID scheme; cover the intended study area, and handle maximum-edge coordinates deliberately.

### 3. Local, halo, or global computation?

Classify the operation before parallelizing:

- **Local per-feature operation:** can often run on a uniquely owned feature, if it needs no other features (e.g. attribute calculation or a geometry transformation).
- **Finite spatial dependency:** distance joins, buffers, and neighborhood statistics need all data within their actual dependency radius. Load a halo at least as wide as that radius in the working CRS, process core plus halo, then emit only results owned by the core (or use another explicit de-duplication rule). Derive halo width from the operation, not a generic overlap percentage.
- **Global/transitive dependency:** dissolve, connected components, network topology, some overlays, and global statistics may link features across multiple tiles or indefinitely many tiles. Use global reductions, iterative boundary reconciliation, or a database/distributed algorithm with explicit global semantics. A one-tile halo is not a proof of correctness for these tasks.

A practical test: create a small untiled baseline and a counterexample whose only interaction lies across a tile edge. For transitive algorithms, create a chain crossing several tiles. If results differ, revise the partition/halo/reconciliation rather than accepting a visually plausible seam.

### 4. Spatial indexing and selection

GeoPandas spatial indexes and Shapely `STRtree` speed candidate search by indexing 2D axis-aligned geometry bounds. The bounds query produces candidates; use an exact predicate (`intersects`, `within`, `covers`, `dwithin`, etc., as appropriate) or exact geometry operation to determine actual matches. Bounding-box overlap is not topological intersection. Predicate direction matters (`contains` is not symmetric with `within`); inspect supported predicates for the installed backend. For distance predicates, use a coordinate system and units appropriate to the distance.

Shapely 2 `STRtree` returns indices aligned to the geometry array used to build it. Preserve that alignment with IDs/attributes; never assume returned query order is source order or stable. Multipart features with very broad bounds can make an index inefficient; splitting for indexing may help, but preserve parent IDs and verify reconstructed semantics. Shapely 2 / GEOS feature availability varies; check local versions before relying on methods such as `dwithin`.

### 5. Select an execution stack from evidence

- **GeoPandas in-memory loops:** straightforward for modest tiles and familiar operations. Read only needed columns/rows where supported; avoid repeated whole-layer scans and large intermediate copies.
- **GeoPandas with Pyogrio/GDAL-backed reads:** use spatial/bbox filters and chunking where the installed driver supports them. A bbox filter can select whole intersecting features without clipping them; verify semantics. The GDAL `gdal vector clip` CLI is documented as added in GDAL 3.11, so check version before using that command.
- **Shapely vectorized operations / STRtree:** useful for repeated geometry operations or joins with explicit candidate matching; preserve IDs and exact predicate logic.
- **Spatial database:** consider PostGIS/other indexed databases when data already resides there, queries can be pushed down, or concurrent access and durable intermediates matter. Use explicit transactions, indexes, and write coordination; do not have workers race on one output layer without driver/database support.

Benchmark full representative work including read, reprojection, indexing, geometry operation, write, and merge—not just compute. Sample sparse and dense tiles, very large/complex geometries and high-skew regions. Choose tile size to balance memory/latency against task and I/O overhead; a uniform grid may be badly imbalanced in dense urban or complex geometry regions. Record failed tile IDs, retry safely, and write to isolated per-tile outputs or a supported coordinated sink. Make reruns idempotent and avoid partial outputs masquerading as complete results.

### Diagnose and recover geographic seam errors

Treat a recurring line or sharp edge exactly on a tile boundary as a possible processing artifact unless supported by the source geography. For double-counted events, inspect replicated-feature IDs and core ownership before deduplicating; identical-looking clipped fragments may represent distinct true features. For missing neighbors or truncated density/buffer results, examine the geographic interaction radius or network reachability and add an appropriate halo or global reconciliation rather than arbitrary border smoothing.

For fragmented roads, rivers and habitats, check that tile-based splitting has not changed connectivity or component identity. For area or length statistics, audit whether clipped fragments conserve the intended measure within a justified tolerance and whether overlaps at shared edges have been counted more than once. Do not use a single local halo for an unbounded, transitive or global graph operation. Record whether a remedy changes only computation or also changes the geographic measurement.

## Implementation patterns

The following are **patterns**, not a complete drop-in pipeline; adapt signatures and error handling to installed versions and storage. Preserve stable IDs through every operation.

### Candidate query then exact relation

```python
# GeoPandas pattern. Make sure both layers and tile_geom share a verified CRS.
# For a scalar query, current GeoPandas returns positional indices into `right`.
# Check the installed version and supported predicates before relying on options.
candidates = right.sindex.query(tile_geom)  # bbox candidates only (predicate=None)
right_tile = right.iloc[candidates]
exact = right_tile[right_tile.geometry.intersects(tile_geom)]  # exact predicate
```

For a spatial join, prefer `left.sjoin(right, predicate="intersects")` or another task-appropriate predicate once both layers are in a common CRS. A join may return multiple matches per left feature; this is often correct, not duplication to remove. For a distance join, use a projected CRS with suitable units or a geodesic method; do not interpret degrees as metres.

### Clip to a tile

```python
# Conceptual pattern: actual geometry intersection, not just bbox selection.
clipped = input_gdf.copy()
clipped["geometry"] = clipped.geometry.intersection(tile_polygon)
clipped = clipped[~clipped.geometry.is_empty & clipped.geometry.notna()]
clipped["tile_id"] = tile_id
```

Filter out empties only if the output contract calls for it. Inspect resulting geometry types; intersections can change single to multi geometries or yield lower-dimensional results on boundary-only contacts. If polygon-only output is required, define what happens to line/point remnants explicitly instead of silently casting or dropping.

### Core plus halo

Define `core` and expanded `query_geom` in the working CRS. Query all features intersecting the expanded region; run the dependency-sensitive operation; emit only records whose output is owned by the core under a deterministic rule. For geometry outputs, decide whether to clip to core, retain complete geometries owned by core, or store overlapping replicas with IDs. Those choices differ. Do not clip intermediate input geometries to the core if it truncates dependencies needed for the result.

### Geometry validity

Inspect null, empty and invalid geometries before expensive processing. Repair only under an explicit policy. `shapely.make_valid` can yield `GeometryCollection` or lower-dimensional output; this is not a harmless schema-preserving fix. Record counts and before/after types, and check whether repairing changes the intended geometry. Avoid treating `buffer(0)` as an unexamined universal repair recipe.

## Common errors and expected outcomes

| Error | Consequence | Better action |
|---|---|---|
| Treating unknown/mismatched CRS as correct, or using degree coordinates for metric distances | Wrong tile extents, false joins/distances/areas | Verify CRS/units; transform to suitable common CRS or use geodesic calculations |
| Confusing `.cx`, bbox/spatial filters, or index hits with exact clipping/intersection | Extra candidates retained or geometries left uncut | Apply exact predicate or actual intersection, according to desired output |
| Assigning feature to one tile and expecting all neighbors there | Missing cross-boundary join/buffer/topology results | Load radius-based halos or use global reconciliation |
| Emitting every halo result / every `intersects` hit | Duplicate outputs at seams | Define deterministic ownership and test edges/corners |
| Dropping duplicate IDs after splitting/clipping | Valid pieces or multiple join matches lost | Distinguish feature replication, legitimate matches, and clipped fragments; deduplicate by explicit semantics |
| Repairing invalid geometries without reviewing output | Geometry type/dimension/schema changes | Audit repairs and enforce intended output policy |
| Parallel workers writing the same file/layer unsafely | Corruption, lost writes, inconsistent partial results | Per-tile outputs then controlled merge, or supported transactional writer |
| Choosing tile size by feature count alone | Memory spikes from geometry complexity or dense skew | Benchmark geometry complexity and peak memory, not only row counts |
| Trusting row count, successful exit, or map appearance | Missing coverage, duplicates, wrong CRS/attributes go unnoticed | Check IDs, schema, geometry, seams and independent invariants |

Expected outputs depend on the method. Unique assignment should preserve one tile owner per eligible source feature. Candidate-query outputs may replicate source IDs. Clipping yields tile-specific geometry fragments, and a spatial join can legitimately increase row count. Do not apply “conserve feature count” as a universal acceptance test.

### GIScience acceptance gate

Before performance comparisons, ask whether the tiled result supports the *same geographic interpretation* as the untiled one. Inspect a map that overlays original data and tile edges; check for spatially systematic residuals, missing neighbors, repeated records and discontinuities aligned with the artificial grid. Independently test a cross-edge and corner scenario, one long linear feature, and a boundary-touching polygon when relevant. For networks, test path/topological connectivity through multiple tiles; for neighborhood operations, test features whose influence crosses the grid edge; for areal analysis, verify geometry and support conservation.

If two jobs agree on row counts but disagree on connectivity, geometry, distance or spatial aggregation, the geographic result has not been validated. Report exceptions clearly and reject speed improvements that change intended semantics.

## Verification checklist (choose operation-specific checks)

1. **Inputs and provenance:** record source/layer, feature ID strategy, CRS, bounds, schema, null/empty/invalid counts, software versions, grid origin/size, tile IDs, predicate, halo, and operation parameters.
2. **Completeness and ownership:** compare expected and observed tile IDs; check missing IDs, duplicate ownership, per-source fragment counts, and failed/empty tiles. Decide whether uniqueness is required for this workflow.
3. **CRS/schema/geometry:** after write and read-back, verify CRS, fields/dtypes, geometry column, bounds, geometry types and validity policy. Test that output actually round-trips through the target driver.
4. **Seams:** include point-on-edge/corner, crossing line, polygon crossing grid, touching-only contact, long feature crossing multiple tiles, and features within/outside halo distance. Inspect geometry and attributes, not only counts.
5. **Independent comparison:** for a manageable sample or full small case, compare tiled output against a whole-dataset baseline. Use topological equality, symmetric difference/area/length within justified tolerances, or task-specific expected results; WKT string equality and row order are generally not suitable. For clipping, compare union of fragments with the source intersected by the study area. For joins, compare matching ID pairs. For aggregates, compare group keys and sums/counts.
6. **Performance and operations:** capture elapsed time, peak memory, per-tile feature/vertex counts, output sizes and errors. Confirm rerun/recovery behavior and that the final merge contains every successful tile exactly as intended.

If no independent baseline is possible, state what was checked, use mathematical invariants that truly apply, and mark remaining uncertainty rather than claiming equivalence.

## Geographic-equivalence acceptance criteria

Tile boundaries are computational artifacts, not barriers to geographic relationships. Before accepting a distributed result, check whether lines, polygons, network connections and neighborhood interactions crossing a tile edge retain their whole-study meaning. Specify the operation's actual dependency range or the need for global reconciliation, then use crossing-edge and corner cases to test halo and ownership rules. Compare with an untiled reference when feasible: matched feature IDs, geometry, coverage, connectivity and scientifically relevant totals matter more than matching file counts. Diagnose artificial seams and duplicated fragments before optimization, and do not claim equivalent geographic results if partitioning changes the intended phenomenon.

## Evidence and applicability notes

- GeoPandas projection guidance and `set_crs`/`to_crs` semantics: [Projections](https://geopandas.org/en/stable/docs/user_guide/projections.html). Check the installed GeoPandas/pyproj/PROJ version and choose a projection fit for the operation and area.
- GeoPandas `sjoin` API documents predicate options and its planar/2D limitation: [GeoDataFrame.sjoin](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html). The consulted stable URL exposed a development-version page; verify local behavior and supported predicates.
- Shapely 2 index semantics: [STRtree](https://shapely.readthedocs.io/en/2.1.1/strtree.html). It indexes 2D bounds and returns geometry-array indices; broad bounds can reduce selectivity.
- GDAL clip and CRS options: [gdal vector clip](https://gdal.org/en/stable/programs/gdal_vector_clip.html). The consulted CLI command was added in GDAL 3.11; use a compatible alternative on older versions.
- Repair behavior: [shapely.make_valid](https://shapely.readthedocs.io/en/2.1.2/reference/shapely.make_valid.html). Repair may change result geometry type; always inspect it.

This skill emphasizes documented concepts and conservative transfer. The code snippets above are conceptual patterns and were not executed as a complete pipeline. No dataset-specific CRS, tile scheme, workload benchmark, or independent end-to-end result comparison was available during this build.

## Decision rules and supporting evidence

### crs_for_tiles

When: Before creating metric tile grids, applying distance/buffer predicates, calculating area, or comparing/joining multiple layers.

Action: Confirm each layer's CRS and units; distinguish assigning CRS metadata from transforming coordinates. Transform inputs with an appropriate shared projected CRS for local metric work (or use a geodesic/appropriate global method where projection distortion is unacceptable). Construct/query tiles in a consistent CRS and record the output CRS.

Limits: Do not assume projected means suitable, meters, or distortion-free everywhere. Do not use set_crs to repair coordinates that are actually in another CRS. Reprojection transforms vertices and may require special care for long segments, antimeridian crossings, and global data.

Check: Check .crs is defined and credible against known bounds; use pyproj.CRS axis units/is_geographic; assert inputs and tile geometry use matching CRS; test distance/area on a known example and inspect transformed bounds.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### partition_ownership

When: When deciding whether a feature belongs to one tile or is spatially cut into tile pieces, especially for features touching or crossing grid edges.

Action: Make the partition semantics explicit. For candidate processing, select features whose bounds intersect a tile then apply exact predicate if needed; preserve immutable source IDs. For exclusive ownership, assign each feature to one deterministic tile via a task-appropriate rule. For geometry-by-tile output, actually intersect/clip against tile polygon and retain source ID plus tile ID; expect one source feature to yield multiple pieces. Deduplicate or reassemble only under explicit rules.

Limits: A bbox filter is candidate selection, not exact geometric clipping. Intersects can return a feature for multiple tiles, and edge touches are included; do not assume unique ownership or discard duplicates by arbitrary row order. Clipping can create multipart/empty/lower-dimensional results and alter representation.

Check: Test a point on an edge and corner, a line crossing two tiles, and a polygon crossing a tile boundary. Check expected tile IDs, intersection geometry, per-source piece counts, and unioned output coverage against source or reference.

Sources: [gdal vector clip — GDAL documentation](https://gdal.org/en/stable/programs/gdal_vector_clip.html), [gdal vector clip — GDAL documentation](https://gdal.org/en/stable/programs/gdal_vector_clip.html), [gdal vector clip — GDAL documentation](https://gdal.org/en/stable/programs/gdal_vector_clip.html)

### locality_and_halo

When: Before running a spatial operation independently on each tile, especially buffers, distance joins, overlays, network/topology, dissolve, connected components, neighborhoods, or grouped statistics.

Action: Classify the operation as local, finite-radius, or global. For finite-radius operations, load a halo at least as wide as the maximum dependency distance in the operation CRS; run on core plus halo, then emit only core-owned results using deterministic ownership. For global operations, use global coordination/reduction or iterative boundary reconciliation (e.g. merge matching components across tile edges) rather than assuming tile outputs are final. Use the exact spatial predicate after bbox indexing, and ensure candidate features come from all relevant neighboring tiles.

Limits: No universal halo exists; it must derive from the algorithm and units. A buffer distance can define a local dependency but not make all downstream tasks local. Dissolve/connected components can have transitive dependencies across arbitrarily many tiles. GeoPandas operations are planar and 2D, so Z-aware or geodesic semantics require another method.

Check: Build adversarial features whose only interaction is across a tile boundary, including beyond one tile for transitive cases. Compare tiled output against a small whole-dataset baseline and verify edge features/components are neither lost nor duplicated.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [STRtree — Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/2.1.1/strtree.html)

### choose_stack_and_scale

When: When selecting implementation/storage approach or a spatial-index/API path for input too large or expensive to process as one whole in-memory dataset.

Action: Inspect package, GEOS/GDAL, driver, and file versions and CRS/schema first. Prefer indexed reads or database-side filtering for large storage-backed layers; use GeoPandas/pyogrio chunks or tile queries only when their behavior and memory profile are understood. Build/reuse a spatial index for repeated queries, retain index-to-feature ID alignment, then apply exact predicates after bbox candidate filtering. Benchmark representative dense, sparse, and complex-geometry tiles; tune tile sizes based on peak memory, skew, I/O, and task overhead rather than a universal threshold.

Limits: Shapely STRtree is query-only and indexes two-dimensional axis-aligned bounds; broad/complex multipart geometries can reduce selectivity. Specific APIs vary by versions. GDAL's `gdal vector clip` CLI shown here was added in 3.11; do not assume it's available in older installations. Avoid parallel writes to one output layer unless the driver/database supports safe coordination.

Check: Record versions and drivers, confirm indexed result IDs against source IDs, compare indexed and brute-force candidate results on a sample, and time/memory-profile end-to-end representative tiles including read/write and merge.

Sources: [STRtree — Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/2.1.1/strtree.html), [STRtree — Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/2.1.1/strtree.html), [gdal vector clip — GDAL documentation](https://gdal.org/en/stable/programs/gdal_vector_clip.html)

### validate_and_audit_outputs

When: After every tiled run and before publishing or consuming merged results, especially if clipping, repair, filtering, or file conversion occurred.

Action: Validate both structural and spatial semantics: count input/output/source-piece IDs; detect duplicate ownership and missing IDs where one-to-one results are expected; check CRS, schema, null/empty/invalid geometries, geometry types and extents; test tile edge/corner cases; and verify operation-specific invariants. Compare small datasets or sampled windows against an untiled baseline using topological equality/tolerances or symmetric difference, not just row order or WKT text. Preserve processing logs and error/repair counts.

Limits: Raw feature counts need not be conserved after clipping, splitting, dissolve, filtering, or spatial joins; choose invariants that match the operation. Geometry repair can change types or collapse dimensions. A visual check or successful write does not establish correctness.

Check: Run independently constructed tests for edge/corner ownership, crossing geometries, duplicate/missing IDs, invalid/empty inputs, differing CRSs, and cross-boundary interactions. Compare to a known small baseline; assert CRS/schema/type expectations, geometry validity policy, and area/length/count conservation only when mathematically appropriate.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/2.1.2/reference/shapely.make_valid.html), [gdal vector clip — GDAL documentation](https://gdal.org/en/stable/programs/gdal_vector_clip.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional release only: no executable correctness checks were run. The independently supplied check suite was unavailable, and no self-authored executable cases were created because the skill contains guidance and illustrative patterns rather than a helper function.
- No external review or unseen-task evaluation was available; source acceptance and structural checks do not establish semantic correctness or superiority to a baseline agent.
- Code snippets are implementation patterns, not a complete tested pipeline. GeoPandas, Shapely, GEOS, GDAL/OGR and driver APIs vary by version; verify local signatures, predicate support, CRS behavior, and I/O semantics.
- No concrete dataset, operation, CRS, tile scheme, benchmark, database or output driver was provided, so no workload-specific performance or spatial-equivalence claim is made.
