# Python GIS for developed-land measurement

## Purpose and scope

Use this guidance to estimate developed-land extent, area, distribution, or change from vector or raster GIS data using Python. It is a decision guide, not a universal definition or a jurisdiction-specific reporting standard. The requested meaning of “developed” must come from the question or source metadata. If unspecified, state a defensible operational proxy and identify it explicitly; do not imply it measures every dimension of development.

Common toolchain: GeoPandas/Shapely/pyproj for vector data; Rasterio/GDAL/NumPy for rasters; pandas for summaries. Record software and data versions. Keep original inputs intact.

## Geographic meaning of development determines the indicator

**Land development is a process of settlement, infrastructure, land conversion, and human land use—not simply a set of pixels with particular integer codes.** First define what the question treats as developed: impervious sealed surface, built structures, urbanized land cover, legally zoned parcels, or land converted from a particular previous class. These are different geographic constructs and should not be substituted because one dataset is available.

Establish source coverage, classification ontology, minimum mapping unit, seasonal/acquisition date, and the geography of roads, buildings, vacant subdivided lots, peri-urban mosaics, and mixed pixels. A parking lot may be impervious without appearing as a building; a designated development parcel may remain vegetated; low-density housing can be missed by coarse classes. Determine whether the measure is gross area, newly converted area on compatible boundary support, share of eligible land, or change by inhabited settlement; each requires its own numerator and denominator.

For change, reconcile source class definitions, spatial resolution, dates and boundary vintages before counting converted pixels. Resampling and source classification revisions can create apparent growth at urban edges without any real land conversion. For area, select projection/ground-cell area and a valid coverage mask from physical geography; do not divide by total jurisdiction area if water or ineligible regions make the intended measure misleading.

**Required decision record:** meaning of development, observed land process, source/legend and spatial support, eligible denominator, temporal comparability, intended indicator, uncertainty from mixed/edge cells, and what the area estimate cannot establish.

## 1. Define the indicator before measuring

Choose the representation that answers the question:

- **Land-cover class**: area labelled developed/built-up in a thematic map. Captures mapped surface class at its resolution and legend definition.
- **Impervious surface**: sealed surface fraction or class; measures a surface property, not all developed land. A fraction product can support impervious-area sums, not automatically developed-area totals.
- **Building footprints**: planimetric roof/building footprint area, not developed parcel area, total floor area, or all impervious surface.
- **Parcels/zoning/tax status**: jurisdictional or administrative development status, not necessarily present physical land cover. Avoid summing full parcels when only building coverage is intended.

State included classes/features, exclusions (e.g., roads, construction, mixed-use, vacant lots), source dates, boundary, minimum mapping unit, and whether output is total area, percent of study area, density, or change. These are different metrics. For multi-source comparisons, define and harmonize a crosswalk; report unmatched or ambiguous classes rather than silently recoding them.

## 2. Inspect and prepare inputs

Before analysis, inspect CRS, units, extent, temporal coverage, class legend, geometry type, raster dtype, transform, resolution, nodata/masks, and source provenance. Confirm vector CRS is correctly assigned; `set_crs` labels coordinates, whereas `to_crs` transforms them. Never use `set_crs` to fix coordinates in another CRS.

For vectors, check missing/empty/invalid geometries, duplicate features, overlaps and gaps where they affect the statistic. Repair only with a documented method; compare counts and area before/after, and inspect geometries changed or dropped. For a study boundary, check validity and whether it matches the intended jurisdiction/date. Use a spatial index or filtering for large datasets, but ensure filters do not drop boundary intersections.

For rasters, check band, class codes, mask/nodata definition, transform, CRS, pixel size, dimensions and coverage. Nodata is not a non-developed class. A zero may be a valid class in one dataset and nodata in another. Do not count masked, out-of-coverage or unknown pixels as undeveloped. Determine whether the raster is categorical, binary, or fractional before computing area.

## 3. Select the area method

### Vector features

Use a projected CRS appropriate to the study region and area purpose before planar geometry area. GeoPandas area is expressed in CRS units; geographic coordinates in degrees do not yield valid planar area. For local work, a suitable local projection may be acceptable; for broad regions, select a documented equal-area CRS rather than assuming a default projection preserves area. Check projection area of use, datum and units. Convert square metres to hectares (`/ 10_000`) or square kilometres (`/ 1_000_000`) only when the CRS units are metres.

