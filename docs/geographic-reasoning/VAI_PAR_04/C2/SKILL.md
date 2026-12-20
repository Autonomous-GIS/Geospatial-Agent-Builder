# Python GIS for Developed-Land Measurement

## Purpose and scope

Use this skill to plan and verify measurements of developed/built-up land with Python geospatial data. It covers area and share, imperviousness, feature density, and time change from vector polygons or classified rasters. It does not decide policy or regulatory definitions. When the request omits geography, dates, data, or target metric, ask only for details that change the answer; otherwise state bounded assumptions and provide a conditional method. Never silently choose a meaning for “developed.”

## Actual land-development processes govern area measurement

**Developed land is a family of geographic phenomena, not a universally observable label.** A development study may concern sealed surface runoff, occupied buildings, residential settlement, land-use regulation, outward urban expansion, or newly converted land. These require different feature definitions, observation supports and periods.

Start with the physical/social process and who or what it affects. Imperviousness describes sealed fraction; building footprints describe structures, not parking lots or gardens; parcel zoning may include still-vegetated lots; a satellite "developed" class may combine open-space lawns and high-intensity built areas. Determine the land-cover legend, spatial resolution, mixed pixels, building footprint currency, imagery season and ground-reference accuracy before equating data source categories with actual development.

For **change**, define comparable geographic support and time windows. Newly developed area should be distinguishable from classification method changes, shifts in imagery season, pixel alignment, boundary revisions or redevelopment within already-developed land. Choose class conversion and overlay logic accordingly; do not count a remapped code as a land conversion. For **area** and share, establish ground-cell area, suitable CRS, ineligible water/nonstudy land, valid coverage denominator and source uncertainty. If a coarse grid cannot resolve small structures, label estimates as map-derived.

**Decision record:** real development construct, source representation and legend, observation period and geographic scale, boundary/denominator, chosen statistic and method, source changes and interpretive limits.

## 1. Define the thing being measured

“Developed land” is not one universal spatial object. It may mean (a) a land-cover class including vegetated yards/parks, (b) impervious surface or its percentage, (c) building footprints, (d) developed parcels, or (e) an administrative/urban boundary. These cannot be substituted for one another. A land-cover class area is not the same as the area of impervious pixels or building footprints.

Before processing, record:
- Intended quantity and operational definition: e.g., union area of selected land-cover classes, area above an impervious threshold, sum of building footprints, or share of the AOI.
- Source, release/version, observation date(s), class codes/thresholds, spatial coverage, resolution/minimum mapping unit, and relevant metadata.
- AOI, denominator, treatment of water/unmapped/nodata, and whether boundary cells/features count in whole or fractional form.

Use the exact legend and metadata for the actual product and release. For example, USGS NLCD 2019 describes “Developed, Open Space” as mostly vegetation and less than 20% impervious cover; it is not equivalent to impervious footprint. Do not transfer class codes or definitions to another product or year. For change, first confirm semantic, temporal, and methodological comparability.

## 2. Select method and statistic

Choose the input representation that corresponds to the target:

- **Categorical land-cover raster:** select documented developed class codes and count/area valid cells. Best when the target is a mapped cover category at a stated grid scale. Do not treat nodata as non-developed.
- **Continuous imperviousness raster:** estimate impervious area as the sum of cell ground area times percent/100 (or the documented scale factor), or threshold the values only if that threshold defines the requested target. Do not round a continuous surface into categories without stating the threshold.
- **Vector developed polygons:** repair/flag invalid geometries, clip to AOI, dissolve overlaps where asking for unique developed land area, then calculate area. Summing overlapping feature areas double-counts land.
- **Building footprints/points:** sum footprint area for building coverage, or count buildings per area for feature density. These answer different questions from developed land-cover area; overlapping footprints and multipart records require deliberate handling.

Useful statistics (label them precisely):
- Developed area: \(A_D\).
- Developed share: \(100 A_D/A_{denom}\). State denominator (AOI land area, total AOI, valid-data area, etc.); do not mix denominators between dates.
- Feature density: number or footprint area per stated land/AOI area; specify whether boundary features are assigned once, intersected, or fractionally apportioned.
- Change: absolute \(A_{D,2}-A_{D,1}\), relative percent change \(100(A_{D,2}-A_{D,1})/A_{D,1}\) when baseline is nonzero, and/or class transition gains/losses. Net change can hide simultaneous gains and losses. Do not report relative change for a zero baseline; report absolute change or mark undefined.

## 3. Coordinate systems, geometry, and area

