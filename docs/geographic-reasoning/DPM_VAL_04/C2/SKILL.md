# Python GIS missing-data assessment

## Purpose and scope

Use this skill to describe missingness and data coverage in tabular, vector, and raster GIS inputs, diagnose plausible patterns, and report limitations. It is **not** an automatic cleaning, causal diagnosis, or imputation recipe. Establish the analysis question and intended unit before selecting metrics: attribute cell, feature, raster pixel/band, spatial unit, time point, or expected coverage unit. If the question or schema is underspecified, proceed with clearly labelled descriptive summaries and ask only for details needed to support stronger interpretation.

Assume Python with pandas and, as applicable, GeoPandas/Shapely or Rasterio. Inspect library/file versions and metadata because behavior varies. `missingness.py` beside this file contains a small pandas summary helper; it is not a replacement for GIS-specific mask, geometry, applicability, or coverage checks.

## Geographic observation process governs missing-data diagnosis

**A spatial gap is not inherently a data-processing error, and a numeric zero does not necessarily mean a missing observation.** Establish what was supposed to be measured, where and when, and which locations or populations were eligible for observation before choosing a missing-data metric or remedy.

Distinguish absent facilities/measurements, no sampling effort, excluded or inaccessible locations, nondetection below a sensor threshold, invalid raster masks, true empty geometry and structurally inapplicable attributes. These statuses can correspond to completely different geographic phenomena. A low density of monitors may reflect placement along roads or cities; unobserved rural areas should not be automatically mapped as low pollutant concentrations. A coastline NoData mask may represent water, not faulty land coverage.

**Choose geographic diagnostics from how data were produced:** map source footprints, eligible survey areas and time windows; inspect missingness by terrain, settlement, population, administrative boundaries, sensor swaths and source agency where relevant. Ask whether spatial clustering of missing values threatens the specific comparison or bias of interest, rather than assigning one overall percentage to all geographic questions. Treat MCAR, MAR and MNAR as unverified modeling assumptions unless the study design supports them.

**Decision sequence:** define the real observation universe, distinguish status categories, examine coverage geography and sampling mechanism, choose spatial/support-specific metrics, then decide whether exclusion, modeled imputation or a bounded descriptive result is justified. Do not interpolate away unobserved landscapes or invent source zeros to simplify coding.

## Core concepts and choices

- **Missing value vs. missing record/coverage:** a null attribute on a known feature differs from a feature never captured, absent in the target layer, or outside the sampled/covered domain. Estimating absent-feature coverage requires an independently defined expected universe or reference layer.
- **Null vs. empty vs. invalid:** `None`/`NaN`/`pd.NA` are null-like; blank strings, sentinel codes, invalid values and empty geometries require separate interpretation. Missing geometry is unknown; an empty geometry is a geometry object with no coordinates. Neither is synonymous with an invalid-but-present geometry.
- **Structural inapplicability:** a field that does not apply to a record is not necessarily an unknown value. Keep applicability/exclusion distinct from missingness and define eligible denominator for each metric.
- **Mechanisms:** MCAR means missingness independent of observed and unobserved values; MAR means conditionally independent of the missing value given observed variables; MNAR retains dependence on unobserved value(s). These are assumptions about a data-generating process, not labels discoverable from a missingness map. Observed-data diagnostics can reveal associations with measured variables but cannot, by themselves, establish MAR or exclude MNAR.
- **Missingness fraction:** always name numerator, denominator, analysis unit, and exclusions. Cell-level rate can hide entire blank features, a data-source boundary, time-specific loss, spatially clustered nulls, or an incomplete geographic footprint.

## Workflow: choose methods by question

### 1. Establish the data universe and conventions

Record input source/layer/band, dimensions and feature count; field types and descriptions; CRS, extent, resolution, raster transform and nodata/mask metadata; observation time/source; join keys; and any known survey or acquisition design. Inspect raw value frequencies, null counts, sentinels and blanks before changing values. Ask what each code (`-9999`, `0`, `NA`, whitespace, etc.) means. Do not treat zero, infinity, empty text, empty geometry or invalid geometry as missing by default. Preserve raw data and add documented masks/flags; do not silently rewrite source values.