Clip to the study boundary when measuring only the portion inside it. For per-feature totals, avoid double counting overlapping polygons unless overlaps represent distinct intended categories. Dissolve or union for unique covered land area, but retain original features if feature counts or ownership categories matter. A spatial join can duplicate rows when one feature intersects multiple zones: use intersection area allocation, a clearly defined assignment rule, or unique union—not an unexamined join-and-sum.

Example pattern (choose CRS deliberately):

```python
import geopandas as gpd

features = gpd.read_file("developed.gpkg")
boundary = gpd.read_file("study_area.gpkg")
assert features.crs is not None and boundary.crs is not None
# Replace with an appropriate, documented projected CRS for this study.
area_crs = "<appropriate projected CRS>"
features = features.to_crs(area_crs)
boundary = boundary.to_crs(area_crs)
clipped = gpd.overlay(features, boundary[[boundary.geometry.name]], how="intersection")
clipped["area_m2"] = clipped.geometry.area
area_ha = clipped["area_m2"].sum() / 10_000
```

This is a sketch: validate geometry, duplicates, overlap semantics and CRS linear units first. For unique covered area, union/dissolve the developed geometries before area calculation, not merely sum overlapping areas.

### Categorical raster cells

For a projected raster with affine transform coefficients `(a, b, c, d, e, f)`, cell area in CRS squared units is `abs(a*e - b*d)`. For north-up, unrotated pixels, this is `abs(pixel_width * pixel_height)`. Multiply by count of valid cells in the target class. This is cell-count area, subject to the grid and cell inclusion rule, not exact sub-pixel boundaries. For non-metre projected units, convert squared units correctly. For geographic grids, cell area varies by location; use geodesic cell areas or reproject to a suitable equal-area grid with documented resolution and resampling.

For a binary/class raster, apply its valid-data mask and explicit class-code mapping before summing. For fractional imperviousness, area is generally `sum(fraction_i * cell_area_i)` over valid cells; check whether values are 0–1 or 0–100 and whether they represent percentages, proportions, or categorical bins. Do not conflate impervious area with developed land area.

Pixel-edge allocation at the study boundary is a methodological choice: center-in-polygon, all-touched, fractional coverage, or clipping/reprojection may produce different totals. Choose based on resolution and purpose, state the rule, and test sensitivity where edge effects matter.

### Area shares and rates

Use a denominator appropriate to the question: total land area, valid mapped area, administrative area, or another stated baseline. Report numerator and denominator and coverage fraction. Do not divide by full boundary area if raster coverage/nodata leaves some of it unobserved unless the metric explicitly uses the full administrative area. Absolute change is `A2 - A1`; relative change is `(A2-A1)/A1` (undefined when `A1=0`); annualized change requires a clear model and interval. Percentage-point difference between shares is not percentage relative growth.

## 4. Change across dates

A change estimate is meaningful only if definitions and spatial support are comparable. Harmonize class mappings, dates/season where relevant, study boundaries, masks, CRS, pixel size, grid origin/transform and minimum mapping unit. Align raster inputs to a documented common grid before cellwise arithmetic. Use nearest-neighbor for nominal class labels by default; bilinear/cubic interpolation creates artificial codes. Other categorical aggregation methods may be appropriate only when explicitly chosen and justified. Preserve nodata; do not interpret unknown-to-class or uncovered-to-covered as real change.

Build a transition matrix (from-class × to-class), report stable versus transition totals, and inspect representative transitions and edges. A difference of total areas can conceal spatially offset gains and losses; state whether reporting net change, gross gains/losses, or transitions. For vectors, compare date-specific coverages using valid unions/intersections on a consistent boundary and prevent overlap double counting.

Resampling or grid alignment can change edge counts; a common grid does not correct classification error, differing source vintages, or changing definitions. Label unvalidated outputs “map-derived” rather than “true” or “accuracy-adjusted.” For rigorous area/accuracy estimates, use a probability sampling design appropriate to the area and accuracy objectives, reference evidence with adequate temporal/spatial support, an analysis consistent with that design, and report uncertainty/confidence intervals. Convenience samples or pixel counts alone do not justify a confidence interval.

### Geographic counterexamples to inspect

Inspect a road/parking complex without buildings, a zoned-but-undeveloped parcel, scattered housing in mixed vegetation, and a narrow urban fringe between source vintages where present. Check whether an apparent developed-area increase reflects real conversion, a changed legend, a coarser pixel, acquisition season or boundary alignment. Compare a few prominent patches against suitable independent geographic reference observations when available. If evidence does not establish the proposed operational definition as actual development, label the output as its mapped proxy.

