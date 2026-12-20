# Memory-efficient raster analysis with Python GIS

## Purpose and boundaries

Use this skill to plan and implement raster computations that fit available memory while preserving spatial and numeric meaning. Typical work includes per-cell calculations, multi-raster arithmetic, focal filters, reprojection/resampling, reductions and zonal summaries, and writing large outputs. Inputs may be GeoTIFF or other GDAL-readable datasets; no particular CRS, grid, size, nodata convention, output format, library version, or memory budget is assumed.

Use Rasterio/GDAL for raster I/O and georeferencing, NumPy for block calculations, and algorithm-specific tools when their semantics fit. Check installed versions and signatures before relying on APIs. This is not scientific-method or cartographic-policy advice. If objective, grid, valid-data policy, resampling choice, precision/tolerance, or resource ceiling affects the answer and cannot be inferred, ask; unattended, state a conservative assumption and its consequence rather than silently choosing.

## Geographic reasoning defines the computation; memory strategy implements it

**Chunk size and streaming are engineering constraints, not definitions of a geographic phenomenon.** Before optimizing memory, identify whether the problem is pixelwise, neighborhood-based, spatially connected, cumulative over a network or watershed, or a global spatial statistic. The geographic dependency determines what must cross tile boundaries and what can be computed locally.

A terrain-gradient filter requires a neighborhood extending beyond a tile; connected wetlands or habitat patches cannot be inferred from independently labeled blocks; upstream flow accumulation and least-cost paths need global or iterative state; an extensive population total requires correct summation across all valid contributing cells. Start with a small reference region containing an actual tile boundary, relevant landform/land-cover contrast and NoData geography, and establish a correct single-process result before chunking.

Choose source support, physical units, CRS and output grid from the scientific objective. Derive halos, global reductions, merge conditions and valid mask handling from spatial processes; only then choose Rasterio windows, Dask chunks, cache sizes and scheduling. A faster pipeline that changes spatial connectivity or boundary effects answers a different question.

**Decision record:** geographic quantity and observation support, local/global dependence, expected invariants, boundary and NoData meaning, reference computation, performance implementation and tolerated geographic/numeric disagreement.

## 1. Inspect before choosing a strategy

For every input record width, height, band count, dtypes, CRS, affine transform, bounds, nodata values, masks, block shapes, compression, and overviews. Check whether georeferencing is affine or uses GCP/RPC metadata; do not treat a missing CRS as a known CRS. For multiple inputs compare CRS, dimensions, transform, bounds and pixel alignment, not just nominal resolution. Different grids require a deliberate alignment/warp plan.

Estimate raw bytes as `width × height × bands × bytes_per_sample`, then multiply for arrays that coexist: inputs, outputs, masks, dtype conversions, expressions/temporaries, accumulators, compression/warp buffers and concurrent workers. A float64 temporary is eight bytes per pixel even if the source is uint8. This is a lower-bound estimate, not a promise about process RSS: GDAL caches, Python overhead and allocator behavior also consume memory. Reserve headroom; benchmark representative chunks and monitor peak RSS when feasible. Do not set workers from CPU count alone—each worker may multiply working memory and contend for I/O.

Raster files have physical I/O blocks. Prefer source/destination block-aligned windows where practical: tiny logical reads can still fetch a full storage block. `src.block_shapes` and `src.block_windows(band)` expose Rasterio's block layout. For multi-input processing, one input's block layout may not align with another's; choose a bounded common window or warp inputs to a declared common grid. Block size is an I/O-performance choice as well as a memory choice, not a guarantee that the algorithm itself is bounded.

## 2. Select a strategy based on dependencies

