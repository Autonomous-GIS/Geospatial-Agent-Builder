# Scalable vector processing with Python GIS

## Capability and boundaries

Use this guide to plan and implement scalable vector-data ETL and spatial analysis with Python. It applies to vector files and database tables, from attribute filtering through spatial joins, clipping/overlay, aggregation, validation and writing. The task's output contract—not the choice of library—defines success.

Assume a Python environment that may include GeoPandas, Shapely, pyogrio/GDAL, pyarrow, Dask-GeoPandas, and/or PostGIS. Inspect installed versions and supported driver/backend features before using an option; APIs and format behavior vary. Do not infer the task's CRS, units, geometry types, uniqueness rules, precision tolerance, or output format. Raster operations and cartographic design are outside scope.

## Geographic-first execution contract

**Choose the execution engine only after defining the geographic result it must preserve.** A spatial join, clip, dissolve or network analysis encodes a different relation between real places. Batching them indiscriminately can change the phenomenon even if every job succeeds.

1. Define geographic entities and observation support: point events versus repeated records, lines representing real routes, polygons representing areas, or edges in a network. State whether identity, topology, connectivity, area, length or a valid count must survive.
2. Define the actual spatial relation: inside, touching, overlapping, distance-based interaction, or network reachability. Establish boundary treatment, coordinate units and the significance of repeated or multipart features before selecting an algorithm.
3. Derive computational dependency from geography: independent attributes can stream; fixed-radius neighborhood analysis requires appropriate cross-partition candidates/halos; dissolve, transitive connectivity and other global relationships need a global stage. A tile boundary has no automatic geographic meaning.
4. Build a small whole-dataset reference with boundary-touching points, crossing lines and interacting features on different partitions. Specify the scientific equivalence tests before optimizing memory, indexing or parallelism.
5. Diagnose discrepancies using maps and stable IDs: missing matches concentrated on partition seams, doubled split features, falsely isolated communities or altered network components indicate possible changes in geographic meaning.

**Decision record:** geographic question, feature identities, spatial predicates or distance model, support and CRS, cross-partition dependence, fidelity tolerance and geographic acceptance tests. Faster code is unacceptable if it changes which places or interactions count.

## First decisions: profile the data and operation

Before selecting an engine, establish:

- Source, driver, available layers/table, count/extent, schema, geometry column/type(s), CRS and units, null/empty/invalid geometry counts, stable identifiers, and expected output schema.
- What the operation actually does: per-feature independent transform, attribute filter, spatial lookup/join, clip/overlay, dissolve/grouped aggregate, nearest-neighbor, or global topology/ordering. Identify whether the result for a feature depends on features beyond its batch/partition.
- Constraints and costs: available RAM, disk and database, network, expected output size, read/write throughput, geometry complexity, feature width, spatial distribution/skew, and tolerance for retries/intermediates.

Inspect metadata first, then read only needed columns, layer, and defensible spatial/row subset when the operation allows it. Use GDAL-backed bbox/geometry and attribute filters to reduce I/O; a bbox is only a candidate filter, so apply an exact predicate where the task requires it. `use_arrow=True` with pyogrio can improve I/O in supported setups, but requires compatible PyArrow and should be benchmarked rather than assumed faster. Do not read a sample and mistake it for a complete data audit.

A small representative pilot should include ordinary and difficult geometries. Measure read, compute, and write separately; record peak memory, output expansion, and representative geometry complexity. Counts or file bytes alone are not reliable complexity measures.

For an in-memory pilot, the adjacent optional helper `vector_audit.py` provides `audit_geodataframe(gdf, id_column=...)`, a read-only profile of counts, CRS, geometry types, missing/empty/invalid geometries, bounds and missing/duplicate non-null IDs. Example: `from vector_audit import audit_geodataframe; report = audit_geodataframe(gdf, "feature_id")`. It does not inspect driver metadata, certify CRS correctness, repair geometries, or make a large layer scalable; use source metadata and streaming/database inspection when loading all rows is too costly. Tested cases and their scope are described in `vector_audit_cases.json`.

## Choose an execution model