## 5. Verification and diagnostics

Build tests around failure modes, not just successful execution:

1. **CRS/units**: fail if CRS is absent; ensure planar area is not calculated in degrees; confirm units before conversion.
2. **Known geometries**: a 100 m × 100 m square in a metre-based CRS should give 10,000 m² = 1 ha. A polygon clipped to half its area should return half the expected area.
3. **Raster arithmetic**: a synthetic 2 × 3 raster of 10 m square cells with two valid target cells should total 200 m² (0.02 ha); nodata cells must contribute zero. Include rotated affine or geographic grid tests if supporting them.
4. **Change**: identical aligned rasters must yield zero transitions; a small synthetic pattern with known changed cells should reproduce its transition table. Test mismatched transform/CRS is rejected or explicitly warped.
5. **Boundary and topology**: compare clip/union totals against known fixtures; check overlaps, invalid geometries, duplicates and rows/cells dropped or masked.
6. **Independent checks**: compare raster counts with an independently calculated area; compare zonal totals with grand total where zones are mutually exclusive and exhaust the study area; confirm no unexplained difference from input valid area. Inspect maps and edge cases when visual evidence matters.

Expected outcomes should be physically plausible and internally consistent: nonnegative area; developed area cannot exceed valid mapped/study area for a non-overlapping coverage measure; disjoint classes sum to their valid-class total; shares lie from 0 to 1 (or 0–100%); gain minus loss equals net change under the same definitions. Violations typically indicate double counting, invalid units, nodata handling, overlapping zones or inconsistent masks. Avoid arbitrary tolerances: derive them from resolution, projection, geometry precision and data accuracy.

## 6. Common errors to prevent

- Calling every developed-land proxy “urban area” or treating footprints, parcels, imperviousness and land-cover classes as interchangeable.
- Computing GeoPandas area in a geographic CRS or converting degrees squared as though they were square metres.
- Using a projected CRS without checking whether its units are metres or its area of use is suitable.
- Counting nodata as undeveloped; assuming zero always means background; ignoring partial raster coverage.
- Summing overlapping polygons or duplicated spatial-join rows; summing parcels when the intended measure is developed surface.
- Reprojecting categorical class rasters with continuous interpolation; comparing grids that are not aligned.
- Ignoring boundary pixel inclusion, raster resolution, minimum mapping unit or source dates.
- Reporting raw class counts as validated area, or inferring accuracy and statistical confidence from visual inspection alone.
- Repairing geometry, resampling, clipping, or recoding without recording what changed.

### Optional tested helpers

`developed_land_helpers.py` (next to this file) provides dependency-free arithmetic checks: `affine_cell_area(transform, unit_to_m=1.0)`, `class_area(values, target, valid, transform, unit_to_m=1.0)`, `same_grid(grid_a, grid_b, tol=0.0)`, and `transition_counts(before, after, valid_before=None, valid_after=None)`. These are small helpers, not file readers or a full GIS pipeline. The caller must establish CRS semantics, grid alignment, class mapping, and validity masks; in particular, the helpers cannot detect a geographic CRS. Apply them only to known projected coordinates for area, and use the appropriate metre conversion. Test suite is self-authored and checks arithmetic, masks, rotated affine transforms, unit conversion and grid mismatch.

## 7. Reporting

Provide the defined indicator and class crosswalk; area unit and calculation; projected CRS or raster resolution/transform and pixel-area method; boundary and edge rule; valid coverage/mask treatment; data sources, versions and dates; exclusions, repairs, resampling and code assumptions; output measure (total/share/gain/loss/net); validation design and accuracy/uncertainty if available; and limitations. Separate measured map-derived quantities from assumptions and reference-adjusted estimates. Give enough provenance and parameters for another agent to reproduce the result.

## Evidence basis and limits

The linked rules reflect official GeoPandas/GDAL documentation on planar area, CRS units and affine raster transforms, plus Olofsson et al. (2014) guidance on probability sampling, reference response design and area/accuracy assessment. The specific representation distinctions and synthetic test examples are operational guidance, not a universal land-development standard. No data-specific code execution, external independent test cases, or jurisdictional standard has been supplied for this build. Use current library documentation for installed versions; API behavior can change.

## Decision rules and supporting evidence

### developed-definition-representation

When: When an analysis uses a developed-land indicator, particularly when sources differ or results will be compared.