For planar vector area, ensure a real CRS is assigned from reliable source metadata; `set_crs` labels existing coordinates while `to_crs` transforms them. Never use longitude/latitude degree-squared values as area. Select a suitable local projected CRS for compact regional AOIs, preferably with appropriate area properties and metre axes if reporting square metres. For broad or multi-zone regions, use a documented equal-area CRS or ellipsoidal/geodesic method and verify representative results. No projection is universally right.

GeoPandas `GeoSeries.area` returns area in CRS units and warns that area may be invalid in a geographic CRS using degrees. Its planar operations ignore Z. Convert square metres to hectares by dividing by 10,000 and to km² by 1,000,000 only after verifying coordinate units.

Vector pattern (illustrative; choose CRS and predicates for the study):

```python
import geopandas as gpd

land = gpd.read_file("developed.gpkg")
aoi = gpd.read_file("aoi.gpkg")
assert land.crs is not None and aoi.crs is not None
# Select a CRS appropriate to this specific AOI, not a hard-coded universal CRS.
analysis_crs = "<appropriate projected/equal-area CRS>"
land = land.to_crs(analysis_crs)
aoi = aoi.to_crs(analysis_crs)
# Inspect invalid/empty geometries before any repair; document repairs.
land = land[land.geometry.notna() & ~land.geometry.is_empty]
aoi_union = aoi.geometry.union_all()
selected = land[land["class"].isin({"<target codes>"})]
clipped = gpd.clip(selected, aoi)
unique_developed = clipped.geometry.union_all()
area_m2 = unique_developed.area  # only if analysis CRS units are metres
area_km2 = area_m2 / 1_000_000
```

Do not blindly apply `buffer(0)` or `make_valid`: inspect what repair changes (type, multipart output, area), retain an audit, and exclude only with a stated reason. If boundary cuts matter, use intersection/clip in a consistent CRS. Dissolve/union before measuring a unique footprint; for feature-level metrics preserve individual features and avoid double-counting overlaps unless overlap is meaningful.

## 4. Raster measurement and AOI boundaries

Inspect raster CRS, transform, pixel dimensions, band, dtype, nodata/mask, class values, scale factor, and source metadata. Align vector AOI geometry to raster CRS before masking. For categorical data use nearest-neighbor if reprojection is necessary; bilinear/cubic interpolation invents class codes. Reprojection changes the grid and may change counts; record target resolution and transform. Avoid resampling solely to make grids look aligned when the original grid supports the analysis.

For a projected, metre-based affine grid with constant ground-area cells, pixel ground area is `abs(a*e - b*d)` from Rasterio’s affine transform coefficients (`a,b,d,e`); north-up square pixels reduce to width × height. This calculation is not valid as constant ground area for geographic-degree grids or where projection scale distortion is material. For those cases, use an appropriate equal-area grid or per-cell geodesic areas.

Rasterio masking defaults to cell-center/Bresenham selection; `all_touched=True` includes every touched cell. Pick the boundary rule to fit the question and report it. For small/narrow AOIs, show sensitivity because edge cells may dominate. A binary cell mask usually counts each selected cell in full; if the question requires fractional AOI coverage, calculate cell-polygon intersections/fractions rather than pretending a binary mask is exact.

```python
import numpy as np
import rasterio
from rasterio.mask import mask

with rasterio.open("landcover.tif") as ds:
    # Supply AOI geometries transformed into ds.crs.
    out, transform = mask(ds, aoi_shapes, crop=True, all_touched=False,
                          filled=False)
    band = out[0]                 # masked array: retain its mask
    valid = ~np.ma.getmaskarray(band)
    developed = valid & np.isin(band.data, target_codes)
    n_developed = int(developed.sum())
    # Only for an equal-ground-area projected grid:
    pixel_m2 = abs(ds.transform.a * ds.transform.e -
                   ds.transform.b * ds.transform.d)
    developed_m2 = n_developed * pixel_m2
```

Check library version/signatures and actual CRS units before adapting this pattern. With `filled=False`, honor the masked-array mask; do not count a numeric nodata sentinel as a real class. Keep valid-data area separate from AOI area. If AOI overlaps raster incompletely, report coverage and do not quietly use the partial AOI as the full denominator.

## 5. Change, density, and aggregation

For two dates, use comparable definitions, spatial footprint, coordinate/grid geometry, and class rules. Prefer the provider's consistent change product if it meets the target; otherwise explicitly harmonize dates. For rasters, use a common aligned grid and nearest-neighbor categorical handling, and compute per-cell transitions where gross conversion matters. Report developed-to-developed persistence, new development, and losses separately when useful; simple difference is net change. For vectors, union or dissolve at each date before area comparisons so duplicate features do not inflate area. Do not infer causation from mapped change.