- **Whole-array NumPy**: appropriate when the complete working set plus temporary arrays comfortably fits memory, the operation is simple, and a full-grid reference is useful. Read only needed bands; avoid accidental copies, repeated dtype casts, and expressions that create several full-size intermediates.
- **Windowed/blockwise**: use for independent per-pixel operations (thresholding, arithmetic, classification, encoding) and streaming statistics. Iterate windows, read only required bands, compute, and write output windows immediately. Bound window size from estimated working-set bytes, then round/align to efficient blocks where feasible. Never accumulate every chunk into a list or concatenate to a full raster at the end.
- **Neighborhood/focal operations**: blocks need a halo at least as wide as the operation's neighborhood/radius. Read expanded windows, compute, then write only the core. Handle raster-edge boundary mode exactly as specified by the algorithm. Validate seams explicitly. For iterative filters or connected components, halo-only independent blocks may be insufficient; use a globally correct algorithm, iterative reconciliation, or a tool designed for out-of-core processing.
- **Global reductions/histograms**: accumulate sufficient statistics per window (count, sum, sum of squares, min/max, histograms) and combine; do not retain all pixels. For numerically sensitive variance, use a stable online/merge algorithm rather than `sum(x*x)-sum(x)^2/n`. Quantiles/medians generally need a histogram/approximation, external sort, or specialized algorithm; state approximation or storage costs.
- **Reprojection/resampling**: a warp maps between distinct source and destination pixel grids; do not simulate it by changing CRS metadata or independently resampling arbitrary chunks without correct destination-to-source mapping and kernel support. For large outputs use GDAL/Rasterio warp facilities that write destination datasets by chunks, or a carefully windowed warp with adequate resampling halo. Choose destination CRS, transform, width/height/resolution and extent explicitly (or document how they were derived). Warping may require substantial buffers even if source/destination arrays are not held wholly in Python.
- **Large multi-array/distributed tasks**: Dask/xarray/rioxarray or temporary on-disk intermediates can help when chunking and task dependencies are explicit. They do not eliminate memory pressure: chunks, task graphs, scheduler overhead, rechunk/shuffle steps and worker concurrency can make memory worse. Inspect actual chunk alignment and estimated task working set; test a small representative execution.

## 3. Preserve geospatial and value semantics

A raster is values **plus** grid definition, CRS, masks/nodata and band semantics. Keep source and destination metadata distinct. A window has its own transform (`window_transform`); use that for coordinate calculations on the window, not the full-dataset origin. When writing, update profile fields that change (driver, count, dtype, dimensions, transform, CRS, nodata, tiling/compression); do not blindly copy incompatible creation options. Reopen the result and check metadata.

Masks are not interchangeable: GDAL valid-data masks use nonzero (usually 255) for valid cells, while `numpy.ma` uses `True` for invalid cells. Do not invert twice or mistake zero in a valid-data mask for valid. A numeric nodata sentinel can collide with real data, especially in integer rasters; prefer a mask when a safe sentinel is unavailable. Treat each band's validity and the intended combination policy explicitly: e.g. intersection of valid inputs for arithmetic versus a documented alternative. Do not let masked values enter calculations as ordinary zeros. NaN handling is not automatically equivalent to the dataset mask.

Changing a grid necessarily changes sampled values. As a starting point, nearest-neighbor preserves categories/labels; bilinear or cubic interpolate continuous fields; average or other aggregate resampling can be appropriate for downsampling continuous measurements. These are not universal rules: choose based on variable meaning, conservation requirements, target scale and method support, and document it. Do not use an interpolating method for class codes or imply the resampled result is the original data. Integer output can truncate/overflow continuous values; choose and test output dtype and nodata representation deliberately.

## 4. Implementation patterns

Typical Rasterio pattern for a simple local operation:

```python
import rasterio

with rasterio.open(src_path) as src:
    profile = src.profile.copy()
    profile.update(driver="GTiff", count=1, dtype="float32")  # set nodata deliberately
    with rasterio.open(dst_path, "w", **profile) as dst:
        for _, window in src.block_windows(1):
            a = src.read(1, window=window, masked=True)
            # Apply an operation that preserves shape; calculate validity deliberately.
            result = operation(a)
            dst.write(result, 1, window=window)
```

