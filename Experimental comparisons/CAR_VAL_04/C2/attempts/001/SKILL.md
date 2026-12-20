# Terrain map validation with Python

## Purpose and scope

Use this skill to validate georeferenced terrain rasters (DEM/DTM/DSM, bathymetry when documented) and products derived from them. Validation ranges from file/grid/mask integrity and exploratory artifact checks to independent elevation accuracy testing and derivative verification. It is not terrain correction, a universal certification scheme, or a cartographic styling guide. First identify the user's intended use and any governing product specification; do not impose universal thresholds.

Assume rasters may be tiled or mosaicked and may arrive with checkpoints, point/line references, or another raster. Surface meaning, CRS, vertical datum/units, accuracy class, library versions, and tolerances may be missing. Work usefully with incomplete evidence: run checks unaffected by unknowns, label blocked checks, and limit claims. A second raster is not necessarily truth.

## Geographic terrain processes determine validation

**A terrain raster can be structurally correct while physically misrepresenting the landscape.** First establish whether the question requires bare-earth elevation, vegetation/building surface, bathymetry, drainage, slope or landform relief, and at what landform scale.

Define the sampled surface, acquisition method/date, horizontal and vertical datum, height units, spatial support, measurement accuracy and geomorphic context. Select independent reference elevations from relevant terrain strata, such as ridges, valleys, steep slopes or built/forested areas, when available. Reference checkpoints must represent the same surface and datum, not merely plausible locations.

Diagnose suspected pits, peaks, tile seams, striping and sudden slopes as competing possibilities: actual landforms, source-method differences, vertical reference offsets, void fill, mosaicking or resampling. Do not flatten a real closed basin merely because a flow-direction tool treats it as a sink. Choose slope/aspect neighborhoods and horizontal–vertical conversion according to actual surface and feature scale. Hillshade is a visual portrayal, not an independent elevation measurement.

**Evidence contract:** geographic terrain use and target feature scale; source support, datum and reference quality; process-specific invariants; candidate anomalies and alternative explanations; and distinct verdicts for raster integrity, geographic placement, independent accuracy and suitability for the intended physical inference.

## Validation concepts

- **Grid and references:** CRS, coordinate units/axis semantics, affine transform, resolution, dimensions, bounds, alignment, pixel interpretation, vertical datum, units, scale/offset, and acquisition date. Horizontal and vertical reference systems are distinct.
- **Validity mask:** nodata metadata and per-band/dataset masks define which cells may be analyzed. Mask sense varies by API; Rasterio's GDAL valid-data mask uses nonzero for valid while NumPy masked arrays use `True` for invalid. Numeric zero may be a legitimate elevation.
- **Accuracy vs consistency:** internal smoothness, neighbor agreement, tile continuity, plausible derivatives, or agreement with another DEM are not absolute accuracy. Accuracy requires suitable independent reference observations, compatible surfaces/datum/units and alignment, and a defensible sampling design.
- **Residuals:** define sign explicitly, e.g. `DEM - reference`. Bias, RMSE, MAE, median, spread, and absolute-error quantiles answer different questions. RMSE includes systematic bias; it does not show where errors occur. Map residuals and stratify when appropriate.
- **Scale and terrain:** resolution, interpolation, neighborhood size, terrain type, land cover, and edge handling affect diagnostics. A real cliff, ridge, water body, building/canopy, mine, or depression may look like an artifact.
- **Derivatives:** slope/aspect/hillshade depend on horizontal and vertical units, grid spacing, algorithm, resampling and masks; derivative error can be much larger than elevation error.

## Decision workflow

### 1. Establish the contract before analysis

Ask what the surface represents, intended use/scale, expected accuracy or governing specification, area and epoch, and whether the request is accuracy, data-integrity, artifact, or derived-product validation. Inspect raster metadata, source documentation and a small sample before calculating anything. Record software versions.

With Rasterio, inspect `crs`, `transform`, `width`, `height`, `bounds`, `res`, `dtypes`, `nodatavals`, `read_masks()`, `units`, `scales`, `offsets` and tags. Check for missing/implausible CRS, unexpected rotation, non-square or nonuniform pixels, mismatched grids, valid-data holes, suspicious mask/nodata conflicts, NaN/Inf, and integer quantization. Do not infer vertical datum, units, DSM/DTM semantics, or valid zero values from pixel ranges alone. Unknown vertical units block absolute vertical accuracy and may block terrain derivatives, but not necessarily descriptive coverage or seam checks.