For units or districts, intersect/assign data using a stated rule. A developed polygon crossing a boundary may be clipped and apportioned by area, while counts generally need a centroid/point assignment or a defined allocation scheme. Aggregates should reconcile to the study-area total within understood sliver/overlap effects. For density, map numerator and denominator to the same geography/time and avoid comparing raw counts across differently sized units.

### Geographic counterexamples for developed-land estimates

Inspect a building-free paved lot, a vegetated but zoned parcel, dispersed housing in mixed cover, a small impervious strip and a conspicuous urban-fringe change between dates where relevant. Check whether each feature should count under the chosen development construct. Compare notable changes against compatible reference imagery/ground information where available, and distinguish source classification differences from physical land conversion. If the reported increase depends on grid resolution, boundary inclusion or class crosswalk, quantify that sensitivity rather than treating the output as precise new development.

## 6. Quality checks, expected outcomes, and common failures

A sound output is traceable to class codes/features and method, has meaningful area units and denominator, includes spatial coverage and exclusions, and can be reproduced from saved intermediates. Results should be finite and nonnegative; developed area should not exceed the relevant valid/AOI area except for explainable overlap or denominator mismatches. Shares should be within 0–100% when numerator and denominator truly use the same non-overlapping spatial accounting. Explain any failure, do not merely clip values into range.

Check at least:
1. **Definition/legend:** unique codes and counts match documented classes; inspect sample locations against imagery/reference data.
2. **CRS/units:** source CRS present and plausible; transformed bounds overlap; verify the projected CRS axis units; compare a sample area with an independent equal-area/geodesic estimate or known geometry.
3. **Geometry/topology:** null, empty, invalid, duplicate and overlapping geometries; inspect changes caused by repairs; check AOI coverage and boundary slivers.
4. **Raster:** dimensions, transform, CRS, nodata, unique values, valid-cell count, class counts, and AOI overlap; confirm class raster was not interpolated.
5. **Arithmetic:** hand-check a small polygon/cell window; independently recompute numerator and denominator; verify unit conversion, percent, totals, and date subtraction.
6. **Sensitivity:** compare plausible boundary rules, classification thresholds, resolution, or definitions where consequential. Describe range and why estimates differ; do not present a single result as invariant if choices materially alter it.
7. **Temporal/comparative validity:** verify vintage and methods for each date; separate real change from changed source definitions, footprints, or grids.

Common errors: area in degrees; assigning rather than transforming CRS; using an inappropriate projection; counting nodata as zero; applying the wrong class code; calling developed-class pixels “impervious area”; summing overlapping polygons; losing fractional edge effects; smoothing categorical classes; dividing by a different denominator than intended; reporting precision finer than input resolution/accuracy; treating overall accuracy as local error bounds; and interpreting net change as total new development.

## 7. Reporting

Report the number with units and a compact methods note: target definition/classes or threshold, source/release/date, AOI and denominator, vector/raster representation and resolution, CRS/area method, boundary and nodata treatment, overlays/repairs/resampling, and material uncertainty/sensitivity. Make explicit whether validation was visual, internal consistency only, or independent reference assessment. Do not invent uncertainty intervals or claim an independent check that was not done.

## Optional arithmetic helper

`developed_metrics.py` beside this file contains dependency-free, tested arithmetic utilities: `raster_class_area` counts target versus valid values and multiplies by a caller-supplied constant pixel area; `area_share_percent` computes a stated-area share; and `area_change` returns absolute and relative change (`None` for relative change from a zero baseline). These helpers do **not** inspect CRS, validate legends, handle partial AOI cells, estimate variable pixel ground area, or resolve overlap/nodata semantics beyond explicit `None`, NaN, and supplied nodata values. Use them only after spatial decisions and unit validation in this guide. A share above 100% is returned as a diagnostic, not silently clamped.

## Evidence and limits checked

- GeoPandas GeoSeries.area API: area follows CRS units; area in geographic degrees may be invalid and projection is recommended. <https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html>
- Rasterio `mask` API: defines `all_touched` versus center/Bresenham selection and handles pixels outside shapes as nodata. <https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html>
- USGS NLCD 2019 metadata: product-specific class semantics and an accuracy-assessment context, not universal developed-land rules. <https://data.usgs.gov/datacatalog/metadata/USGS.604a500ed34eb120311b006c.xml>

These references support the cited software/product semantics; they do not independently validate a future dataset or analysis. Code above is an adaptable implementation pattern, not tested against a particular future dataset or environment. No independent task-based evaluation has been performed.

## Decision rules and supporting evidence

### target_semantics_first

When: The request says developed/built-up land but does not specify whether it means land-cover classes, impervious surface, building footprints, or an urban boundary.