This is an illustrative pattern, not universal drop-in code. `operation`, output dtype/nodata/mask policy and profile updates are task-specific. If output validity differs from input, explicitly write an output mask or an agreed nodata value; masked-array behavior at write time should be verified against the installed Rasterio version. For multi-input reads, verify identical grid alignment before combining corresponding pixel indices. If not aligned, warp to a declared grid first.

For neighborhoods: read an expanded window constrained to raster bounds, calculate on it, crop the halo back to the core, and write only the core. At outer boundaries, padding/clipping policy must match the requested method. For statistics, maintain only bounded accumulator state. For writing, use context managers, avoid partial output being mistaken for complete after an exception, and write to a temporary path then atomically replace when the filesystem/workflow permits.

Start single-threaded. Add concurrency only after measuring; use bounded queues and a small worker count, ensure dataset handles are safe for the chosen concurrency model, and account for per-worker arrays and GDAL cache. Compression reduces storage, not necessarily compute memory. A memory map is useful only when the backing storage and algorithm access pattern support it; it does not make arbitrary computations out-of-core by magic.

### Geographic equivalence and seam diagnostics

Compare optimized and unchunked reference results across an artificial tile boundary, a masked edge, a connected landscape patch, and a steep terrain feature when relevant. Check whether flow, connectivity, gradients, class area or extensive totals depend on chunk boundaries. Map disagreements and diagnose their geographic mechanism instead of relying solely on average numerical error. A correct output profile and bounded peak memory do not prove the raster answers the original scientific question.

## 5. Verify correctness, not just successful output

Before processing, define expected output grid, value type/range, nodata behavior, resampling, tolerances, and key invariants. Test a small synthetic raster with known values, non-square dimensions, nontrivial transform, valid zero values, nodata holes and edge cells. Include a case where the chosen sentinel collides with valid data and confirm the mask preserves it.

After processing:

1. Reopen output; compare CRS, transform, width/height, bounds, band count, dtype, nodata and mask against the specification. Verify pixel-center/bounds expectations for changed resolution.
2. Check coverage: every intended output cell was written; masks are neither all-valid nor all-invalid unexpectedly; no uninitialized fill values appear as data.
3. Compare a small result pixel-for-pixel against a transparent reference (whole-array calculation, trusted GIS operation or analytic expected answer). For floating results, use explicit absolute/relative tolerance appropriate to dtype/method; compare valid masks separately. For integer/categorical results, exact equality is usually expected unless the algorithm says otherwise.
4. Check operation-specific invariants: classification values in allowed classes; sums/counts conserved where method should conserve them; valid-range checks; symmetry or identity tests; independently recompute sampled locations. For focal algorithms, inspect tile boundaries and image edges. For reduction algorithms, compare against a full-array reference on a small fixture.
5. Measure peak memory and runtime for representative data. Increase raster dimensions while holding chunk size fixed: memory should remain approximately bounded for a truly streaming local operation (allowing fixed caches/workers). If memory grows with total raster size, find retained arrays, task graph growth, hidden full-dataset reads or accumulating results.

A file that opens is not proof of correctness. Report what grid, validity and resampling assumptions were made; measured memory/runtime and validation performed; known tolerances, approximations and unresolved risks.

## Assumptions and evidence status

The guidance assumes common Rasterio/GDAL and NumPy patterns but deliberately avoids pinning a specific installed version. The implementation snippet is illustrative and has not been run against the caller's environment or input data. Official Rasterio documentation was inspected for window I/O, mask polarity, reprojection and resampling; GDAL documentation was inspected for block semantics. The build provides no independent benchmark or external evaluation of the skill, so use the verification plan above on real tasks.

## Decision rules and supporting evidence

### inspect-budget-before-loading

When: Before selecting full-array or chunked processing, when raster dimensions, dtype, band count, masks, temporary allocations, or concurrency could exceed available RAM.

Action: Inspect metadata and block layout; estimate bytes for all simultaneously live arrays, masks, intermediates, workers and caches; benchmark representative chunks and leave headroom. Do not equate compressed file size or source-array bytes with peak memory.

