# Python GIS raster aggregation and reconciliation

## Purpose and scope

Use this skill when a Python GIS agent must aggregate raster data over coarser cells, zones, or time, or reconcile overlapping/differently supported rasters. The objective is a defensible result with explicit value meaning, grid, coverage, and reconciliation assumptions—not merely a file that opens.

Assume common geospatial rasters and Python libraries (Rasterio/GDAL, NumPy, xarray/rioxarray; geopandas for vector zones). No specific data, variable, target grid, period, or software version is supplied. Inspect actual inputs; do not silently choose resolution, CRS, weights, nodata policy, or source priority. For high-stakes/domain-specific estimates, use domain guidance and explain unverified assumptions. The citations below document library behavior, not scientific suitability of any one estimator.

## Geographic quantity and population constrain raster reconciliation

**Raster aggregation should change the observation support without silently changing the underlying geographic question.** The variable and process determine what can be averaged, summed, reclassified or reconciled. A cell with a population count represents an extensive quantity; a temperature represents an intensive state; land-cover class codes are categorical; and probability or concentration surfaces are estimates with their own temporal and spatial support.

Before choosing a coarser grid or merging tiles, establish what geography the user wants to describe: an administrative population, habitat area, hydrologic region, satellite acquisition footprint or temporal environmental field. Check spatial support, temporal period, source methods and validity before harmonizing. A resident total can be conserved across an identical eligible region even while its location within that region is uncertain. Area-weighted transfer over uninhabited terrain may produce accurate totals and geographically false settlement patterns.

For continuous fields, derive area/time weighting from measurement support and intended estimand; a sum of temperature cells is generally meaningless. For categories, a majority label discards spatial composition and can hide rare but critical wetlands or narrow corridors. Overlapping raster scenes may have varying acquisition time, illumination, bias or uncertainty—averaging them is not always the correct reconciliation. If sources disagree without a credible priority or model, preserve both and report the conflict geographically.

**Decision record:** phenomenon and true statistical quantity, geographical and temporal support, valid cells/denominator, target scale and boundary meaning, conservation or aggregation constraints, source precedence, uncertainty and tests for false geographic allocation.

## First decide what is being aggregated

Before coding, establish for each band: source/provenance and time reference; units and scale/offset; whether cells encode class, point/sample estimate, intensive value, per-cell total, density/rate, count, ratio, probability, or uncertainty; and what output quantity is wanted.

