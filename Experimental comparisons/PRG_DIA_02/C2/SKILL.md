# Python GIS: raster zonal statistics

## Capability and scope

Use this guide when summarizing one or more raster bands within polygon or other zone geometries using Python. It supports choosing the estimand, preparing inputs, selecting an implementation, and checking results. It assumes ordinary georeferenced rasters and vector geometries; it does **not** assume a particular CRS, raster meaning, cell-value scale, zone inclusion rule, or software version. Ask the requester or inspect authoritative metadata when those choices affect meaning. If information is unavailable, report a bounded descriptive result and explicitly state the assumption rather than inventing it.

## Geographic observation and zones determine the statistic

**Zonal statistics summarize a phenomenon under a specific geographic support; their scientific meaning cannot be inferred from the availability of mean, sum or majority functions.** Define the geographic units and the process represented by each raster cell before choosing cell inclusion, aggregation or library.

1. **Determine the source quantity:** Temperature/elevation are intensive fields, population counts are extensive quantities, land-cover codes are nominal classes, probability grids are modeled values, and point-support rasters are not automatically area averages.
2. **Specify what the polygon means:** Administrative unit, floodplain, habitat patch, watershed and service territory have different boundary precision and scientific reasons for aggregation. A highly irregular or narrow zone may intersect cells without containing any cell center.
3. **Derive the estimand:** A zonal sum of population counts can be meaningful on complete aligned coverage, but a temperature sum generally is not. A mean temperature may require valid area weights or time support; majority class can erase ecologically important rare categories; a categorical average of class codes is uninterpretable.
4. **Choose cell intersection from support:** Center-inclusion and all-touched inclusion represent different geographic populations of cells. Fractional coverage may better describe area-dependent phenomena at coastlines, riparian corridors or small polygons, but cannot invent subpixel population or land cover without a justified allocation model.
5. **Handle varying cell areas and coverage:** A geographic-degree grid needs actual ground area for area totals; nodata/cloud masks, partial source footprint and overlapping zones change eligible denominators. A zero valid-cell count must not be disguised as a zero phenomenon.
6. **Interpret apparent spatial patterns:** High zone means can reflect true geography, source resolution, edge membership, zoning choice, nonresidential land, masked regions or misaligned boundaries.

**Decision record:** phenomenon, pixel observation support, zone ontology and vintage, requested statistic and units, cell/area weighting, valid denominator, scale limitations and alternate geographic explanations.

## 1. Define the question before the tool

A zonal statistic summarizes the valid raster cells selected by each zone. First specify:

- **What does a cell value represent?** Continuous measurements (elevation, temperature), categories/classes, counts, proportions, or point-sample values need different interpretations. Check band description, units, category table, `AREA_OR_POINT`, NoData, scale and offset metadata. GDAL describes `AREA_OR_POINT=Area` as a value representing a sampling over a pixel region and `Point` as a point sample at its center; neither should be inferred from appearance alone.
- **Which statistic answers the question?** Mean/sum for average or total of values; min/max/range for extrema/spread; median/quantiles for a robust distribution summary; standard deviation for within-zone dispersion; count for valid selected cells; categorical frequency/majority for class composition. For categories, avoid numeric means/standard deviations unless numeric codes genuinely have quantitative meaning. A majority can tie; confirm how the chosen API resolves ties. Distinguish count of raster samples from physical area or number of people/objects.
- **What are units and transformations?** A stored integer may be scaled or offset; verify metadata and product documentation. If values require conversion, apply the documented transform consistently and preserve provenance. A sum of a density or per-cell rate is not a total unless the cell area/time units are incorporated appropriately.
- **What is the zone-to-cell rule?** Common center-based inclusion selects cells whose center is inside (some implementations also include line cells); `all_touched=True` includes all cells touched by a geometry. They are different estimands, not accuracy levels. Center rules are often sensible for sample grids; all-touched can suit “any overlap” exposure, but can inflate narrow/small zones and share edge cells between adjacent zones. For boundary-sensitive summaries or an areal estimand, use fractional coverage (e.g. `exactextract`) rather than treating either binary rule as exact area weighting.
- **What does “area weighted” mean?** Fraction of a cell covered by a zone is not necessarily physical area weighting when cell areas vary (e.g. geographic grids). For area totals/means, use weights proportional to actual intersection area or cell area × coverage fraction, with an appropriate equal-area/geodesic area method. State the weight definition. For point-sample surfaces, fractional area weighting may not match the scientific model.

## 2. Prepare and inspect the inputs

Before computation, inspect metadata and a small map/sample:

1. Open the intended raster file, subdataset, band, and vector layer explicitly. Record paths/identifiers, band index (many GDAL-based APIs count from 1), layer, software/package versions, and requested statistics.
2. Check both CRSs and bounds. The coordinates must be in the same CRS for masking/overlay. Reproject the **zones** to the raster CRS for extraction, or deliberately warp the raster when a new grid is required. Never assign a CRS to “fix” a mismatch: assignment changes interpretation, while reprojection transforms coordinates. If a CRS is missing or questionable, establish it from reliable source metadata before proceeding; a visually plausible overlay is not proof.
3. Check raster transform, dimensions, resolution, extent, rotation/shear, units and NoData/mask. Check vector geometry types, empties, validity, duplicate/missing zone IDs, and whether features overlap. Repair invalid geometries only with a justified method, and compare before/after geometry/area; do not silently drop zones.
4. Do not resample just to make dimensions or resolutions look alike: zonal extraction can use the native grid. If resampling is genuinely required for multi-raster comparison, choose method by data type (nearest for labels/classes; an appropriate continuous interpolation/aggregation for continuous data), document the target grid, and recognize that values/statistics change. Preserve a reference raster’s exact transform, CRS, dimensions and alignment when a common grid is necessary.
5. Confirm whether stored values already include scale/offset, whether NoData is represented by metadata, a mask, or both, and whether sentinel values may occur as legitimate data. Only override NoData with a verified value; an override replaces the raster metadata value in rasterstats. Also check for NaN/infinite values when applicable.

## 3. Method selection and Python patterns

### `rasterstats`

Use `rasterstats.zonal_stats` for straightforward feature-by-feature summaries and convenient GeoJSON-like or file inputs. It offers common statistics and options such as `band`, `nodata`, `stats`, and `all_touched`. Keep a stable zone identifier and attach returned rows to the original features by order only when the library’s output contract and filtering preserve that order; preferably preserve IDs in a controlled join. Inspect the installed version’s API because defaults/features can change. Minimal pattern (verify names and options against installed version):

```python
from rasterstats import zonal_stats

results = zonal_stats(
    zones, raster_path,
    band=1,                         # GDAL band numbering is typically 1-based
    stats=["count", "mean", "median", "min", "max"],
    all_touched=False,              # explicit center-based rule
    nodata=None,                    # use source metadata unless verified otherwise
)
```

`count` should mean valid raster values used by that statistic, not all geometrically covered pixels. Empty/no-valid-cell zones may return null/None statistics; retain them and report them, rather than converting to zero. `all_touched` changes the selected cell set. Do not use default statistic lists or implicit band/NoData behavior without checking them.

### `rasterio` plus NumPy

Use Rasterio for explicit control, custom statistics, windows, masks, and validation. A typical pattern is `rasterio.mask.mask(src, [geometry], crop=True, all_touched=..., filled=False)` followed by calculations on the resulting masked array. Keep its mask separate from values: do not calculate with filled sentinel values, which can contaminate means/sums. If operating on arrays directly, use the raster’s affine transform and CRS; array shape alone does not locate pixels. For many zones or large rasters, avoid reading the entire raster once per polygon; use windowed reads, spatial filtering, or a zonal library designed for scalable extraction.

### `exactextract`

Use Python `exactextract.exact_extract` when partial cell coverage should matter, especially for small/irregular polygons relative to cell size or area summaries. It calculates cell coverage fractions and can use them to weight operations. It is not automatically correct for every phenomenon: verify the weighting semantics and whether fractions correspond to the intended physical area. Example from its documented high-level interface:

```python
from exactextract import exact_extract

rows = exact_extract(
    "elevation.tif", "watersheds.shp", ["mean", "min", "max"],
    include_cols=["watershed_id"],
)
```

Check supported operations, input adapters, and returned-object behavior for the installed version. Do not assume exactextract weighted summaries are interchangeable with rasterstats center/all-touched results.

## 4. Interpret boundaries, masks, overlaps, and outputs

- **Raster edges:** Zones extending beyond raster extent can legitimately have partial coverage. Distinguish outside-raster cells from source NoData inside raster. Depending on API, these may both be excluded from valid statistics; preserve a valid-cell count and, when needed, a separate coverage diagnostic.
- **NoData:** A NoData sentinel is not a measurement. Honor the raster mask and metadata; do not assume `0`, `-9999`, or NaN has universal meaning. GDAL permits a band NoData value and a NoData mask; verify the selected library handles the file’s representation as intended. Null statistics can mean no valid selected cells, not zero.
- **Overlapping zones:** Independent zonal summaries usually count a raster cell in every zone that selects it. This is valid if zones are independent, but totals are then not additive across zones. If mutually exclusive allocation is required, define a precedence or partition geometry first and verify the partition.
- **Categorical rasters:** Use category counts/proportions/majority, not continuous interpolation or meaningless arithmetic on class codes. For class proportions, denominator should be valid selected cells or an explicitly defined area total; disclose which. Verify category codes and labels against metadata.
- **Statistics:** Mean and median summarize different distributions. A pixel-count-weighted mean differs from an area-weighted mean when cell areas or fractional coverage differ. `sum` of cell values may mean sum of samples, not area-integrated quantity. Confirm API variance/quantile conventions and tie handling where they matter.
- **Output:** Preserve original zone IDs, geometry, CRS, and feature count; add clearly named statistic fields (include band, period, units, and method where ambiguity is possible). Avoid joining only on a non-unique display name. Keep nulls and meaningful zeros distinct.