Action: Establish whether the real geographic question concerns built structures, impervious runoff surface, urban land cover, administrative zoning or actual conversion through time; distinguish those phenomena before selecting a convenient code. State the operational target before measuring; map the source's exact class codes or threshold and date to that target. Keep alternative representations distinct. For NLCD 2019 specifically, its open-space developed class includes <20% impervious cover, illustrating why 'developed area' is not automatically the impervious footprint.

Limits: NLCD descriptions are product- and vintage-specific; do not transfer codes or class meaning to other datasets or infer pixel-level impervious area by counting developed land-cover cells.

Check: Inspect the authoritative legend/metadata for the exact release; tabulate source class codes and compare a few mapped locations against imagery or known examples. Confirm dates and target-definition comparability before change analysis.

Sources: [Untitled](https://data.usgs.gov/datacatalog/metadata/USGS.604a500ed34eb120311b006c.xml)

### area_crs

When: A vector polygon area or overlay-derived area is needed.

Action: Use a suitable local projected CRS with appropriate area properties and metre units (or documented geodesic area for broad/disjoint extents); perform overlay and area calculation in the chosen analysis CRS, then convert square metres to hectares or km² explicitly.

Limits: Reprojection changes coordinates, not source accuracy; no universal CRS fits every extent. GeoPandas area is planar, and square coordinate units only become square metres when CRS units are metres. For transcontinental areas, select a fit-for-purpose equal-area method or geodesic calculation rather than blindly using one local projection.

Check: Assert CRS is set and projected for planar area, inspect axis units, calculate a known/simple shape and compare representative features against independent geodesic or equal-area estimates. Confirm expected magnitude and conversions.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html)

### raster_zonal_edge

When: Developed land is encoded as categorical raster cells and must be summarized inside an area of interest.

Action: Mask/select cells with an explicit boundary inclusion rule: center-based inclusion for the documented default or all_touched=True when any touched pixel should count. Count valid target-class cells only, multiplying by pixel ground area when justified by the grid geometry; state the edge rule and separately track valid-data area.

Limits: Rasterio all_touched changes boundary assignment and can materially alter small/narrow AOIs. Do not count nodata as undeveloped; do not assume every pixel has equal ground area for geographic or non-equal-area grids. Reproject categorical rasters only with nearest-neighbor and account for altered grid/resolution.

Check: Check raster CRS, affine transform, resolution, nodata, and class codes; compare target count to an independent cell-wise computation; run center versus all-touched sensitivity for boundary-heavy AOIs; verify valid-cell area does not exceed AOI or valid-data coverage.

Sources: [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html), [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html)

### audit_inputs_before_summary

When: Before measuring or comparing developed land from vector or raster data.

Action: Audit source date, geographic coverage, CRS, class values, valid-data coverage, geometry validity, and raster alignment/resolution/nodata. Preserve nodata as unknown rather than zero. For multi-date change, confirm compatible definitions, footprints, and collection methods, and distinguish actual change from source/grid changes.

Limits: Automated checks detect structural issues, not classification truth. Use product-specific metadata and visual/reference samples; do not silently repair invalid features or resample categorical data without recording the operation.

Check: Produce diagnostic counts (null/invalid geometries, raster unique values, nodata fraction, dimensions/transforms/CRS, date coverage); inspect representative maps and rerun checks after any repair or reprojection.

Sources: [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html)

### report_uncertainty

When: A developed-land estimate, proportion, density, or change statistic is reported.

Action: Report operational definition/classes, source and vintage, AOI/denominator, CRS and area method, cell/feature treatment, nodata/exclusions, units, and method. Separate classification uncertainty, boundary/resolution sensitivity, and semantic uncertainty. Treat accuracy assessments as source-specific context, not a correction factor or guarantee of local accuracy.

Limits: A published accuracy statistic is conditional on the product, assessment method, sample, and geography; do not apply a national figure directly to a local estimate or claim a confidence interval without supporting design/data.

Check: Recompute area/proportion from saved intermediate counts or areas; compare a small AOI independently, test plausible boundary/threshold/resolution alternatives, and verify totals/units against documented denominators. State whether independent reference validation was actually performed.

Sources: [Untitled](https://data.usgs.gov/datacatalog/metadata/USGS.604a500ed34eb120311b006c.xml)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied test/reference suite or unseen-task evaluation was available; the eight executable checks are self-authored arithmetic tests only.
- The runnable helper handles arithmetic on already validated inputs; it does not validate GIS metadata, CRS choice, spatial topology, classification accuracy, raster masking, or dataset-specific class definitions.
- Guidance is general and requires dataset-, jurisdiction-, geography-, date-, and metric-specific interpretation; product-specific metadata and projection choices must be checked for each use.
- Code snippets are illustrative and were not executed against a real vector/raster dataset or verified across all GeoPandas, Rasterio, GDAL, Shapely, and pyproj versions.