- **Categorical classes:** do not average class codes. Use nearest for a simple grid transfer, mode for majority class, or calculate per-class area/fraction where composition matters. Mode ties need a defined policy (GDAL's mode selects the first identified tied value).
- **Intensive values** (e.g. temperature): a mean over target area normally requires appropriate area weights and valid coverage; use a documented interpolation/resampling only when that matches the estimand. A cell mean and a point estimate are not interchangeable.
- **Extensive cell totals/counts:** summing is meaningful only when cells partition the same accounting domain without duplication; when changing grids, allocate totals by defensible overlap fractions or an appropriate conservative method. Do not confuse summing densities with summing totals.
- **Density/rate/ratio:** aggregate numerator and denominator separately, then divide; or convert density to a total with correctly measured cell area before aggregation. A mean of cell rates usually differs from the rate for the combined population/exposure.
- **Probabilities and uncertainty:** document whether values are marginal probabilities, independent observations, or model estimates; do not sum probabilities or discard uncertainty without justification.

A pixel value transformation is not a neutral operation. Rasterio defines resampling as changing values when the cell grid changes and notes there is no universally correct interpolation method. GDAL `average` is a weighted average over non-nodata contributors and `sum` is a weighted sum; these are operators, not a substitute for defining the scientific target or its area model.

## Inspect and define spatial support

Read and record CRS, affine transform, width/height, bounds, pixel size/orientation, band count, dtype, nodata and masks, units/tags, scale/offset, overviews, and valid coverage. Confirm actual pixel interpretation and source history; do not infer units or nodata from appearance alone.

Rasters are directly cellwise comparable only when their grids genuinely match (CRS, transform, dimensions, alignment and pixel interpretation), and their units, time support and masks have compatible meanings. Matching CRS or nominal resolution alone is insufficient. Choose the destination grid from the analysis question: CRS, origin/alignment, bounds, resolution, dimensions. Use an appropriate projected/equal-area or geodesic area calculation for area-based aggregation; degrees squared are not constant ground area.

When a warp is needed, warp each source to the **same explicit destination grid**, choosing resampling by variable semantics. Nearest preserves a source code/value; bilinear/cubic interpolate continuous surfaces but may smooth or alter extrema; average/mode/sum serve different downsampling cases and have implementation-specific weighting. Never bilinearly/cubically interpolate categorical codes. Reprojection and resampling change values and can cause boundary/coverage changes. If fractional polygon overlap or exact conservation is essential, use explicit cell/polygon intersections or a suitable zonal/conservative method instead of assuming a warp is exact.

## Choose the aggregation method

- **Regular block coarsening:** NumPy reshape/reduction or `xarray.DataArray.coarsen` is suitable only for equal, regularly aligned grids and integer aggregation factors, with explicit decisions for incomplete edge blocks. `boundary='trim'` loses edge cells; padding changes edge support. A simple `.mean()` is not automatically area-weighted or nodata-aware in the intended way.
- **Reprojection/resolution change:** Rasterio/GDAL warp APIs allow an explicit output transform/shape or target resolution and resampling method. Define the complete target grid, not only a nominal scale. Inspect the resulting grid rather than trusting inferred extents.
- **Zones/polygons:** use a zonal-statistics or cell/polygon overlap workflow; define whether cells are selected by center, any intersection, or fractional overlap. For area-weighted statistics, include cell-area × overlap fraction and valid-data policy. Report zone coverage and count alongside the statistic.
- **Time aggregation:** first verify timestamps, calendar, interval duration, missing periods, units and whether observations are instantaneous, interval sums, or rates. Use duration/exposure weights where required. Distinguish absent observation from true zero and do not fill gaps invisibly.

## Reconcile multiple rasters

“Reconcile” may mean mosaic, select a preferred source, combine estimates, or adjust outputs to satisfy constraints; these are different operations. First harmonize unit/scale, time, grid, and validity. Then state precedence (e.g. authoritative source), quality/uncertainty weighting, overlap rule, or constraints. Use a mean only if comparable observations/estimates and the intended estimator justify it; mode is for categorical majority, not generic conflict resolution. Preserve source-specific data and an overlap/difference/uncertainty layer if no defensible single value is available. Do not average different vintages or supports as though they were equivalent. Record input identities, versions, priority/weights, processing method, and known limitations.

## Python implementation pattern

Use Rasterio for geospatial metadata, masks, windows and writes; GDAL warping for robust reprojection/resampling; NumPy for explicit reductions; xarray/rioxarray for labeled multidimensional and time workflows. For each warp, explicitly set destination CRS, transform, width/height, resampling, source/destination nodata or alpha/masks, dtype, and output path. API signatures vary with installed Rasterio/GDAL versions; check local docs/version and use keywords rather than relying on defaults.

For a masked mean on an already aligned array, a minimal array pattern is:

```python
# data: (n_sources, rows, cols); valid: same shape, True only for valid inputs
v = valid & np.isfinite(data)
count = v.sum(axis=0)
total = np.where(v, data, 0.0).sum(axis=0, dtype=np.float64)
out = np.full(data.shape[1:], np.nan, dtype=np.float64)
np.divide(total, count, out=out, where=count > 0)
```

This computes an unweighted mean of valid source values only; it does **not** perform area-weighting, handle source reliability, or prove sources are comparable. Keep `count` (and, when possible, valid-area fraction) as a companion diagnostic. For area weights, calculate `sum(value * weight) / sum(weight)` only over valid contributors; the intended weight may include overlap fraction, pixel area, duration, or quality and must be justified.

For large rasters, process block/window-aligned chunks and write incrementally. Apply halos for neighborhood kernels and maintain global state if the operation requires it. Avoid loading entire arrays by default; windowed Rasterio access supports datasets larger than RAM. Do not blindly copy input metadata into a different grid or dtype. Choose output dtype/range (avoid integer truncation of averages), nodata/mask encoding, compression, band descriptions, units, tags, and any overviews deliberately. Keep raw inputs intact and write provenance/method/version metadata.

## Missingness and coverage policy

A mask represents validity, not a numeric value. In Rasterio/GDAL masks, nonzero (typically 255) indicates valid and zero indicates invalid. Read masks explicitly (`read(masked=True)` or `read_masks`) rather than assuming a sentinel; zero can be a valid observation. Per-band masks may differ. Do not convert nodata to zero unless the domain explicitly establishes that interpretation.

State whether output is valid if any contributor exists, only with complete coverage, or above a specified coverage criterion. The criterion is task-specific; do not invent a universal percentage. Store valid contributor count or coverage fraction when partial support affects interpretation. An average over the remaining valid pixels is not evidence of full coverage.

## Common failure modes

- Summing cell densities, averaging rates without denominator weights, or aggregating class codes numerically.
- Treating same CRS/resolution as aligned; warping to defaults or shifting grid origin between sources.
- Using nearest for a continuous estimation problem, smooth interpolation for classes, or assuming average/sum preserves totals universally.
- Counting masked/nodata values as zero; confusing valid zero with nodata; writing a sentinel that collides with valid data.
- Ignoring geographic variation in pixel area, partial cell/polygon overlap, missing coverage, scale/offset, or inconsistent units/time periods.
- Reconciling contradictory sources with an undocumented mean, priority, or arbitrary first-valid mosaic; ignoring seam artifacts and uncertainty.
- Integer output truncation, lost masks/tags, wrong transform/dimensions after windowed writes, or failure to account for chunk edges.
- Reporting only a successful write or plausible-looking map as validation.

### Geographic reconciliation falsification

Inspect an urban cell adjacent to uninhabited land or water, a rare narrow land-cover feature, overlapping satellite acquisition boundaries and partial valid coverage where relevant. Reconcile totals only over the same eligible population and period; test whether valid aggregate sums nevertheless allocate residents to impossible places. For modeled fields, compare overlapping values and source dates before averaging; for categories, test whether majority resampling loses scientifically relevant minority classes. Report geographic discrepancies and uncertainty rather than forcing every source into a superficially seamless grid.

## Expected deliverables and verification

Expected outputs are a georeferenced raster/table with declared value semantics, units, CRS/grid, nodata/coverage policy, time support, method, dtype, and provenance; plus diagnostics appropriate to the task (valid count/coverage, source contributions, overlap differences, uncertainty, and conservation/residual summaries). Do not force a single file layout if the caller specifies another format.

Validate at multiple levels:

1. **Metadata/grid:** reopen output and check CRS, affine transform, shape, bounds, resolution, band count, dtype, units/tags, masks/nodata, and time metadata against the specification. Assert aligned inputs have identical grids.
2. **Small-case correctness:** use hand-computable fixtures that include valid zero, masked values, differing areas/partial overlap, categorical ties, and edge blocks. Compare to direct calculations independent of the production path.
3. **Value and support checks:** compare min/max, valid counts and coverage; inspect histograms, class inventory, seams, sampled cells, and map visualizations where useful. Check no unexpected classes, NaNs, integer overflow, or values outside defensible bounds.
4. **Invariants/residuals:** test total conservation only when the selected aggregation mathematically predicts it and inputs/coverage satisfy assumptions. For ratios, recompute from totals; for reconciliation, report overlap differences and constraint residuals before/after. Numerical tolerances should reflect dtype, method, and scale rather than arbitrary exact equality.
5. **Reproducibility:** record software versions and explicit parameters. Rerun a small fixture; compare values and masks. Verify chunked and whole-array results agree within justified tolerance where feasible.

If metadata or provenance are incomplete, continue with bounded descriptive work when possible, but label assumptions and uncertainty; do not claim a quantitatively reconciled or conserved output without the necessary evidence.

## Optional tested helper

`raster_helpers.py` in this package contains `masked_weighted_mean`, a grid-agnostic NumPy helper that returns a mean, valid contributor count, and total weight over an axis. It excludes nonfinite values and zero weights, preserves valid zero, returns `None` when no contributors exist, and validates mask/weight inputs. Weights must broadcast to the data shape; for weights per source along axis 0 with data shaped `(sources, rows, cols)`, pass weights shaped `(sources, 1, 1)`. This helper does not align rasters, calculate pixel-area or overlap weights, inspect GeoTIFF masks, or replace GDAL/Rasterio. Its self-authored cases are in `cases.json`.

## Evidence and limits

Official GDAL `gdalwarp` documentation was checked for named resampling behavior (`average`, `sum`, `mode`) and warp controls. Rasterio 1.4.4 documentation was checked for resampling and mask semantics; Rasterio 1.6.0 development documentation was checked for windowed I/O. These documents establish software behavior only. No dataset-specific workflow, geospatial result, runnable helper, or independent evaluation was tested in this build. Check the installed library versions because API details and algorithm availability differ.

## Decision rules and supporting evidence

### choose-aggregation-by-meaning

When: Before any spatial aggregation, resampling, zonal reduction, or combining of rasters, when cell meaning, units, and target statistic are established or can be established.

Action: Define the actual geographic phenomenon, observation/pixel support, target geography and whether the quantity must be conserved, averaged or summarized by class before selecting a raster operator. Select an operation consistent with the variable: use nearest/mode or class-area proportions for categories; area-weighted means for intensive values when the estimand is area mean; sum only when cell values are additive totals or are converted to totals using appropriate cell area; aggregate rates/ratios from their component numerator and denominator where possible; keep uncertainty and class proportions when a single summary loses important variation. Treat GDAL average and sum resampling as specific grid-transfer operators, not as universal replacements for a scientifically specified aggregation.

Limits: No resampling or statistic is universally correct. GDAL weighted average/sum may not implement geodesic area weights or boundary allocation required by a domain analysis. Extensive totals and density values have different units; converting them requires pixel areas in appropriate units. Reconciliation across differing temporal or spatial support requires an explicit estimand and assumptions.

Check: Write down cell semantics, units, output estimand, and weighting formula before coding; use a tiny hand-computable case including unequal areas or partial overlap; test conservation only when theory predicts it, and compare against an independent implementation or direct calculation.

Sources: [https://rasterio.readthedocs.io/en/stable/topics/resampling.html](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [gdalwarp — GDAL documentation](https://gdal.org/gdalwarp.html), [gdalwarp — GDAL documentation](https://gdal.org/gdalwarp.html)

### align-explicit-grid

When: When inputs differ in CRS, affine transform, bounds, shape, pixel orientation, resolution, or destination cells must be explicitly specified.

Action: Define the destination CRS, affine transform, dimensions, extent, and resolution once from the analysis objective; reproject/warp each input to that same grid with an explicit resampling method appropriate to data semantics. Do not infer compatibility from matching CRS or nominal resolution alone. Prefer direct zonal/overlap calculations when precise fractional cell contribution or boundary geometry is material.

Limits: Warping changes values and can introduce interpolation, especially with reprojection or continuous kernels. Nearest is not a generic continuous-data method; bilinear/cubic are not appropriate for class labels, and may overshoot depending on method/data. GDAL average/sum weights and approximations are implementation-specific, not necessarily equal-area or exact geometry overlays.

Check: Compare CRS, transform, width/height, bounds and resolution before and after; assert exact grid equality after alignment, inspect output masks and sampled control cells, and quantify differences from any transformation using a synthetic raster with known alignment/value behavior.

Sources: [https://rasterio.readthedocs.io/en/stable/topics/resampling.html](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [https://rasterio.readthedocs.io/en/stable/topics/resampling.html](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [gdalwarp — GDAL documentation](https://gdal.org/gdalwarp.html)

### preserve-nodata-validity

When: Whenever raster inputs contain nodata metadata, masks, NaN, sentinel values, different coverage footprints, or valid zero values.

Action: Read the valid-data mask explicitly (for Rasterio, use masked=True or read_masks); retain separate validity from numeric values; exclude invalid contributors rather than interpreting them as zero. Track contributor count or valid-area fraction and define whether partial support is accepted, thresholded, or left missing. Propagate the selected mask policy into output nodata/mask rather than relying on an accidental sentinel.

Limits: A mask indicates validity, not why a cell is invalid; per-band masks and dataset-wide masks may differ. A numeric sentinel can overlap a legitimate value. Averages among valid contributors may conceal incomplete coverage, and treating any valid overlap as full support may overstate confidence.

Check: Construct tests where zero is valid and another cell is masked; ensure expected means/sums and output mask, then inspect valid counts/fractions and compare nodata fractions across sources/output. Reopen output and test masks, not just sentinel values.

Sources: [https://rasterio.readthedocs.io/en/stable/topics/masks.html](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [https://rasterio.readthedocs.io/en/stable/topics/masks.html](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [gdalwarp — GDAL documentation](https://gdal.org/gdalwarp.html)

### reconcile-with-explicit-policy

When: When multiple rasters overlap, disagree, have different vintages/support, or must be combined into a single product.

Action: First harmonize units, temporal reference, grid and validity policy. Then state an explicit source precedence, quality/uncertainty weighting, compositing rule, or constraint-based adjustment. Use average only when averaging comparable values is the intended estimator; use mode only for categorical majority and document its tie behavior; if no defensible reconciliation exists, preserve source-specific values and an overlap/difference/uncertainty layer rather than suppressing disagreement. Record provenance and retain diagnostics.

Limits: A mathematical merge operator cannot decide which source is authoritative or whether differences are errors. Naive mean across sources is not justified by equal weighting alone; source values may have different support, calibration, dependence, or quality. Sum is generally not a reconciliation rule for alternative estimates of the same quantity.

Check: Produce overlap-only difference/residual and source-contribution summaries before and after; inspect seam patterns and masks; test known synthetic disagreements where priority/weights should produce known outputs; check stated constraints/conservation and preserve source identifiers.

Sources: [gdalwarp — GDAL documentation](https://gdal.org/gdalwarp.html), [gdalwarp — GDAL documentation](https://gdal.org/gdalwarp.html)

### reproducible-efficient-implementation

When: When implementing raster workflows in Python, especially with large datasets or chained reprojection/aggregation.

Action: Use Rasterio/GDAL for explicit geospatial grid and warp operations and NumPy/xarray for array reductions where grid semantics are understood. Pass destination CRS/transform/shape and resampling explicitly; set output dtype, nodata/mask, compression and metadata deliberately. For larger-than-memory rasters, process block-aligned windows or chunks, maintaining corresponding output window transforms. Preserve units, descriptions, timestamps, method/version/source metadata. Reopen outputs and compare with independent calculations on windows.

Limits: APIs and algorithm availability differ by GDAL/Rasterio versions and drivers. Windowing does not automatically make neighborhood operations safe at chunk boundaries; implement halos or global state as required. Floating reductions may vary slightly with ordering; categorical class codes must not be interpolated. Never assume copying source metadata gives correct output grid/dtype/nodata.

Check: Check installed Rasterio/GDAL versions and chosen enums; reopen the written raster and compare CRS, transform, dimensions, band count, dtype, nodata/masks, units and tags with intended specs; validate pixel samples and full-raster valid count/sum/min/max or domain-specific conservation against an independent small-case computation.

Sources: [Windowed reading and writing — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/windowed-rw.html), [Windowed reading and writing — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/windowed-rw.html), [gdalwarp — GDAL documentation](https://gdal.org/gdalwarp.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No supplied raster dataset or domain-specific workflow was tested; guidance must be adapted to cell semantics, target estimand, CRS, area model, and source provenance.
- Executable helper checks are self-authored and cover a small NumPy masked/weighted mean only; they do not validate GDAL/Rasterio warping, zonal aggregation, geospatial area weighting, or real raster I/O.
- No independently supplied reference suite or external/unseen-task validation was available; publication does not establish general correctness or improvement over a baseline.
- Official documentation inspected includes Rasterio 1.4.4 stable docs and Rasterio 1.6.0 development windowed-I/O docs, plus GDAL gdalwarp docs; confirm behavior/API against installed versions.