- **GeoPandas in memory:** best default when the working set, including intermediates, fits comfortably in RAM. Its spatial index helps spatial operations; vectorized Shapely/GeoPandas operations are generally preferable to Python row loops. Avoid materializing repeated large copies.
- **GDAL/pyogrio streaming or bounded batches:** appropriate for simple row-local transforms, attribute filters, and extraction when full loading is infeasible. Process stable, non-overlapping batches and stream writes if the driver/API supports it. Batching is not automatically correct for joins, nearest-neighbor, dissolve, global deduplication, topology, or any operation whose answer depends on features in other batches. These need halos/candidate exchange, global aggregation, or a different execution plan.
- **Dask-GeoPandas:** consider when a workload is genuinely parallel and memory constrained, and its operations are supported by the installed versions. Dask partitions are not necessarily spatially organized. For spatial joins or overlays, spatial partition metadata / spatial shuffling may reduce irrelevant partition comparisons, but shuffling costs time and memory; skewed or huge geometries may defeat the benefit. Ensure partitions cover possible cross-partition matches. Do not assume more partitions or workers means faster execution.
- **Spatial database (e.g. PostGIS):** favor when source data is already in a database, many queries or users reuse it, index-assisted filtering/joining and transactionality matter, or pushing filters/aggregation to the server avoids transferring large data. Create/maintain appropriate spatial indexes and inspect query plans; an index is an optimization, not a guarantee that the planner will use it. Use parameterized SQL and bounded fetches where appropriate.

Choose the simplest correct approach first, then benchmark against an alternative on representative data. Include partition/shuffle, conversion, index-build, serialization, and result collection costs. A distributed plan that speeds a geometry calculation but makes I/O or shuffle dominant is not a useful speedup.

## Spatial correctness decisions

### CRS and measurements

A CRS gives coordinate meaning; it is not cosmetic metadata. Check CRS on every input before combining spatial data. `set_crs()` assigns/overrides CRS metadata without transforming coordinates; only do so when authoritative information establishes the actual CRS. `to_crs()` transforms coordinates. Never fix a mismatch by merely assigning the other layer's CRS.

GeoPandas/Shapely geometry calculations are planar. For distances, buffers, lengths, and areas, use a suitable projected CRS with meaningful units and area/distance distortion for the study region. A local UTM estimate can be a starting point for a compact local study, not a universal answer; choose a projection appropriate to region and purpose. For wide-area/high-accuracy measurements, consider geodesic methods or a GIS/database method designed for them. Preserve source CRS and record transformations. Confirm transformed bounds and units make sense.

### Predicates, boundaries and multiplicity

Be explicit about predicate and which side is the left/input geometry. `within` and `contains` are directional; `intersects` includes boundary contact and can return multiple matches. Decide whether points on polygon boundaries should match zero, one, or multiple zones; whether overlaps are expected; and what to do with unmatched features. Check backend-supported predicates rather than assuming all are available. A spatial index first narrows candidates using envelopes; envelope hits are not necessarily exact geometry matches. Apply and verify the exact predicate.

For point-in-polygon counts, preserve a stable point key, spatially join with the intended predicate, then group by polygon key; restore zero-count polygons explicitly. Never assume one row per input after an `sjoin`. For attribute merges, check key uniqueness and use pandas `validate=` where applicable.

### Geometry health and operations

Check missing, empty, invalid, and mixed-type geometries and coordinate outliers before expensive operations. Distinguish missing from empty geometries. Invalid geometry may break overlay or yield unexpected results. If repair is authorized, use an explicit repair method, save original/repaired status, and recheck validity, type, component count, and area/length changes: make-valid operations can change geometry type or split features. Do not silently repair, drop, explode, simplify, or snap data.

Use `sjoin` for a relationship join (geometry usually retained from one side); `overlay` for constructive intersection/union/difference that creates new geometry boundaries; `clip` for trimming by a mask; `dissolve` for grouping and unioning geometries. Confirm which operation matches the requested semantics. Overlay and dissolve can expand geometry complexity and output count substantially. Use spatial indexes/filters to reduce candidate pairs; avoid nested Python loops over every pair.