Limits: Estimate is approximate and not a substitute for measuring process RSS; GDAL caches and allocator behavior vary by version and driver.

Check: Compute a working-set estimate from shape and dtype sizes, include temporary arrays and worker multiplicity, then measure peak RSS on representative chunks and verify memory behavior at larger raster dimensions.

Sources: [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html), [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html)

### blockwise-only-for-local-dependencies

When: When the full array does not fit memory and the operation appears eligible for chunking.

Action: Determine whether the actual geographic operation is independently pixelwise, neighborhood-dependent, connected across regions or globally iterative; design halos and cross-tile exchange from that process before partitioning. Use windows for independent per-cell work and streaming accumulators for reducible global statistics; match storage blocks where practical. For neighborhoods read a halo and write only the core; for global or iterative dependencies use a correct global/out-of-core method instead of assuming independent tiles are equivalent.

Limits: Windowing bounds Python arrays only if the operation does not retain whole-raster state; source drivers may read whole physical blocks and unchunked data may force larger I/O. Algorithm-specific dependencies must be established separately.

Check: Compare chunked output against a small full-array/reference result, including raster edges and tile seams; hold chunk size constant while increasing total raster area and measure memory scaling.

Sources: [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html), [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html)

### preserve-grid-and-validity

When: When combining inputs, masking, reprojection, or writing a raster output.

Action: Verify source/destination grid alignment explicitly; keep CRS, transform, dimensions and bounds consistent with the chosen grid. Treat valid-data masks and NumPy masked-array masks with opposite polarity, and avoid a nodata sentinel that could also be valid data. Choose resampling according to data semantics and record it.

Limits: Rasterio's documented APIs and semantics can vary by version; masks may be per-band or dataset-level, and resampling is a modeling choice rather than a universal rule.

Check: Reopen output and compare CRS, transform, extent, dimensions, dtype, nodata and masks against the specification; test known-grid fixtures with valid zero and nodata holes; independently verify resampling decisions on known values.

Sources: [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Reprojection — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

### write-in-bounded-windows

When: When output is too large for whole-array processing or a local operation can be streamed by window.

Action: Read only needed bands/windows, compute and write each result immediately; use block-aligned windows where practical, derive per-window transforms for spatial operations, and update output profile fields for the actual grid, dtype and band count. Reopen and inspect the completed output.

Limits: The illustrative Rasterio snippet is not universal runnable code; output-mask writes, driver creation options, concurrent handles and warp-buffer memory must be checked against the installed stack.

Check: Process a small fixture end-to-end, confirm all intended windows were written and no unwritten fill pixels remain, reopen the result, and compare values plus geospatial metadata against the reference.

Sources: [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html), [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html)

### validate-values-metadata-resources

When: After creating or optimizing a raster result, especially after changing windowing, resampling, nodata, dtype, or concurrency.

Action: Validate output metadata and validity mask independently of pixel values; compare a synthetic/sample run with an analytic or trusted reference using explicit tolerance, test invariants and tile seams, then measure runtime and peak memory. Report approximations and unvalidated assumptions.

Limits: A file that opens and successful test cases do not prove the general method; reference comparisons are only as strong as the reference, and floating tolerances must suit the analysis.

Check: Use synthetic fixtures including non-square dimensions, valid zero, nodata holes, edge cases and known grids; assert metadata and masks, compare sampled/all values with a trusted small reference and explicit tolerances, inspect seams, and measure memory on increasing total sizes.

Sources: [Nodata Masks — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Conceptual guidance only; no executable helper is included, so there are no runnable code checks.
- The illustrative Rasterio snippet was not run against a specified environment, library versions, or user data.
- No independent reference suite, benchmark, or unseen-task evaluation was available; use synthetic and representative-data validation before relying on results.
- Algorithm-specific guidance for focal filters, global connectivity, statistics, distributed processing, and warping is general and may require specialist verification for the selected operation.