### Geographic falsification cases for zonal statistics

Inspect a narrow river/floodplain zone, a coastal/water-boundary polygon, a small urban unit with large edge-to-interior ratio and an area partly outside the valid raster footprint where relevant. Compare center and fractional-cell assignments if a conclusion depends on them. Verify that the reported value refers to the actual observed support (not simply an array of included pixel centers) and that categories or intensive fields are not inappropriately summed or averaged. If boundary alignment or pixel resolution materially changes a ranking, report that sensitivity explicitly.

## 5. Verification and expected outcomes

A correct result is reproducible under a stated set of inputs and semantics; it need not match a result computed with a different edge rule, NoData rule, resampling, or weighting. Verify:

1. **Input and transformation audit:** Log input paths/layers/bands, CRS, transform/resolution, NoData/mask, units/scale-offset, selected zone ID, inclusion rule, statistic, package versions and any reprojection/resampling/repair.
2. **Schema/invariants:** Output feature count and IDs match zones; no unintended duplicate/lost IDs; results are numeric or null as expected. For nonempty valid sets, `min ≤ mean ≤ max`, `count ≥ 0`, and `range = max - min` (within numerical precision). Check values are in plausible documented units/ranges. A count is integer-like; weighted counts may not be.
3. **Manual synthetic check:** Create a tiny raster with known values, transform, NoData cell, and simple polygons (including a boundary-crossing polygon, a polygon outside extent, and an empty-coverage zone). Hand-calculate selected cells and expected stats under both center and all-touched rules; test fractional coverage separately. This exposes axis flips, off-by-one windows, CRS confusion, wrong band, and NoData leakage.
4. **Independent spot-check:** For a few representative zones (small, large, edge, NoData-heavy, overlapping), inspect the raster overlay and selected cell indices/values. Recompute from an explicit mask or an independent method using the *same* inclusion, weighting, and NoData semantics. Agreement is meaningful only when these assumptions match.
5. **Sensitivity:** Compare center vs all-touched or fractional coverage for small/boundary-sensitive zones. Large discrepancies are a signal to explain the estimand and resolution, not a reason to pick whichever looks plausible. Record missing-data counts/fractions and identify zones with no valid cells.
6. **Repeatability:** Rerun with fixed inputs and versions and compare a stable, sorted result table. For floating-point weighted operations, use a documented tolerance rather than exact byte equality.

Expected outcomes: one result per intended zone, explicit nulls for zones with no valid selected cells, stable IDs, documented units and method, and diagnostics sufficient to distinguish a real zero from missing coverage. If metadata or scientific meaning remains unresolved, provide only the descriptive result that is supported and flag the unresolved assumption.

## Common failure patterns

- **CRS mismatch or bad CRS assignment:** empty/unexpected counts or geographically displaced overlays. Verify CRS metadata and transform zones; do not “fix” by labeling coordinates.
- **Wrong band or scale/offset:** plausible values in wrong units. Inspect descriptions and product metadata, explicitly select band, apply only documented conversion.
- **Sentinel included as data:** extreme means/minima. Honor mask/NoData and inspect valid-cell counts; never guess sentinels.
- **All-touched mistaken for area weighting:** inflated edge/small-zone summaries. Choose and document the cell rule or use fractional/physical-area weights.
- **Resolution too coarse:** zero selected pixels for small zones, unstable results under slight shifts. This is a support/resolution limitation; do not pretend finer precision by resampling alone.
- **Lost/reordered zones in joins:** wrong attributes associated with geometries. Maintain stable unique IDs and assert one-to-one row counts before/after join.
- **Zeros substituted for missing:** biased aggregates and maps. Preserve nulls; distinguish no valid coverage from a valid measurement of zero.
- **Mismatched sums:** check overlap/double counting, per-cell vs per-area units, valid counts, coverage weights, and edge/NoData rules before treating as an implementation defect.

## Evidence and version note