Use the dataset mask explicitly (for example, `src.read(1, masked=True)` or `src.read_masks(1) != 0`). When comparing rasters, determine a target grid and resampling method consciously; preserve originals. Nearest neighbor is not universally best: continuous elevation commonly uses an interpolating method, but any resampling changes values and may smooth artifacts. Never align by array shape alone.

### 2. Select a defensible reference design

For an accuracy claim, determine whether checkpoints were held out from calibration; whether their accuracy is materially better than the target and known; whether they are spatially distributed and representative of relevant land cover/terrain; whether reference and candidate measure the same surface; and whether horizontal/vertical CRS, datum, units, epoch and sampling agree. Include the reference uncertainty and its treatment when the governing standard requires it. Avoid clustered checkpoints masquerading as independent spatial evidence.

For point checkpoints, transform coordinates into the raster CRS with a documented coordinate operation, sample valid cells, and state whether center-cell, bilinear, or another sampling method was used. Check horizontal co-registration because a small horizontal offset on a steep slope creates apparent elevation residuals. Exclude points only using predeclared, defensible criteria and retain every exclusion and reason. For DEM-to-DEM comparisons, align grids and masks, identify surface/time differences, and call the result agreement/difference unless independence and truth status are established.

Compute residuals with an explicit convention (`candidate - reference`). Report sample count, mean bias, median, RMSEz, MAE, a robust spread/quantiles, and per-point records; map residuals and inspect patterns by location, slope, land cover and acquisition/tile where relevant. Use the named current standard's required statistic, strata, confidence interpretation, sampling minimum and reference-error procedure for a compliance verdict. No metric or checkpoint count is a universal pass threshold. If no independent suitable reference exists, say “absolute accuracy not assessed.”

A small NumPy helper is provided in `terrain_validation.py`; it summarizes a precomputed residual vector, not raster alignment, reference suitability, uncertainty, or compliance. See `tests_terrain_validation.py` for self-authored examples.

### 3. Diagnose internal defects without turning flags into findings

Use several complementary checks chosen for the suspected issue:

- **Coverage/voids:** valid-data fraction, nodata/NaN/Inf cells and connected void patches; compare with the stated footprint and tile boundaries.
- **Spikes/pits/local anomalies:** masked local residuals against a robust neighborhood statistic, optionally at more than one scale. A statistical outlier is a review candidate only; preserve legitimate terrain breaks.
- **Seams/stripes:** sample profiles across joins; compare elevations and slope/derivative behavior on both sides; map repeated directional patterns. Tile offsets may be a source seam or may reflect datum/date differences.
- **Surface plausibility:** examine hillshade from more than one illumination direction, slope/aspect, contours, histograms and zoomed imagery. Use them to locate suspicious patterns, not to prove accuracy.
- **Hydrologic behavior:** if drainage is a requirement, inspect sinks, flats, flow continuity, and breaklines against known drainage and the intended hydrologic model. Some sinks are real; do not fill all depressions by default.

Use robust statistics and context. Avoid arbitrary elevation ranges, one global slope cutoff, or a fixed neighborhood scale. Quantify flagged cells/area and spatial clusters, show parameter choices, inspect representative positives and negatives against source data, and separate confirmed defect, warning, and unverified candidate. Do not repair the source while validating it; if remediation is requested, preserve the original and rerun checks on a versioned output.

### 4. Validate derived terrain products

For slope/aspect/hillshade, establish horizontal grid spacing and units and elevation units/scale. GDAL `gdaldem` generally assumes x, y and z units match; its automatic scale behavior for slope/hillshade is version-dependent (documented from GDAL 3.11), and geographic coordinates can be problematic at high latitudes. Prefer a suitable projected analysis grid or explicitly set and test scale factors. Do not copy a scale factor from an unrelated latitude, CRS or unit setup.

Record algorithm (e.g., Horn or Zevenbergen–Thorne), parameters, input and output units, resampling, nodata/edge behavior, and software versions. Distinguish slope degrees from percent; confirm aspect's azimuth convention and flat-cell treatment. Test on a synthetic plane with known rise/run, an exact flat, a masked edge, and a known direction. Compare an interior sample against documented/independent computation and inspect borders separately. A plausible-looking hillshade is not evidence of elevation accuracy.