For pandas, `isna()` detects pandas-recognized NA values, but does **not** treat empty strings or infinity as missing. Use explicit per-field sentinel/token rules only when schema/provenance supports them. For vector geometry, report `geometry.isna()` and `geometry.is_empty` separately; test validity independently if relevant. A missing geometry can prevent spatial operations, while an empty geometry can be a legitimate operation result. For raster, use Rasterio's `read_masks(band)` (nonzero means valid) or `read(band, masked=True)` (True in the masked-array mask means invalid); inspect per-band masks and nodata metadata. A numeric nodata code can collide with a valid value, especially integer rasters; valid zero pixels are possible. Resolve conflict from data provenance/independent reference if possible; otherwise give alternative counts or mark uncertainty.

### 2. Calculate metrics at relevant units

For every field report at least missing count, eligible denominator, missing proportion, and observed count. Check that missing + observed equals eligible. For multiple fields, add per-feature number/proportion of missing attributes and a co-missingness pattern or matrix when useful. Group by meaningful source, time, geography, survey stratum, or other observed variables if this can reveal consequential differences. Include groups with zero eligible records and return an undefined rate (not zero) when denominator is zero.

For rasters, summarize each band using the correct validity mask; state whether denominator is all pixels in the grid or only pixels inside a defined AOI, and record the grid/CRS/extent. For vector data, summarize null and empty geometry counts, then relevant attribute metrics. For mapped rates, show denominator/count alongside proportions; use an appropriate projected area or an explicit sampling/area-weighting design if interpreting areal coverage. Do not equate a record-weighted rate to area coverage.

For joins, inspect key uniqueness, unmatched keys, duplicate matches, CRS alignment and spatial predicate before interpreting newly introduced nulls. A join miss can be a key/coverage problem rather than a missing source attribute. Keep invalid-value checks (range/domain, geometry validity, impossible dates) separate from missingness counts.

### 3. Describe patterns; select inferential diagnostics cautiously