This guidance draws on inspected GDAL, Rasterio, GeoPandas, rasterstats and exactextract documentation. API-specific claims are conditional on the cited/installed implementation; verify package versions and signatures locally. Evidence supports interface semantics, not a guarantee that any chosen statistic answers a particular scientific question. No independently supplied benchmark or evaluation cases were available in this build.

## Decision rules and supporting evidence

### choose-cell-rule-and-weighting

When: Before zonal calculation, especially when polygon boundaries, small zones, coarse cells, categorical values, or area interpretation could affect inclusion/weighting.

Action: Specify the geographic phenomenon and its real observation support before defining a zonal statistic: distinguish areal totals, continuous physical fields, nominal categories and modeled probabilities, and identify the meaning and scale of each zone. Then state the estimand and explicitly select center/Bresenham-style, all-touched, or fractional-coverage selection. For physical-area summaries, weight by intersection area/cell area rather than assuming binary inclusion or coverage fractions alone provide physical area on varying-area grids. Choose statistics appropriate to categorical vs continuous data.

Limits: Boundary rules are not universally interchangeable or universally best. Exactextract coverage fractions describe geometric coverage; scientific suitability and physical area weighting depend on raster value model and CRS/cell area.

Check: Document the selected rule/weights and compare a hand-computed small geometry, then compare boundary-sensitive zones under a plausible alternative rule.

Sources: [python-rasterstats/src/rasterstats/main.py at master · perrygeo/python-rasterstats](https://github.com/perrygeo/python-rasterstats/blob/master/src/rasterstats/main.py), [Untitled](https://isciences.github.io/exactextract/_sources/index.rst.txt)

### validate-and-align-inputs

When: Before masking, reprojection, or extracting values from raster/vector inputs.

Action: Choose the geospatial grid, zone CRS and inclusion rule only after establishing whether geographic accuracy, pixel support or polygon boundaries make center, touched or fractional weighting scientifically necessary. Then inspect raster CRS, transform, bands, dimensions, mask/NoData and measurement metadata; inspect vector CRS, geometry validity and IDs. Transform geometries using a verified source CRS to match raster CRS; do not assign a guessed CRS. Resample/repair only with a justified, logged reason.

Limits: Unknown CRS, value scaling or NoData semantics cannot be repaired by an algorithmic guess; seek authoritative metadata or make results explicitly provisional. Resampling changes the grid/value support.

Check: Check CRS, bounds, transform, dimensions, band, units and mask/NoData before and after transformations; spot-check a known point/polygon overlay and confirm transformed coordinates are plausible.

Sources: [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html), [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html)

### implement-with-explicit-parameters-and-ids

When: When selecting a Python zonal-statistics implementation and constructing production summaries.

Action: Pass explicit band, statistics, NoData and boundary parameters; preserve stable unique zone IDs and join safely. Keep masked values excluded, handle no-valid-cell zones as null/diagnostic outcomes, and check the installed package's API/version.

Limits: Library defaults and supported statistic names may differ by version. Do not join by row order if filtering/reordering could occur; do not replace nulls with zero without domain justification.

Check: On a synthetic raster and polygons, assert zone ID preservation and feature count, expected values/counts, masked sentinel exclusion, and null result for a zone with no valid raster coverage.

Sources: [python-rasterstats/src/rasterstats/main.py at master · perrygeo/python-rasterstats](https://github.com/perrygeo/python-rasterstats/blob/master/src/rasterstats/main.py), [python-rasterstats/src/rasterstats/main.py at master · perrygeo/python-rasterstats](https://github.com/perrygeo/python-rasterstats/blob/master/src/rasterstats/main.py)

### verify-statistics-and-interpretation

When: After calculation and before interpreting or publishing zonal statistics.

Action: Validate output IDs/counts/nulls and basic statistical invariants; confirm units/scale-offset and valid-cell counts. Recompute a tiny case by hand or independently with matched selection/weighting semantics, inspect representative zones, and report sensitivity and unresolved metadata.

Limits: Plausibility or cross-tool agreement alone does not prove correctness; results may differ legitimately under different inclusion, NoData, area weighting, grid, or statistic conventions.

Check: Check min ≤ mean ≤ max and count nonnegative for nonempty ordinary data, test a known small raster by hand, inspect edge/NoData zones, and compare repeated sorted results with documented floating tolerance.

Sources: [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html), [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance only: no executable GIS helper or current passing run_checks suite was produced; independent suite unavailable.
- No independent accuracy benchmark or unseen-task evaluation was available.
- Software package APIs and defaults are version-sensitive; future agents must verify installed versions/signatures and actual input metadata.
- Guidance does not determine domain-specific estimands, value scaling, NoData meaning, or legal sampling requirements.