## Implementation pattern

A conservative file-backed pattern (adapt layer, fields, filters, CRS, and output to the task):

```python
import geopandas as gpd

# Inspect layer names/schema before this. Explicitly select layer and needed fields.
gdf = gpd.read_file(
    "input.gpkg", layer="features", columns=["feature_id", "class"] ,
    engine="pyogrio", use_arrow=True,
)

if gdf.crs is None:
    raise ValueError("Source CRS is unknown; establish it from authoritative metadata")
if gdf["feature_id"].isna().any():
    raise ValueError("Stable feature ID is missing")

# Example row-local filter only. Replace with task logic; don't silently repair.
out = gdf.loc[gdf["class"].notna()].copy()

# GeoPackage example; output file should be staged/temporary for a production job.
out.to_file("output.gpkg", layer="features_out", driver="GPKG", engine="pyogrio")
```

This pattern is intentionally not a universal streaming or distributed solution. Check arguments supported by the installed versions, and do not enable optional Arrow without verifying the environment. For long jobs, write bounded, deterministic stages; use a temporary/staging destination and only publish/rename after validation when the storage system permits. Avoid appending blindly on retry: use unique batch keys, overwrite/rebuild a stage, or make writes idempotent. Keep source IDs and processing metadata so outputs are traceable.

Format choice depends on consumers and constraints. GeoPackage is a practical single-file exchange/store for multiple layers; GeoParquet is suited to columnar/partitioned analytical workflows when geometry metadata and downstream compatibility are supported; database storage suits repeated querying/concurrency. Shapefile has field-name/type/size and single-layer limitations and should only be chosen when required by compatibility. Verify the chosen driver preserves the required field types, nulls, encoding, dimensionality, CRS, and geometry type. Do not assume a successful write implies faithful round-trip.

### Geographic equivalence gate

Compare spatial outputs against a small untiled/unbatched reference: features crossing boundaries, paired neighbors on separate partitions, multiline geometries, polygon corners and connected network paths as appropriate. Verify geographic identity, reachability, exact matches, measured length/area, spatially supported totals and output geography—not only row counts. Examine errors that align with artificial partitions or unexpected CRS/geometry changes. If a comparable baseline is impossible, test conservation and topology invariants appropriate to the process and report unresolved equivalence risks.

## Verification and expected outcomes

The expected outcome is not merely a file or a successful exit: it is a complete result with the required identifiers, records, geometry and attributes, correct CRS and documented transformations, acceptable error/tolerance, and repeatable provenance. Verify in layers:

1. **Input and run:** record source/layer, versions, counts, CRS, schema, filters, invalid/missing counts, configuration, and batch/partition identifiers. Report exclusions and repairs.
2. **Completeness:** compare source/output counts or expected count relationships, stable-ID uniqueness/completeness, batch coverage, and database transaction/status. For joins, check match multiplicity and unmatched counts; for grouped summaries, group counts/totals and zero groups; for overlay, account for legitimate split/duplication.
3. **Spatial invariants:** test output CRS and bounds; validity/empty/missing rates; geometry types; areas/lengths or conservation relationships where logically expected; overlap/gap/topology requirements where specified. Do not demand area conservation when buffers, overlaps, or measurement/projection effects make it inapplicable.
4. **Independent spot checks:** hand-calculate or inspect examples including boundaries, overlaps, unmatched records, multipart/invalid geometries, and extremes. Compare a representative small subset against a simple reference implementation or trusted GIS/database result.
5. **Round trip:** read the written output with the intended consumer and compare counts, field names/types/nulls, CRS, geometry types, stable IDs, and geometries (topological equality or a justified tolerance, not only byte equality). Check that the output is queryable and not truncated.
6. **Performance:** report elapsed time by stage, peak memory, data volumes, partition skew/shuffle, and output size. Compare with a baseline under comparable conditions; distinguish estimated performance from measured performance.

When evidence is incomplete, continue with safe descriptive profiling or an explicitly bounded pilot and report uncertainty. Do not fabricate CRS, infer one-to-one join cardinality, or make irreversible repairs to force completion. Ask for authoritative metadata if the uncertainty changes the result's meaning.