For contours, verify interval, datum, interpolation, topology and elevations at selected crossings. For hydrologic products, verify conditioning, flow direction, flats/sinks and known drainage against intended use; conditioning parameters are not universal. Report derivative validity separately from source-DEM accuracy.

### 5. Report what evidence supports

Use pass/fail only against an explicit requirement. Otherwise use “observed,” “warning,” “not assessed,” or “candidate artifact.” Separate metadata/grid integrity, data coverage, internal diagnostics, absolute accuracy, derivative correctness and fitness for intended use. For each result retain input IDs/checksums where feasible, software versions, parameters, coordinate operations, grid and resampling, mask rules, exclusions, counts/area, residuals, maps, requirement and evidence. Give affected locations/extent, severity and next verification step. State facts, assumptions and unknowns separately. Do not claim compliance from an RMSE alone or invent thresholds when the user supplies none.

## Python implementation pattern

Prefer Rasterio for windows, masks and georeferencing, NumPy for masked numeric calculations, pyproj for explicit coordinate transformations, and GDAL/`gdaldem` or a chosen terrain library for derivatives. Pin or report versions and inspect installed API signatures; GDAL/Rasterio combinations and defaults change.

For large rasters, use windowed reads and aggregate counts/sufficient statistics rather than loading the entire surface. For each operation preserve a validity mask and ensure no nodata sentinel participates in arithmetic. Match CRS, transform, dimensions and pixel alignment before cellwise comparison. Use explicit coordinate transforms rather than assuming coordinates are in the raster CRS. For reproducibility save a machine-readable finding table and diagnostic rasters/maps with CRS, transform, units, masks and parameters intact.

Avoid: comparing raw arrays from different grids; treating nodata as zero; using a geographic CRS degree spacing as meters; mixing feet and meters or vertical datums; bilinear sampling across voids; judging absolute quality by visual smoothness; reporting only RMSE; treating a second DEM as ground truth; using output edge cells without checking the algorithm; blindly filling sinks; or overwriting inputs.

### Geographic falsification before accepting a terrain product

Where relevant, inspect a steep hillside, valley/depression, ridge, vegetation-covered area and tile seam. Compare anomalies with original elevation, independent topographic evidence and the known acquisition footprint. A pit or peak can be real terrain; a visually smooth raster can conceal a vertical-datum step. Report uncertain cases as suspected artifacts, not definitive errors or reasons to silently repair geography.

## Expected outcome and verification

A useful outcome is not automatically a single pass/fail. It is a reproducible inventory of checked requirements, metadata/mask/grid issues, coverage, suspicious locations and impact, any independent accuracy results with their design/uncertainty, derivative checks, and explicit unassessed properties. Verify by reproducing summaries from retained records, checking synthetic known surfaces, reviewing maps and sampled cells, confirming mask polarity and CRS transformations, and comparing claims against the governing specification. A missing reference should reduce the scope of the conclusion, not erase valid descriptive QA.

## Evidence and validation status

