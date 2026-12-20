# Python GIS land-cover data quality assessment

## Capability and boundaries

Use this skill to assess whether categorical land-cover raster/vector products are internally sound and fit a stated use. It covers structural/metadata, spatial, thematic, temporal and reproducibility checks. It does not classify land cover, certify compliance with every jurisdictional standard, or replace domain interpretation. Do not assume the class system, region, scale, date, or acceptable error threshold. Ask for intended use and specification when possible; when unavailable, state assumptions and report descriptive findings instead of inventing criteria.

Keep observed defects, method-dependent diagnostics, and accuracy claims distinct. A file can be syntactically valid but thematically wrong; a visually plausible map is not an accuracy assessment.

## Geographic land-cover meaning determines what counts as an error

**Land-cover quality is not a universal property of valid pixels.** Whether a classification is fit for scientific use depends on the geographic process, class definitions, observation season, source scale and landscape being studied. A land-cover map used to identify agricultural conversion has different required accuracy and class boundaries from a map used to model habitat continuity or urban imperviousness.

Start with the phenomenon and geographic consequence of a wrong class: wetlands misclassified as agriculture, small riparian forest corridors missed by a coarse image, seasonally bare cropland labeled as permanent barren land, or urban vegetation mixed with buildings. Establish the taxonomy/legend and whether it describes land *cover*, land *use*, habitat type or model prediction. Determine source imagery date, seasonal phenology, pixel/patch support, minimum mapping unit, positional error and legitimate within-area mixtures.

**Select evaluation design by geographic inference:** for class-area estimation, sampling frame and probability weights matter; for detecting fragmentation, small patch omission and adjacency matter; for temporal change, consistent legends and comparable phenological periods matter. Verify reference labels using independent, time-aligned observations and appropriate spatial support. A conventional random split of neighboring pixels can inflate thematic accuracy through spatial dependence, while validation only in accessible areas can miss remote-biome failures.

When detecting isolated pixels, sudden transitions, class discontinuities or tile seams, distinguish actual mosaic landscapes, rapid land conversion, land–water transitions and source processing artifacts. A high overall accuracy can coexist with very poor classification of rare but scientifically important wetlands.

**Decision record:** geographic phenomenon and application, class ontology, source observation support/time, important class-specific errors, geographic sampling/independence, relevant accuracy measures and uncertainties.

## Assessment workflow: choose checks to answer the actual question

### 1. Establish purpose, provenance and unit

Identify map/product version, class legend and code crosswalk, intended use, geographic extent, mapping date/period, spatial support (pixel, polygon, point sample), production method if known, source/reference dates, scale/minimum mapping unit, and governing product specification. Record what is unknown. Define whether the question concerns completeness, structural correctness, spatial consistency, thematic agreement, change, area estimation, or fitness for a specific downstream task.

### 2. Preflight structure before interpreting metrics

Inventory files/layers/bands, dimensions, dtype, CRS, transform, resolution, extent, nodata declarations and masks, valid class codes, attribute schema, and metadata. For categorical data, compare observed codes against the authoritative legend; do not infer semantics from numeric order or colors. Distinguish valid class `0` from missing data using the declared mask/nodata behavior; inspect suspicious values and metadata together. Rasterio valid-data masks use nonzero values for valid pixels, but source encodings may differ.

For raster-to-raster comparison, matching nominal CRS and pixel size is not enough: require compatible CRS, dimensions, pixel origin/affine transform, resolution and spatial footprint, or explicitly warp to a stated analysis grid. For vector comparison, confirm CRS is defined and consistent before overlay or distance/area operations. `set_crs` declares coordinate interpretation; `to_crs` transforms coordinates. Never assign an assumed CRS merely to suppress a warning. Select an appropriate projected/equal-area CRS for metric measurements; geographic coordinates are angular units.

For vectors, inspect null/empty geometries, geometry-type expectations, invalid geometries, duplicate feature identifiers, missing/unknown class values, and, if the product is meant to form a coverage, overlaps/gaps. Validity is not positional accuracy. Flag results before changing them. `make_valid` can yield a GeometryCollection or other changed structure; inspect and record repairs, preserve source files, and re-check geometry types and area/class consequences.