## Common failures and remedies

- **Memory exhaustion:** reduce columns, apply source-side filters, avoid copies, stream safe row-local tasks, or switch to a tested database/distributed plan; account for intermediate geometry expansion.
- **Slow joins:** verify spatial index availability/use, candidate density, CRS/extents, predicate, and geometry complexity. Envelope indexes can be inefficient for long/thin or dispersed geometries. In Dask, inspect spatial partitions and shuffle cost; in PostGIS, inspect `EXPLAIN` and index/filter usage.
- **Duplicates or row growth:** spatial relationships can be many-to-many; quantify matches, define selection/aggregation rules, preserve unmatched rows if required, and validate expected cardinality.
- **Wrong distances/areas:** check CRS units, geographic-versus-projected coordinates, projection suitability, and whether the operation is planar or geodesic.
- **Silent data changes on export:** use a format that supports the schema; inspect warnings; round-trip and compare types/IDs/CRS/geometry.
- **Partial or duplicated output after failure:** isolate staging output, use stable batch boundaries and idempotent writes, and validate all expected batches before publishing.

## References consulted

- GeoPandas, [Reading and writing files](https://geopandas.org/en/stable/docs/user_guide/io.html) (metadata, layer/column/filter I/O, optional Arrow).
- GeoPandas, [Spatial indexing](https://geopandas.org/en/stable/docs/user_guide/spatial_indexing.html) (envelope prefiltering and exact predicates).
- GeoPandas, [Projections](https://geopandas.org/en/stable/docs/user_guide/projections.html) (CRS operations and transformations).
- GeoPandas, [`sjoin` API](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html) (predicate definitions and supported predicates).
- Dask-GeoPandas, [Spatial partitioning](https://dask-geopandas.readthedocs.io/en/latest/guide/spatial-partitioning.html) (spatial shuffle and partitioning).
- PostGIS workshop, [Spatial indexing](https://postgis.net/workshops/en/postgis-intro/indexing.html) (GiST and query filtering).

Documentation versions consulted are rolling/current pages; confirm behavior against the environment actually used. This guide has not been independently benchmarked against an external task suite.

## Decision rules and supporting evidence

### inspect_and_prune_before_loading

When: Starting a file-backed workflow where the required layer, fields, or spatial extent is not yet known or a full read is costly.

Action: Inspect available layers/metadata first; select a layer and read only needed columns and a defensible spatial/row subset where semantics allow. Benchmark representative read and operation stages rather than extrapolating from file size alone.

Limits: Spatial bbox is an envelope prefilter, not a precise geometry predicate; filtering must not discard records needed by downstream global operations. Arrow acceleration is optional and requires compatible pyarrow/pyogrio; claimed speedups are environment- and driver-dependent.

Check: Compare loaded feature count and selected identifiers against source/layer metadata and filter semantics; inspect CRS/schema and test boundary examples for spatial filters; benchmark the same representative subset with and without optional Arrow.

Sources: [Reading and writing files — GeoPandas 1.1.2.dev147+g9e58ea141.d20260919 documentation](https://geopandas.org/en/latest/docs/user_guide/io.html), [Reading and writing files — GeoPandas 1.1.2.dev147+g9e58ea141.d20260919 documentation](https://geopandas.org/en/latest/docs/user_guide/io.html)

### choose_execution_model_by_operation

When: A full in-memory GeoDataFrame approaches available memory, or operation runtime is dominated by repeated spatial comparisons, I/O, or global shuffles.

Action: First determine which geographic relationships, feature identities, cross-boundary interactions and exact predicates must remain invariant. Then prefer one-process GeoPandas when the data and intermediates fit memory, use GDAL/pyogrio for independent extraction, Dask only when partition-safe or globally reconciled semantics are demonstrated, and a spatial database when its source-side indexes/queries are appropriate. Reject an execution plan that alters the intended geographic result.

Limits: Arbitrary Dask partitions are not spatial partitions; spatial shuffle can add movement and skew. Global dissolve/aggregation and joins spanning partition boundaries require correct partition-aware plans. No fixed size threshold is portable; benchmark the workload and do not claim speedup in advance.

Check: Benchmark the candidate and simplest correct baseline on representative data. Compare stable-ID match pairs, aggregate results, and geometries; measure peak memory, shuffle/read/write time, partition skew, and a database EXPLAIN plan where relevant.

Sources: [15. Spatial Indexing — Introduction to PostGIS](https://postgis.net/workshops/en/postgis-intro/indexing.html), [https://geopandas.org/en/stable/docs/user_guide/spatial_indexing.html](https://geopandas.org/en/stable/docs/user_guide/spatial_indexing.html)

### protect_crs_and_predicate_semantics

When: Before spatial joins, distance/buffer/area calculations, or coordinate transformations involving vector layers.

Action: Require known CRS semantics, transform coordinates with to_crs when needed (not merely relabel with set_crs), choose an appropriate projected CRS for planar distance/area, and state explicit join predicate and edge/boundary policy.

Limits: A projected CRS may still distort for the region/purpose; large-area or precision-critical measurement may require geodesic or specialized methods. Intersects includes boundaries and can produce multiple matches; within/contains direction matters. A missing or suspect CRS cannot be safely guessed from coordinate ranges alone.

Check: Check both input CRS objects and units; confirm transformed bounds make geographic sense; assert output CRS; hand-test an interior, edge, outside, and multiple-match case; compare sample measurements with an independent or trusted result.

Sources: [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html), [https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### select_format_and_roundtrip

When: Writing a processed vector result or selecting a persistent intermediate format.

Action: Select a format based on downstream consumers, size, query/partition needs, schema fidelity and driver support; record layer/geometry/CRS choices. Validate a representative write by reopening it through the intended consumer and comparing schema, CRS, geometry, nulls and stable identifiers.

Limits: No format is universally best. Driver capabilities and versions differ; file creation success is not evidence of lossless writing. Explicitly account for format constraints, multiple layers, field names/types, dimensionality, encoding and append behavior.

Check: Round-trip through the target driver/consumer; compare feature count, field names/types, CRS, geometry type/dimensions, null values, IDs and sample geometries; run a target spatial query if required.

Sources: [Reading and writing files — GeoPandas 1.1.2.dev147+g9e58ea141.d20260919 documentation](https://geopandas.org/en/latest/docs/user_guide/io.html)

### bound_and_audit_long_jobs

When: A job may exceed memory/time limits, write incrementally, or need to be retried after partial completion.

Action: Use bounded and deterministic batches for batch-safe work, stage output in an isolated destination, make retries idempotent, track per-batch completion, and validate completeness before publication. Save resource and stage metrics to diagnose bottlenecks.

Limits: Batching cannot partition a global spatial operation without a correctness-preserving boundary/global strategy. Atomic rename/transaction semantics depend on storage; do not promise them for every driver. Retry behavior must match the write mode and key uniqueness.

Check: Interrupt a test run or simulate a failed batch, retry it, and verify no missing/duplicate IDs; reconcile completed batches/counts, reopen the staged result, and compare required invariants before publishing.

Sources: [Reading and writing files — GeoPandas 1.1.2.dev147+g9e58ea141.d20260919 documentation](https://geopandas.org/en/latest/docs/user_guide/io.html), [Spatial partitioning in Dask-GeoPandas — dask-geopandas](https://dask-geopandas.readthedocs.io/en/latest/guide/spatial-partitioning.html?highlight=spatial%20partinion)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Guidance synthesizes official GeoPandas, Dask-GeoPandas, and PostGIS documentation but has not been independently reviewed or evaluated against an external GIS task suite.
- Only the adjacent vector audit helper was exercised on four self-authored fixture cases; no performance benchmark, large-data run, database workflow, Dask workflow, format round-trip matrix, or real-source task was tested.
- The example file-writing pattern is illustrative and version/driver dependent; confirm installed package signatures and dataset semantics before production use.
- A provisional release indicates limited validation, not correctness guarantees or superiority over a base agent.