The linked rules and references record supporting passages. Useful primary documentation includes [Rasterio: Nodata Masks](https://rasterio.readthedocs.io/en/stable/topics/masks.html) and [GDAL: `gdaldem`](https://gdal.org/en/stable/programs/gdaldem.html); consult documentation for the installed versions. A [USGS 3DEP project validation report](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_Southern_D23/NV_Southern_3_D23/reports/USGS_NV_Southern_3_D23_Summary_Report.pdf) illustrates product- and terrain-specific review, not general thresholds. The [Penn State ASPRS summary](https://courses.ems.psu.edu/geog892/book/export/html/709) is secondary and edition-sensitive; consult the current governing standard before compliance claims. The helper and tests are self-authored examples, not an independent benchmark or certification.

## Decision rules and supporting evidence

### gate_on_data_semantics

When: Before comparing rasters, interpreting nodata, or computing derivatives, whenever one or more grid/CRS/unit/surface/mask properties are undocumented, suspicious, or potentially incompatible.

Action: Start from the intended physical surface, geomorphic process, necessary feature scale and accuracy. Establish acquisition support and horizontal/vertical references, then inspect CRS and units, affine/grid dimensions, pixel spacing, elevation scale/offset, masks, nodata and valid geographic coverage. Choose checks to match the scientific purpose. Preserve the original grid and mask; align inputs explicitly only after selecting an analysis grid/resampling method. If units or vertical reference remain unknown, restrict conclusions to descriptive checks unaffected by them and state that limits accuracy and derivative results.

Limits: Do not infer vertical datum or surface semantics from numeric ranges alone. Do not treat all zero-valued cells as void or all declared nodata values as invalid without checking the dataset mask and context. Rasterio mask polarity differs between GDAL-style masks and NumPy masked arrays. Record library versions and metadata assumptions.

Check: Use rasterio.open to compare CRS, transform, width/height, bounds, resolution, band units/scales/offsets, nodata/nodatavals, masks and tags; check sample zero/nodata cells against mask and metadata. Validate horizontal and vertical references using metadata/source records, not guesses. Make the mask explicit (e.g. masked=True / read_masks()!=0) before any numeric summary.

Sources: [https://rasterio.readthedocs.io/en/stable/topics/masks.html](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [https://gdal.org/en/stable/programs/gdaldem.html](https://gdal.org/en/stable/programs/gdaldem.html)

### reference_accuracy_only_if_independent

When: When a user asks for absolute accuracy or a compliance/pass statement and candidate reference elevations, checkpoints, or another DEM are available.

Action: First document independence, horizontal co-registration, vertical datum/units, reference uncertainty, surface compatibility, sampling domain/terrain or land-cover strata, and exclusions. Sample the candidate at valid reference locations using a documented interpolation/cell strategy; compute signed residuals and map them. Report n, mean bias, median, RMSEz, MAE, spread and absolute-error quantiles appropriate to the governing method, with strata and caveats. Keep holdout checkpoints independent of calibration. If these conditions fail or no suitable reference exists, report descriptive diagnostics only; do not convert internal agreement into absolute accuracy.

Limits: An RMSE or percentile alone does not prove compliance; apply the named current specification, its checkpoint requirements, sampling design, accuracy class, and any reference-error treatment. Avoid claiming statistical independence for clustered/spatially dependent samples. A second DEM may differ by surface definition, acquisition date, resolution, or processing rather than error. State the sign convention for residuals.

Check: Retain one residual record per checkpoint with coordinates, source ID, stratum, sampled candidate value, reference value, mask/exclusion reason, and residual sign. Recompute metrics from the residual table; check n, missingness, bias and RMSE against a small manually calculated example and map residuals for clustering or systematic spatial/land-cover trends. Compare results only to the exact cited current standard.

Sources: [Vertical Accuracy Standards for Geospatial Data](https://courses.ems.psu.edu/geog892/book/export/html/709), [USGS_NV_Southern_3_D23_Summary_Report_12_10_2024_140417](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_Southern_D23/NV_Southern_3_D23/reports/USGS_NV_Southern_3_D23_Summary_Report.pdf)

### diagnose_artifacts_without_false_alarms

When: When no independent truth is available or when suspicious voids, steps, seams, spikes, striping, edge effects, or unexpected terrain behavior are reported.

Action: Run diagnostics only after masking invalid cells: coverage/void counts and connected components; robust local residuals against a neighborhood or reference surface; seam profiles across tile boundaries; histograms and map/derivative views at several scales. Treat any statistical flag as a candidate, not a defect. Check the source, mask, terrain context, acquisition boundaries, and independent imagery/reference before classifying. Preserve spatial patterns and affected extent in findings.

Limits: No universal elevation range, slope maximum, neighborhood size, or outlier cutoff is valid across all terrain/products. Natural cliffs, cliffs/coast, cliffs created by edits, mine pits, water, canopy, building surfaces, and raster edges can resemble defects. Local filters and derivatives can suppress genuine features or amplify benign noise. A dataset without reference can only establish internal inconsistency/possible artifacts, not absolute accuracy.

Check: For each flagged area, produce georeferenced map/overlay and tabulate valid-data count, flagged-cell count/area, connected patch sizes, distribution, and thresholds/parameters. Inspect candidate cells against source imagery or source elevations; compare multiple neighborhood scales and edge/tile status. Confirm the mask has not removed legitimate zero elevations and review representative false-positive/negative cases.

Sources: [https://rasterio.readthedocs.io/en/stable/topics/masks.html](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [USGS_NV_Southern_3_D23_Summary_Report_12_10_2024_140417](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_Southern_D23/NV_Southern_3_D23/reports/USGS_NV_Southern_3_D23_Summary_Report.pdf)

### derive_terrain_products_with_correct_scale

When: When validating or generating slope, aspect, hillshade, TRI/TPI, contours, or hydrologic products from elevation data.

Action: Confirm source surface, horizontal CRS/grid spacing, vertical units and scale/offset first. For slope/aspect/hillshade, use a metric projected grid where appropriate or correctly account for horizontal and vertical unit ratios; inspect the installed GDAL version and specify scale behavior explicitly rather than relying on version-dependent defaults. Document algorithm (e.g., Horn vs Zevenbergen–Thorne), resampling, edge/nodata treatment, output units (slope degrees vs percent; aspect azimuth convention), and parameters. Check products on simple synthetic planes/known slopes and against a second implementation or known outputs. For hydrology, assess sinks/flats and flow behavior against product intent; don't assume every depression is erroneous.

Limits: GDAL's automatic scale determination for gdaldem slope/hillshade is version-specific (documented starting GDAL 3.11) and geographic-CRS accuracy may be poor at high latitudes; follow its documentation for version and CRS. Resampling may alter terrain, derivatives amplify noise, and a visually plausible hillshade does not establish source accuracy. Hydrologic conditioning is task-dependent; do not fill every sink blindly.

Check: Check units and grid spacing numerically, inspect GDAL/rasterio versions and actual options, and calculate a synthetic plane (e.g., rise/run yields arctan(rise/run)); verify slope units and aspect convention. Compare an interior window to a trusted independent computation, check nodata and border behavior separately, and validate contours against known elevations or flow direction against known drainage when relevant.

Sources: [https://gdal.org/en/stable/programs/gdaldem.html](https://gdal.org/en/stable/programs/gdaldem.html), [https://gdal.org/en/stable/programs/gdaldem.html](https://gdal.org/en/stable/programs/gdaldem.html)

### report_evidence_not_universal_pass_fail

When: At the conclusion of a terrain validation, when evidence is mixed, incomplete, descriptive only, or compared against a named product requirement.

Action: Return findings as pass/fail only for explicit, traceable requirements; otherwise use warning, observed, or not assessed. Separate metadata/mask/grid integrity, internal artifact diagnostics, independent accuracy, derivative correctness, and intended-use fitness. Quantify counts, footprint, locations, severity, parameters, sample size, residual sign, assumptions, exclusions, and software versions. State the requirement and its applicable scope; identify unresolved uncertainty and recommend a next measurement/check rather than force a binary verdict.

Limits: Do not claim absolute accuracy without an adequate independent reference or claim conformance to a mapping standard from an RMSE alone. Example USGS QL/class criteria are specific to the cited edition/quality level/terrain type, not general defaults. Secondary teaching pages may summarize an older standard; use current governing specification for compliance.

Check: Review every claim against a stored finding/requirement/metric and ensure the report distinguishes observed data from assumptions. Confirm all claimed counts and residual statistics reproduce from retained inputs; confirm the cited standard revision, target class, domain and reference protocol are stated. If no requirement exists, avoid invented pass/fail labels.

Sources: [USGS_NV_Southern_3_D23_Summary_Report_12_10_2024_140417](https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/NV_Southern_D23/NV_Southern_3_D23/reports/USGS_NV_Southern_3_D23_Summary_Report.pdf), [Vertical Accuracy Standards for Geospatial Data](https://courses.ems.psu.edu/geog892/book/export/html/709)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validation guidance is general and does not certify compliance with any named mapping specification; consult the current governing standard and local product requirements.
- The included Python helper summarizes residuals only; it does not align rasters, select suitable independent checkpoints, assess spatial dependence, propagate reference uncertainty, or determine compliance.
- Executable checks are self-authored test cases for the residual-summary helper, not independent scientific validation of the full GIS workflow.
- No independently supplied test suite was configured, and no external review or unseen-task evaluation was performed.
- GDAL/Rasterio defaults and APIs are version-dependent; verify installed versions and actual derivative behavior, especially geographic CRS and high latitudes.