**Expected result:** a profile plus explicit pass/warn/fail observations tied to product requirements, not a binary quality verdict.

### 3. Spatial and temporal diagnostics (not substitutes for reference data)

Choose diagnostics based on scale, landscape, class definitions and product design:

- Raster: class frequencies/valid coverage; nodata patterns and edge halos; block/tile seam discontinuities; isolated cells and patch-size/adjacency summaries; unexpected codes; compare adjacent tiles for overlap or gaps.
- Vector: invalid/empty features; duplicate IDs; slivers; unintended overlap/gaps; coverage against a trusted boundary; anomalous areas/perimeters or sudden geometry shifts. Area/distance thresholds must be in a suitable CRS and justified by the specification or mapping scale.
- Repeated dates: quantify transition counts/areas and flag changes inconsistent with known class semantics, time interval, or process constraints; check whether apparent changes align with changed resolution, extent, legend, sensor or production method.
- Visualize/map a sample of flagged cases and inspect original imagery or independent evidence where appropriate.

Do not treat fragmentation, rare transitions, small patches, holes, or rapid change as automatic errors. They can be real landscape phenomena. Minimum mapping unit rules and neighborhood filters alter data and may erase real features; use them only when they are explicit requirements or clearly labeled sensitivity analyses. A plausible transition model or smooth map does not establish correctness.

### 4. Reference-based thematic assessment (only when evidence supports it)

First ask whether reference labels are genuinely independent, sufficiently accurate, spatially/temporally representative, and compatible with the map legend and assessment unit. Document sampling design, selection probabilities/strata, response protocol, date alignment, ambiguity handling, nonresponse and exclusions. Reference observations should generally have stronger evidence than the map under assessment.

Build an error/confusion matrix with axes stated explicitly. In the helper supplied with this skill, rows are reference/true classes and columns are mapped/predicted classes. For unweighted observations, diagonal/total is overall accuracy (OA); producer's accuracy for class i is diagonal/reference-row total (recall; one minus omission rate); user's accuracy is diagonal/map-column total (precision; one minus commission rate). Include reference and mapped support for each class, not OA alone. Poor performance in a rare but consequential class can be concealed by high OA. Empty denominators must be reported as unavailable, not zero.

Sampling design controls inference. With probability sampling and retained inclusion probabilities, estimate error-matrix proportions/accuracy and area using estimators consistent with the design; stratified or unequal-probability samples must not be treated as simple unweighted counts. Use design-consistent uncertainty estimates (confidence intervals or suitable replicate methods). Estimate mapped class area from reference classifications for sample units when area estimation is the goal. Report uncertainty in the reference labels and map/reference temporal mismatch. If the sample is convenience-based, training data, or design details are absent, label metrics as descriptive sample agreement only: do not claim unbiased population accuracy, area estimates, or design-based confidence intervals. Kappa does not repair a poor sample design or replace class-specific accuracy.

The optional `landcover_metrics.py` helper computes a row-reference/column-map matrix and basic unweighted or supplied-weight summaries. A supplied-weight matrix is not, by itself, a complete design-based estimator and the helper does not calculate confidence intervals. Use only correctly defined weights and implement inference appropriate to the actual sampling design. For mapped-point extraction from a raster, first resolve CRS, pixel grid, boundary inclusion, nodata, and mixed-pixel/unit conventions; test sample locations at pixel boundaries and edges.

### 5. Implementation patterns and safeguards

Typical Python components: Rasterio/GDAL for raster metadata, masks, reprojection and windowed reads; GeoPandas/Shapely for vector operations; NumPy for categorical counts; pandas for tabulation; scikit-learn can produce a basic confusion matrix but specify labels/order and sampling weights deliberately. Check installed package versions and signatures; documentation versions may differ from the runtime.