Action: Define what real land conversion, settlement or built environment the question calls development, and distinguish physical cover from zoning/land use before selecting any source classes. Define the operational target in terms of the source representation and code/feature selection; state inclusions/exclusions and distinguish land-cover developed class, impervious surface, building footprint, and developed parcel as separate indicators. For map accuracy or area-adjusted estimates, use a probability sample, temporally/spatially adequate reference labels superior to the map where feasible, and analysis aligned to the sample design; report accuracy and confidence intervals.

Limits: No universal class crosswalk or definition is implied. Reference-based adjustment requires a defensible sampling and response design; a raw pixel count or feature sum is a map-derived area, not a validated area estimate.

Check: Record indicator definition, class codes/features, date and provenance; inspect examples near class boundaries. If accuracy-adjusted area is claimed, audit sampling design, reference protocol, design-consistent estimator, and interval.

Sources: [Good practices for estimating area and assessing accuracy of land change](https://samv.elearning.unipd.it/mod/resource/view.php?id=94671&lang=en), [Good practices for estimating area and assessing accuracy of land change](https://samv.elearning.unipd.it/mod/resource/view.php?id=94671&lang=en)

### area-and-crs

When: When reporting polygon area from GeoPandas, or raster class area from geospatial rasters.

Action: For vectors, transform to a suitable projected CRS with known linear units before planar area; square metres convert to hectares by /10,000 or km² by /1,000,000. For rasters, use the affine transform: projected pixel area is the absolute determinant |a*e - b*d| for transform coefficients (a,b,d,e); for north-up unrotated pixels it reduces to |pixel_width * pixel_height|. Multiply by valid target-class cells only. Geographic grids require geodesic cell areas or an equal-area representation; don't use degree-squared area.

Limits: A projected CRS may still distort area; choose a locally appropriate equal-area CRS for broad/regional totals and check CRS area of use. Projected cell area assumes linear units in metres for m²; non-metre units need conversion. Counting cells gives grid-based area, not sub-pixel boundary area.

Check: Assert CRS exists; inspect projected linear units; calculate a known geometry and synthetic raster cell count; compare raster total to expected bounds and independently recompute geometry area.

Sources: [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoSeries.area.html), [Raster API tutorial — GDAL documentation](https://gdal.org/en/stable/tutorials/raster_api_tut.html)

### resampling-rules

When: When warping categorical rasters for area or change analysis.

Action: Use nearest-neighbor for nominal class codes unless a different categorical aggregation is deliberately justified. Set target CRS, resolution and nodata explicitly and align rasters to a shared grid before cellwise comparison. Harmonize class definitions and dates; describe change as map-derived unless validated independently.

Limits: Nearest preserves category labels but does not guarantee correct locations or area; resampling and grid alignment can shift edge counts. No resampling strategy removes classification or vintage errors.

Check: Check resulting CRS, dimensions, transform, bounds and masks; identical maps must yield zero transitions, and a small known-pattern test must give expected transitions.

Sources: [gdal raster reproject — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_reproject.html)

### auditable-gis-workflow

When: Before running a Python GIS developed-land measurement and when handing off results.

Action: Inspect inputs before analysis: CRS, units, geometry validity/duplicates, raster dtype/transform/resolution/nodata, class legend, extent, dates and source metadata. Keep raw inputs unchanged; use explicit CRS transformations and masks; log transformations, exclusions, versions and parameters. Verify with independently computed totals and known-answer synthetic cases; report expected outcomes and known limitations.

Limits: Automated geometry repair, inferred class mappings, or assumed nodata meanings can change results; examine affected records rather than silently coercing. A successful script run is not evidence of scientific validity.

Check: Record input/output counts, exclusions, area units, CRS, raster transform and mask diagnostics; execute known-answer tests and compare with an independent calculation or authoritative published totals when available.

Sources: [Raster API tutorial — GDAL documentation](https://gdal.org/en/stable/tutorials/raster_api_tut.html), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoSeries.area.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Definitions of developed land are source- and task-specific; no universal class crosswalk or jurisdictional standard is supplied.
- The included Python helpers are small, dependency-free arithmetic/grid checks, not a complete GIS processing pipeline; they cannot inspect datasets or detect CRS semantics.
- All executable checks are self-authored and passed; no independently supplied reference suite or unseen-task evaluation was available.
- Area and change accuracy depend on source resolution, positional quality, class legend, temporal comparability, and any validation design; this package does not certify any dataset.