Start with tabulations, co-missingness patterns, maps of per-field indicators/rates and stratification by plausible observed predictors, date, source, collection method or sampling frame. A mapped cluster may indicate batch failure, access constraints, sensor footprint, administrative boundary, sampling design, or a real process; it does not identify cause. For a spatial clustering statistic (for example, Moran's I on a binary missingness indicator), define the spatial units, neighborhood/weights and treatment of islands; consider spatially appropriate permutation or model-based uncertainty, multiple testing for local statistics, and sensitivity to weights/scale. Do not use an iid test/model when spatial or temporal dependence/design invalidates its uncertainty. Logistic regression of a field-specific missingness indicator on fully observed auxiliary covariates can describe conditional association; it does not prove a mechanism. Avoid treating a nonsignificant association as evidence of MCAR.

Use mechanism language only as a bounded assumption: for example, “missingness is associated with region and month in observed data; MAR conditional on these variables is an unverified working assumption.” The missing value itself is unavailable to test whether missingness depends on it. Seek collection-process knowledge and auxiliary variables; if downstream estimates matter, compare plausible assumptions (including MNAR sensitivity scenarios) rather than claiming a test selected the true mechanism. Do not impute by default. If explicitly asked to impute, define target, model, covariates, spatial/temporal structure, validation and uncertainty before choosing a method.

### 4. Implement reproducibly and verify

Small pandas example:

```python
import pandas as pd
from missingness import summarize_missing

summary = summarize_missing(
    gdf.drop(columns=gdf.geometry.name),
    sentinels={"population": [-9999]},  # only if source defines this as missing
)
# For geometry report separately:
geometry_missing = gdf.geometry.isna().sum()
geometry_empty = gdf.geometry.is_empty.sum()
```

The helper reports column-level counts and proportions; it does not mutate inputs or infer sentinels. It preserves zeros and empty strings unless explicitly configured as sentinels. For rasters, report `src.nodata`, `src.mask_flag_enums`, and masked counts per band; for example `arr = src.read(1, masked=True)` then `int(arr.mask.sum())`. Confirm mask polarity before counting, and be careful that `dataset_mask()` combines bands differently from an individual band's mask. For geometry validity use an explicit validity check in addition to null/empty summaries.

Verification should expose errors, not merely restate the summary:

1. Reconcile missing + observed = eligible for each field, group, band and feature universe; check output dimensions and include zero-denominator cases.
2. Independently recompute several counts from raw values/masks; inspect exact examples of each sentinel and a sample of mapped gaps.
3. Confirm input data were not modified, zeros and legitimate categories were retained, CRS/extent/grid alignment is correct, and join keys did not multiply/drop records unexpectedly.
4. Use hand-built fixtures with `None`, `NaN`/`pd.NA`, empty string, zero, explicit sentinel, empty/missing geometry, and opposing raster mask polarity. Record expected counts before implementation. Test for all-missing and zero-row data.
5. Check maps for correct layer, projection, denominator, legend and boundary effects; inspect rendered pixels if a visual judgement is material. A map is a diagnostic, not proof of mechanism.
6. Report package versions, missing-data definitions, exclusions, denominators, methods, key findings, uncertainties and next steps. Separate observed facts from assumptions and causal speculation.

### Geographic missingness falsification

Where relevant, compare a sensor-poor rural district with a monitored urban district, a coastal masked raster boundary, an inaccessible survey area and a population with systematically suppressed small-area counts. Check whether apparently complete measurements cluster only where collection was easy. Investigate source design and geography before assuming a spatially random missing process or applying interpolation. Report how the remaining observational support may limit conclusions about unobserved places; a correct missing-value count cannot by itself validate spatial representativeness.

## Common errors and appropriate outcomes

- Applying `.isna()` and assuming blank strings or sentinel codes were detected; or replacing all zero values. **Outcome:** incorrect rates and possible loss of valid data. **Check:** compare raw frequencies and authoritative field definitions.
- Treating empty geometry as null or valid geometry as spatially usable without validity checks. **Outcome:** wrong feature-quality count or failed overlays. **Check:** separate missing, empty and invalid flags.
- Reporting a percentage without eligible universe, count, or unit; comparing a cell fraction with area fraction. **Outcome:** opaque/non-comparable rates. **Check:** denominator reconciliation and explicit spatial weighting.
- Conflating absent features with null attributes; interpreting spatial join NAs as original data gaps. **Outcome:** coverage/relational error described as attribute missingness. **Check:** expected universe, key integrity, unmatched/duplicate records, CRS and predicate.
- Using raster `nodata=0` uncritically or reversing mask polarity. **Outcome:** valid pixels are declared missing or vice versa. **Check:** per-band metadata/mask, known pixels, valid/masked total and provenance.
- Calling a pattern MAR/MNAR or causal based on a map, a p-value, or a model using only observed variables. **Outcome:** unjustified mechanism claim. **Check:** phrase evidence descriptively; expose assumptions and test sensitivity.
- Assuming missingness is harmless because its percentage is small, or imputing automatically. **Outcome:** consequential localized/whole-feature bias hidden by an overall rate. **Check:** examine where/for whom/when missingness occurs and connect impact to task.

A useful result identifies whether missingness is negligible or consequential **for the stated use**, describes where and in which variables it occurs, documents uncertain encodings and denominators, and gives evidence-backed recommendations. There is no universal acceptable missing percentage.

## Sources and evidence limits

- pandas 2.1.4 `Index.isna` semantics: <https://pandas.pydata.org/pandas-docs/version/2.1/reference/api/pandas.Index.isna.html> (behavior is versioned; verify current environment).
- GeoPandas, “Missing and empty geometries”: <https://geopandas.org/en/stable/docs/user_guide/missing_empty.html>.
- Rasterio, “Nodata Masks”: <https://rasterio.readthedocs.io/en/latest/topics/masks.html>.
- Pham, Pandis & White, “Missing data 2. Missing data mechanisms: MCAR, MAR, MNAR, and why they matter” (peer-reviewed methods article; clinical examples, general mechanism definitions): <https://discovery.ucl.ac.uk/10150989/2/Pham_Missing%20data%2C%20part%202.%20Missing%20data%20mechanisms_AAM.pdf>.

The sources support library semantics and general missing-data concepts; GIS-specific choices such as spatial weights, grid/AOI denominator, area weighting, sampling design and which sentinels are valid remain task-specific. No results on a future dataset are assumed.

## Decision rules and supporting evidence

### preserve_raw_missing_semantics

When: Before calculating missingness on vector/tabular or raster data, whenever raw encodings, geometry state, or nodata conventions are not explicitly known.

Action: Inventory field types, value frequencies, schema/metadata, null markers and raster masks/nodata. Keep raw values; create explicit documented indicators for confirmed sentinel codes or whitespace-only strings rather than mutating inputs. Treat missing geometry (`isna`) separately from empty geometry (`is_empty`); for rasters prefer band/dataset masks or masked reads after verifying nodata metadata and mask polarity; do not classify zero as missing without source semantics.

Limits: Pandas isna does not mark empty strings or infinity as NA. Sentinels are domain-specific. Empty geometry may be meaningful/valid, distinct from unknown geometry. Raster mask/nodata metadata can conflict with actual values, particularly zero-valued integer rasters. Retain unresolved ambiguity as an explicit limitation.

Check: Compare raw and normalized frequency counts, null/mask counts and geometry classifications. Confirm zeros/categories and feature counts are preserved and document any sentinel mapping. For raster, report each band's nodata value, mask flags and valid/masked counts; inspect representative known pixels.

Sources: [pandas 2.1.4 documentation](https://pandas.pydata.org/pandas-docs/version/2.1/reference/api/pandas.Index.isna.html), [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html), [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

### define_units_and_denominators

When: When summarizing missingness across fields, records, raster cells, or joined spatial/time units.

Action: Define the geography and observation process first: where measurement was expected, eligible populations/sites/cells, dates, source coverage and reasons some locations were never sampled. Then report observed and missing values against a scientifically valid denominator, distinguishing geographic noncoverage, structurally inapplicable, suppressed, excluded and genuinely unknown records instead of conflating all into missing. Include whole-feature missingness and relevant subgroup/time summaries. For rasters calculate per band from the correct mask and report extent/grid/CRS and whether denominator is all grid cells or only area of interest. For spatial joins, test keys, duplicates and unmatched records before interpreting missingness.

Limits: Do not interpret row-wise counts as spatial area coverage unless a valid area-weighting/sampling design supports it. A missing feature in a layer is not equivalent to null attribute for a known feature; assess coverage against an independently defined expected universe. Percentages can be undefined when eligible denominator is zero.

Check: Check missing+observed equals eligible denominator for every field/group/band, and total features/cells reconcile to dimensions. Test duplicate/unmatched join keys and zero-eligible groups; state excluded records and denominator for every percentage.

Sources: [Microsoft Word - Pham_Missing data, part 2. Missing data mechanisms_AAM.docx](https://discovery.ucl.ac.uk/10150989/2/Pham_Missing%20data%2C%20part%202.%20Missing%20data%20mechanisms_AAM.pdf)

### describe_patterns_without_causal_overclaim

When: After constructing field-specific missingness indicators and establishing the data universe, when explaining observed missingness structure or recommending diagnostics.

Action: Summarize co-missingness (patterns/matrix), map indicators or rates in appropriate spatial units, stratify by credible observed covariates, time, source, acquisition/survey design, and model missingness indicators against observed auxiliary covariates when scientifically useful. For spatial clustering, use a defensible neighborhood/weights definition and spatially appropriate uncertainty (e.g. permutations respecting design, block/bootstrap or spatial model); report descriptive associations and uncertainty, not mechanism proof. Use MCAR/MAR/MNAR as assumptions about dependence of missingness on observed/unobserved values, not classifications established by a heatmap or non-significant test. Seek data-collection provenance and sensitivity analyses for MNAR scenarios if downstream inference depends on it.

Limits: Observed data cannot reveal dependence on the missing value itself without additional assumptions/design/auxiliary data; failure to detect association is not evidence of MCAR. Spatial autocorrelation violates naive independent-row inference. MCAR tests do not establish MAR; MAR/MNAR are generally not distinguishable by observed-data diagnostics alone. Do not infer causes from maps.

Check: Recompute indicator patterns from normalized source data; inspect maps for CRS/extent/denominator mismatches; audit covariates used and spatial/time dependence assumptions. If using a test/model, report specification, sample size, effect sizes and uncertainty; check sensitivity to neighborhood or strata choices. Phrase conclusions as observed patterns plus explicit unverified assumptions.

Sources: [Microsoft Word - Pham_Missing data, part 2. Missing data mechanisms_AAM.docx](https://discovery.ucl.ac.uk/10150989/2/Pham_Missing%20data%2C%20part%202.%20Missing%20data%20mechanisms_AAM.pdf), [Microsoft Word - Pham_Missing data, part 2. Missing data mechanisms_AAM.docx](https://discovery.ucl.ac.uk/10150989/2/Pham_Missing%20data%2C%20part%202.%20Missing%20data%20mechanisms_AAM.pdf), [Microsoft Word - Pham_Missing data, part 2. Missing data mechanisms_AAM.docx](https://discovery.ucl.ac.uk/10150989/2/Pham_Missing%20data%2C%20part%202.%20Missing%20data%20mechanisms_AAM.pdf)

### compute_and_audit_python_summaries

When: When operationalizing assessment in Python for DataFrame/GeoDataFrame attributes or raster bands, especially if interpreting library null behavior or mask polarity.

Action: Use pandas isna as the baseline for supported NA scalars, but add only explicitly approved sentinel/token predicates; keep geometry separate from ordinary attributes. In GeoPandas report geometry missing and geometry empty independently. For rasterio use read_masks (nonzero valid) or read(masked=True) (True in masked-array mask means invalid), check mask/nodata metadata per band and avoid zero-value assumptions. Build non-mutating summaries and validate counts against known dimensions and independent raw frequencies.

Limits: Library and file-format behavior is version/driver-specific. A helper for pandas columns does not account for geometry missing/empty, raster masks, structural inapplicability, invalid values, or feature coverage gaps; those need separate checks. Do not apply table row-count logic to raster area coverage or spatial joins without harmonized units.

Check: Run small known-answer and adversarial tests for NaN/None/pd.NA, empty string, legitimate zero, sentinels, empty/missing geometry, and raster mask polarity. Assert input frames remain unchanged and counts/rates reconcile. Record actual library versions and test unavailable GIS packages explicitly rather than extrapolating.

Sources: [pandas 2.1.4 documentation](https://pandas.pydata.org/pandas-docs/version/2.1/reference/api/pandas.Index.isna.html), [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html), [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable helper is limited to pandas DataFrame column summaries with pandas-recognized NA plus caller-declared scalar sentinels; it does not assess geometry, raster bands, structural inapplicability, invalid values, group summaries, joins, or absent-feature coverage.
- Four builder-authored JSON cases passed; no independently supplied reference suite or unseen-task evaluation was available.
- GeoPandas missing-vs-empty behavior and Rasterio 1.4.4 mask polarity were separately checked with small in-memory examples, not a diverse set of real-world GIS formats/drivers.
- Recommendations for spatial diagnostics depend on sampling design, CRS, spatial weights, temporal structure, and task-specific metadata; package does not implement spatial inference or imputation.