- Treat land-cover codes as categories, not continuous measurements. When a categorical map must be warped, nearest-neighbor preserves a source label; for coarsening, a documented majority/area-fraction aggregation may better match the question. Never bilinear/cubic interpolate class IDs. Record target CRS, transform, resolution, extent, resampling, mask and nodata behavior because these change the comparison.
- Keep validity masks separate from class values; compare only pixels valid in both datasets and report excluded/no-overlap proportions. Avoid silently dropping unmapped codes or reference classes; use an explicit legend crosswalk and report unclassifiable records.
- Use raster windows/blocks for datasets larger than memory. Use each window's transform when converting coordinates or writing georeferenced outputs. For deterministic sampling, record seed, sample frame and sampling probabilities.
- Preserve originals; write derived outputs separately. Record file checksums or stable identifiers when practical, code/environment versions, processing parameters, inputs, and log warnings. Use explicit CRS transformations and do not rely on implicit spatial operations.

### Geographic counterexamples and reference limitations

Inspect an ambiguous mixed pixel, a rare class such as wetland, a narrow habitat corridor, seasonal crop conversion and a source-tile seam when relevant. Check whether independent reference observations are spatially and temporally representative of the real mapped population, not just numerous or easy to collect. If the map performs well overall but systematically misses a small critical class or geographic stratum, report that application-specific failure. Do not relabel a plausible spatial texture as ground truth or infer a land-cover transition solely from mismatched product vintages.

### 6. Verify before trusting results

Validate input assumptions and output invariants, not merely whether code ran:

1. **Counts:** For a small known categorical array, compare class frequencies to hand counts; assert valid counts + invalid counts equal total cells. Check unknown class codes and mask behavior.
2. **Grid/CRS:** Use fixtures with aligned grids, a half-cell shift, differing CRS, missing CRS, and different extents. Confirm exact grid comparisons flag shifts; transformations are explicit and coordinates move as expected.
3. **Confusion matrix:** Hand-check an asymmetric matrix so row/column reversal is detectable; include a rare class, absent class, missing observation, and weighted sample. Compare raw and weighted results; ensure empty-denominator values are `None`/unavailable. Do not infer confidence intervals from helper output.
4. **Spatial diagnostics:** Construct valid/invalid polygons and known overlap/gap, raster seam, isolated cell and valid small patch. Verify flagged geometry is inspected and repairs are not silently accepted. Inspect maps/overlays for suspected edge or alignment artifacts.
5. **Reproducibility:** Re-run identical steps and compare counts, metrics, parameters and output grid; retain a reproducible sample seed and version record. Independently verify a subset against source imagery/reference.

If a result is surprising, check class ordering, nodata/masks, coordinate units, grid origin, reprojection/resampling, boundary rules and sampling design before adjusting the dataset.

## Communicating conclusions

Report dataset/versions, extent/date, intended use, class crosswalk, assessment unit, checks performed, denominators, metrics and uncertainty, exclusions, transformations and unresolved metadata. Separate (a) measured facts, (b) interpretation, and (c) assumptions. Prioritize severity by consequence for the intended use rather than arbitrary thresholds. Recommend actionable next steps, such as authoritative CRS confirmation, reference labeling of a class, grid realignment, edge review, or a standards-specific re-assessment. If there is no user objective or product tolerance, state that fitness cannot be decided while still giving useful descriptive QA findings.

## Sources and evidence basis

- Olofsson et al. (2014), *Good practices for estimating area and assessing accuracy of land change*, Remote Sensing of Environment 148:42–57, doi:10.1016/j.rse.2014.02.015. Basis for probability sampling, response design, design-consistent analysis, area-proportion error matrix, user's/producer's accuracy, confidence intervals, reference uncertainty and documenting deviations.
- Rasterio documentation: nodata masks; windowed reading/writing (1.4.4); resampling (1.4.4); reprojection. These describe library/API behavior, not all product-specific choices.
- GeoPandas `to_crs` API documentation and Shapely `make_valid` API documentation. Treat exact API availability as version dependent; check local environment. Geometry repair consequences are documented, while topical pattern diagnostics here are operational screening recommendations, not evidence of error by themselves.

Evidence collected is authoritative/peer-reviewed material for selected principles and documentation semantics. The helper is self-authored and should be tested in the target runtime; no independent benchmark or independent evaluation is claimed.

## Decision rules and supporting evidence

### structural-preflight

When: Before computing thematic metrics or comparing map layers, especially when metadata are incomplete or data are mixed raster/vector.

Action: Inventory format, band/layer count, data types, CRS, affine transform/grid dimensions, extent, resolution, nodata/mask semantics, valid class codes and attribute schema. Compare raster grids by transform, dimensions, pixel size and alignment, not merely nominal resolution/extent. For vectors inspect null/empty/invalid geometries, expected geometry types, duplicate IDs, class-code domain, overlaps/gaps where specification expects a partition. Treat absent CRS as unknown: do not guess from coordinate magnitude; resolve from provenance or suspend spatial interpretation. Preserve originals; document transforms and repairs.

Limits: No universal class-code domain, tolerance, topology rule, or acceptable missingness exists. A valid geometry or plausible CRS does not prove positional/thematic correctness. CRS assignment and reprojection differ; do not silently apply either.

Check: Test fixtures with valid class value 0 and separate validity mask; nodata; same-resolution but half-cell-shifted grids; absent/mismatched CRS; null/empty/self-intersecting polygon. Confirm preflight reports defects without conflating class zero with nodata or silently assigning a CRS.

Sources: [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/reproject.rst.txt)

### reference-accuracy

When: When independent reference labels/observations exist and the question is whether mapped classes or mapped area estimates are accurate.

Action: Identify the scientific landscape question, class-specific consequences of error and geographic setting (e.g., wetland, urban mosaic, agriculture or riparian corridor) before selecting reference observations. First define target population, map/reference dates, unit of assessment, class crosswalk, sampling frame and intended inference. Prefer probability sampling chosen for the objective and cost; preserve inclusion probabilities/strata/weights. Reference labels require spatial and temporal evidence appropriate to the map and an explicit response protocol (including ambiguous/mixed cases). Build a confusion/error matrix with declared axis order. Report overall accuracy plus per-class user's (precision/commission complement) and producer's (recall/omission complement) accuracy; include support and class prevalence. For stratified or unequal-probability sampling, estimate area-proportion error matrix and metrics using design-consistent weights—not raw counts—and calculate uncertainty consistent with design. Estimate class area from reference labels when estimating area. Report uncertainty and reference-label uncertainty.

Limits: Convenience or training data, uncertain reference, temporal mismatch, spatial autocorrelation, nonresponse, and map/reference legend mismatch compromise inference. Without design metadata, report only descriptive sample agreement and explicitly do not claim population accuracy, unbiased class area, or design-based confidence intervals. Overall accuracy alone hides rare-class failure. Cohen's kappa is not a substitute for documenting design and class-specific results.

Check: Hand-check a tiny confusion matrix with a rare class and an unequal-probability stratified sample; verify axis orientation, weighted vs raw values, producer/user denominator definitions, all class supports, and whether confidence intervals are withheld when the sampling design is unknown.

Sources: [Good practices for estimating area and assessing accuracy of land change](https://research.wur.nl/en/publications/good-practices-for-estimating-area-and-assessing-accuracy-of-land), [Good practices for estimating area and assessing accuracy of land change](https://research.wur.nl/en/publications/good-practices-for-estimating-area-and-assessing-accuracy-of-land), [Good practices for estimating area and assessing accuracy of land change](https://research.wur.nl/en/publications/good-practices-for-estimating-area-and-assessing-accuracy-of-land)

### spatiotemporal-diagnostics

When: When map geometry, class patterns, edges, coverage or repeated dates can be checked against a product specification, neighboring tiles, comparable maps, or expert expectations.

Action: Select scale-aware diagnostics: vector invalid/empty geometry; expected non-overlap, gap or coverage tests; sliver and duplicate-feature review; raster edge/nodata halos, isolated pixels, patch-size/adjacency summaries, and tiled seam checks; for multi-date products quantify transitions and flag abrupt changes inconsistent with established class/process constraints. Use maps and samples to localize findings. Treat pattern rules as review flags, not proof; distinguish legitimate fine-grained mosaics and real rapid change from artifacts.

Limits: Neighborhood filters, minimum mapping units and transition constraints can erase real small features or change information. Geometric validity does not mean accurate boundaries or correct class. Repair tools can alter dimensions/type and rely on assumptions about input rings. Interpret relative to source scale, landscape, class definitions and temporal cadence.

Check: Create controlled invalid polygon and raster examples with known gap/overlap, seam, isolated cell and plausible small patch; ensure diagnostics flag them while preserving originals, report geometry changes, and do not automatically label plausible patches as errors.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html)

### implementation-integrity

When: When writing or scaling a Python QA workflow, especially for raster comparisons or large files.

Action: Use Rasterio/GDAL for raster metadata, masks, windowed I/O and reprojection; GeoPandas/Shapely for vector CRS and geometry checks; NumPy for categorical counts; scikit-learn only for standard confusion-matrix helpers with explicit label order. For categorical rasters use nearest-neighbor when transforming a categorical label map unless a documented aggregation rule (e.g., majority at coarser scale) is the desired estimand; never bilinear/cubic interpolate class IDs. Align grids deliberately, track validity masks separately from class values, exclude invalid pairs, and retain outputs/metadata/logs. Use block/window reads for large rasters; apply window transforms to window-referenced operations. Pin or report library versions and record parameters/seeds.

Limits: Nearest neighbor preserves a sampled class but is not necessarily an ideal scale-aggregation policy. Resampling changes spatial support; document target grid, transform, resolution and nodata handling. Test package APIs against actual environment. Avoid loading whole rasters when memory is uncertain.

Check: Test a 2x2 categorical raster under each intended warp/resampling, verify no new class codes arise under nearest-neighbor, confirm nodata/valid masks are respected and grid geometry is exact; compare windowed class counts to whole-array counts on a small fixture; rerun with same versions/config and compare outputs.

Sources: [Windowed reading and writing — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/windowed-rw.html), [Resampling — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/reproject.rst.txt)

### fitness-and-reporting

When: When synthesizing QA findings into a user-facing conclusion or deciding whether a land-cover product can support an intended use.

Action: Separate observed results, inferred implications, assumptions and unanswered questions. For each finding state dataset/area/date, metric or observed defect, method/denominator, severity relative to the stated use/specification, uncertainty, and actionable next step. Give fitness-for-use by task, scale, class and time—not a universal good/bad label. State when results are descriptive only because reference design or metadata are insufficient. Include material preprocessing, class crosswalk, exclusions, software versions and reproducibility details. Do not invent pass thresholds; derive them from product requirements or user risk tolerance.

Limits: A checklist cannot establish compliance where a jurisdictional/product standard applies. Structural validity and internal consistency do not establish semantic accuracy. Missing metadata can limit inference without making every descriptive finding useless.

Check: Review a mock report containing a high overall accuracy but poor rare-class recall, unresolved CRS, and non-probability sample; confirm it reports findings and limitations without an unsupported pass/fail or population-level claim.

Sources: [Good practices for estimating area and assessing accuracy of land change](https://research.wur.nl/en/publications/good-practices-for-estimating-area-and-assessing-accuracy-of-land), [Good practices for estimating area and assessing accuracy of land change](https://research.wur.nl/en/publications/good-practices-for-estimating-area-and-assessing-accuracy-of-land)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Provisional: no independently supplied reference test suite or unseen-task evaluation was available; the executable tests are builder-authored hand-computed cases.
- The helper only produces weighted/unweighted confusion-matrix summaries; it does not implement design-based estimators, confidence intervals, GIS file I/O, CRS/grid QA, geometry topology, or temporal diagnostics.
- Rasterio/GeoPandas/Shapely examples and external workflows were not run against real production datasets or an independently provisioned GIS environment; check local package versions and product-specific standards.
- Pattern-based spatial and temporal checks are recommendations for screening, not evidence that a flagged pattern is erroneous.
