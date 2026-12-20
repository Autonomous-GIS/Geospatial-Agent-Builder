---
name: python-raster-class-summaries
description: Plan, implement, and verify categorical raster count, proportion, and area summaries in Python, optionally by polygon zone.
---

# Python raster class summaries

## Purpose and scope

Use this skill for frequency tables of **discrete raster classes** over a whole grid or within polygon zones, with optional count-to-area conversion. Inputs and outputs are not prescribed: first establish the raster band, class domain, zone ID, denominator, units, and requested output format. This is not a method for inventing class labels, classifying continuous surfaces, or calculating general continuous-raster zonal statistics.

Typical stack: Rasterio/GDAL for grids, NumPy for arrays/counting, GeoPandas/Shapely for vector zones, and optionally pandas for tabular outputs. Check installed library versions and API signatures; examples below target common Rasterio 1.x and GeoPandas 0.14+ behavior. Keep raw data unchanged.

## Geographic classification and support determine raster summaries

**A class-count table is an estimate of land, habitat, land-use or other mapped categories only to the extent that the source classification and pixel support actually represent those phenomena.** Before counting values, establish what classes mean, how they were observed or predicted, the date of the classification and the geographic support of each pixel.

Distinguish nominal land-cover codes from ordinal risk classes, probability layers and continuous-valued rasters. Two similarly numbered codes from different inventories may correspond to different geographic phenomena. A classified 30 m cell is not necessarily a homogeneous 900 m² patch; class totals depend on pixel resolution, mixed pixels, masks, mapping unit and the reference period.

Determine the desired geographic estimand: number of valid cells of each class, modeled ground area in a zone, percentage of observed landscape, or class composition of a polygon. **Choose zone membership rules from the geographic question:** cell center counts can suit discrete grid-cell summaries, while fractional overlap may be necessary when narrow zones, shorelines or accurate area composition matter. The all-touched option may inflate small zones or double-count areas across adjacent polygons. The denominator must exclude only *genuinely* ineligible or missing support, not low-valued valid categories.

Select area calculations based on physical cell area, projection distortion and zone clipping; decide whether pixel totals or weighted intersections are the valid observation model before choosing NumPy counting or Rasterio masking. Check if apparent changes in class composition follow a changed legend, image source, boundary vintage or resolution rather than ecological conversion.

**Geographic decision record:** class ontology and product date, observation and grid support, zone meaning, pixel inclusion/overlap rule, valid-area denominator, area model and limits on interpreting hard category boundaries.

## Start with the estimand, not a package

Ask what the requested “area” means: (a) count of class-valued cells, (b) map-plane cell area assigned to each class, or (c) fractional area of each class inside exact polygon boundaries. These are different quantities. A center/all-touched polygon mask yields whole-cell assignments, not fractional coverage. For a global raster count, no vector operation is needed. For polygon summaries, define whether each feature is a separate zone and how overlapping zones are handled.

Before computing, inspect raster band(s), shape, dtype, CRS, affine transform, nodata metadata, `read_masks`, and any category names/color table. Confirm whether numeric zero is valid. Rasterio's GDAL valid-data mask uses nonzero for valid cells, while NumPy masked arrays use `True` for invalid cells; do not mix their polarities. Never infer semantic labels from codes alone. If values are floating/continuous, establish exact class bins or reclassify explicitly first—counting every distinct float is not a meaningful class summary.

## Choose the operation

### Counts and proportions

For a manageable in-memory raster, combine the masked-array mask with the valid-data mask, then use `numpy.unique(..., return_counts=True)` for general class codes. `numpy.bincount` is efficient for compact nonnegative integer values only; a sparse code such as 1,000,000 or negative codes can make it inappropriate. For large rasters, iterate Rasterio block windows, compute per-window frequencies from valid cells, and add counts by code. Reconcile the windowed result against a whole-array reference on a manageable test subset.

For each scope, let `n_k` be the valid cell count for class `k`, and `N = sum_k n_k` over the included classes. Report `n_k` and `n_k / N`; proportions are undefined when `N == 0`. If the expected category list comes from trusted metadata, optionally include absent categories as zero counts. Do not silently discard observed codes outside that domain; flag or reject them. Distinguish “not observed” from “not in the input category domain.”

### Polygon zones

1. Read the zone layer and require a known CRS. Reproject geometries to the raster CRS (`to_crs`, not `set_crs`); `set_crs` only declares metadata and does not transform coordinates. Check for empty/invalid geometries and preserve a stable zone ID.
2. Define boundary inclusion explicitly. Rasterio's default (`all_touched=False`) includes pixels whose centers are within polygons (with its documented line behavior); `all_touched=True` includes any touched pixel and commonly raises counts for narrow/small features. Neither computes fractional coverage. `rasterio.mask.mask(..., filled=False)` or `geometry_mask` allows an explicit mask; if using filled output, do not confuse fill with a valid category (with no nodata metadata, Rasterio's mask API defaults nodata to 0).
3. Intersect the zone mask with the source valid-data mask. Count each feature separately when zones overlap, if that matches the task; then summed zone totals can exceed the raster total. If instead making a zone-label raster, define a non-overlap/priority rule before rasterizing—later burns/replacement can otherwise make results order-dependent.
4. Preserve zones with no included valid cells as rows with `N=0`, zero counts only for known categories, and undefined proportions (e.g. null), not fabricated 0% shares. For many polygons, process per-zone windows or use a tested zonal/cross-tab implementation; verify its defaults for all-touched, nodata, and overlapping features rather than assuming package names imply equivalent semantics.

Do not align data by merely matching array shapes. Polygon CRS must match the raster for masking. If two rasters are compared, require same CRS, transform, dimensions, and pixel alignment; if not, choose and document a reprojection/resampling strategy. Resampling categorical data requires a categorical-safe method (often nearest neighbor) and can change counts; never reproject as an invisible convenience.

## Area: convert only when defensible

If the grid is in a projected CRS with appropriate area accuracy and constant cell area, map-plane cell area is `abs(a*e - b*d)` from the Rasterio affine transform (Affine coefficients `a,b,d,e`), in squared CRS units. Multiply class count by that area and convert units, checking whether CRS units are metres or feet. For an unrotated square/rectangular grid this reduces to `abs(pixel_width * pixel_height)`. This is not a license to call every projected CRS equal-area.

For geographic-coordinate rasters, degrees squared are not physical area and ground cell area varies by latitude. Use a suitable region-appropriate equal-area grid or geodesic/per-cell area weights, and explain the method and accuracy. If exact class area clipped by polygon boundaries is required, use a fractional-intersection method; whole-pixel center/all-touched counting is only an approximation. Report pixel count separately from area, and state the area units and whether it represents cell footprints or fractional intersections.

## Implementation patterns

Whole raster, explicit validity:

```python
import numpy as np
import rasterio

with rasterio.open("classes.tif") as src:
    band = 1                         # make band selection explicit
    a = src.read(band, masked=True)  # masked-array True means invalid
    values = np.asarray(a.data)
    valid = ~np.ma.getmaskarray(a)
    # Optional extra policy, only if intended (not a substitute for nodata metadata):
    # valid &= values != some_documented_excluded_code
    x = values[valid]
    codes, counts = np.unique(x, return_counts=True)
    total = int(counts.sum())
    rows = [{"class": code.item() if hasattr(code, "item") else code,
             "count": int(n), "proportion": float(n / total)}
            for code, n in zip(codes, counts)] if total else []
    metadata = {"crs": src.crs, "transform": src.transform,
                "nodata": src.nodata, "valid_cells": total}
```

Also inspect `src.read_masks(band)` (nonzero = valid) when mask provenance matters. A dataset may have an explicit mask whose behavior supersedes nodata metadata; check the actual validity mask, not only `src.nodata`. Use Rasterio block windows for large inputs and merge frequency dictionaries. Store codes in a dtype that preserves values; avoid integer casts unless codes are known integral.

A simple per-feature mask pattern (conceptual; supply GeoJSON-like geometries in raster CRS and a stable zone ID):

```python
from rasterio.mask import mask

with rasterio.open("classes.tif") as src:
    # geoms_reprojected = zones.to_crs(src.crs).geometry
    for zone_id, geom in zip(zone_ids, geoms_reprojected):
        try:
            clipped, transform = mask(src, [geom], indexes=1,
                                      crop=True, all_touched=False,
                                      filled=False)
        except ValueError:  # no overlap; distinguish/report this zone
            ...
        # In current Rasterio, filled=False gives a masked array.
        # Combine its mask with any task-specific validity constraints, then count.
```

Treat snippets as patterns, not a complete production pipeline: handle no-overlap exceptions, malformed/empty shapes, file I/O, category metadata, and version differences. For huge numbers of zones, a per-feature crop is often expensive; windowing/spatial indexing or a tested zonal cross-tab may be preferable. Do not assume a vectorized label raster handles overlaps in the desired way.

Supporting helper: `class_counts.py` provides a dependency-light NumPy counting routine for an already-read categorical array. It does not read GIS files, infer a mask from a nodata code, assign physical area, or rasterize zones.

## Common errors and their consequences

- **Counting nodata as a class, or dropping valid zero:** incorrect frequency totals. Respect explicit masks and verify sentinel values against metadata and a few known cells.
- **Confusing mask polarity:** in Rasterio `read_masks` nonzero means valid; in NumPy masked arrays `True` means invalid.
- **Using filled mask output with default zero:** zero can be genuine data and may be mistaken for outside/nodata. Prefer masked output or a separate Boolean mask.
- **Using vector coordinates in a different CRS:** wrong or empty pixel selection. Reproject vectors to raster CRS; do not just assign a CRS label.
- **Treating `all_touched` as truth:** boundary policy changes the estimand. It can particularly affect small zones; record the choice and test edge cells.
- **Assuming zones partition space:** overlapping features can count the same pixel more than once; gaps may leave pixels unassigned.
- **Multiplying every count by `xres*yres`:** invalid for geographic grids, varied-area cells, rotated transforms if using the shortcut, or unsuitable projections.
- **Using `bincount` on sparse/negative values or int-casting floats:** wasteful or changes category identity.
- **Silently reprojecting/resampling or summarizing a mismatched band:** changes alignment/class values and therefore the answer.
- **Returning only percentages:** conceals the denominator and small sample sizes. Provide count and valid total alongside proportions.

### Geographic class-area and boundary challenge

Inspect a narrow river, road, coastline, small island or irregular administrative zone when such features occur. Compare class composition under center versus touched/fractional membership when these choices materially affect the estimate. Verify category definitions, source raster vintage and whether masked cells represent geographic noncoverage or actual classes. Confirm that per-zone class counts refer to the intended geographical footprint, that adjacent zones are not silently double-counted when unique area is required, and that area precision does not exceed input pixel support.

## Verification and expected outcomes

A credible result normally includes class code (and metadata-backed label if available), count, denominator, proportion, and—only if justified—area and units. For zonal results, include zone ID, empty-zone status, membership rule, and whether overlap was allowed. Document raster/band identifiers, CRS/transform, mask/nodata interpretation, category domain, and software versions when reproducibility matters.

Check these invariants before delivery:

- For a single scope with no class exclusions, `sum(counts) == valid included cells`; class codes are neither missing nor spuriously added.
- Counts are nonnegative integers. Where `N > 0`, proportions lie in `[0,1]` and sum to 1 within floating-point tolerance; where `N == 0`, proportions are null/undefined.
- If a class domain is declared, all observed codes are in it, and requested absent classes appear as zero only by deliberate choice.
- For disjoint zones that partition the raster under the same mask and inclusion rule, aggregated zone counts reconcile with the global count. Do not impose this invariant on overlapping zones or incomplete coverage.
- Area totals agree with the count-area formula under equal-cell assumptions; for weighted cells, reconcile to the sum of weights. Compare with raster footprint/independent calculations where possible.
- Manually calculate a tiny synthetic raster with a nodata cell, valid class zero, sparse/negative code, and a boundary-crossing polygon. Verify every selected pixel and denominator. Add a second overlapping polygon, an empty zone, and a no-overlap zone to test reporting and overlap behavior.

If metadata or class semantics are incomplete, useful descriptive counts may still be reported with explicit limitations; do not invent labels, area accuracy, or classification meaning. Defer only the unsupported inference, not necessarily all descriptive summaries.

## Decision rules and supporting evidence

### honor-validity-and-class-domain

When: Before counting raster classes, or when metadata/mask semantics are uncertain.

Action: Inspect band, dtype, CRS, transform, nodata, mask flags, and any class table. Build valid-cell selection from Rasterio's dataset mask or masked-array mask (opposite polarity) rather than excluding a guessed numeric value. Keep zero as a class if valid; explicitly handle NaN/continuous inputs and document unexpected codes.

Limits: Mask metadata may itself be wrong or ambiguous; cross-check valid/invalid examples and authoritative class metadata. A validity mask does not define semantic class meanings.

Check: For a small subset, compare values to read_masks(band) and check expected valid zero and nodata cells. Reconcile class count to the number of valid included cells.

Sources: [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/masks.rst.txt)

### explicit-zone-membership

When: When each polygon feature needs a per-zone class summary.

Action: First define whether zone summaries represent included raster *cells*, physical area of land-cover classes, or precise geographic overlap within narrow/irregular areas. Inspect source class meaning, pixel resolution, zone boundary accuracy and the treatment of mixed/edge cells. Then align geometries to raster CRS and select center, all-touched or defensible fractional-cell inclusion as appropriate; do not choose all-touched merely to make a zone nonempty. Prefer masked output or explicit Boolean masks to avoid conflating outside fill with a valid class. Preserve zone IDs and define overlap behavior.

Limits: Neither rule is fractional coverage. Overlapping polygons may legitimately count the same pixel in each zone; a single zone-label raster can overwrite or arbitrate overlaps. Results depend on raster transform and boundaries.

Check: Record all_touched and CRS transformation; inspect rasterized masks on a tiny known grid and manually verify edge cells, empty zones, and overlap treatment.

Sources: [rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/api/rasterio.mask.html)

### physical-area-conversion

When: When output requires class area rather than only pixel count.

Action: For a projected grid with known linear units and defensible local area accuracy, compute map-plane cell area from affine determinant abs(a*e - b*d), convert squared CRS units to requested area units, and multiply by class count only when cells have equal area. For geographic or area-distorted grids, use a suitable equal-area representation or geodesic/per-cell areas appropriate to region and accuracy. State whether these are raster-cell areas or fractional polygon-intersection areas.

Limits: A projected CRS is not automatically equal-area; determinant area is in coordinate-plane squared units and may not equal ground area. Geographic-grid cells vary in physical area. Fractional allocation requires a separate method.

Check: Check CRS units and whether area distortion is acceptable. Confirm total calculated area against expected raster footprint or independent region-appropriate area computation.

Sources: [GeoPandas 0.14.3+0.g5558c35.dirty documentation](https://geopandas.org/en/v0.14.3/docs/reference/api/geopandas.GeoSeries.area.html), [GeoPandas 0.14.3+0.g5558c35.dirty documentation](https://geopandas.org/en/v0.14.3/docs/reference/api/geopandas.GeoSeries.area.html)

### select-counting-strategy

When: When choosing a counting method based on raster size, class dtype, and value domain.

Action: For in-memory categorical rasters, flatten only valid cells and use numpy.unique(..., return_counts=True) for general codes. Use numpy.bincount only for compact nonnegative integer classes where max code does not cause excessive allocation; remap sparse/negative codes or use unique. For large datasets, accumulate unique/count results from raster windows, applying each window's valid mask; combine counts by class.

Limits: Do not treat continuous floating values as categories without explicit quantization or class breaks. Do not cast values to integers unless codes are known integral. Window logic must preserve the same mask and zone membership policy.

Check: Check combined window counts equal a small whole-array reference; include negative/sparse codes and masked valid zeros in tests. Monitor memory use for high-valued sparse codes.

Sources: [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/masks.rst.txt)

### reconcile-summary-output

When: Before delivering a table, file, or narrative class summary.

Action: Report the valid included-cell denominator, count by class, proportions using that denominator, and area only with its method/units. Preserve missing classes as zeros only if the category domain is supplied; preserve empty zones with explicit zero denominator and undefined proportions. Document polygon inclusion, overlaps, alignment, NoData, class labels, and outputs' scope.

Limits: Overlapping zones can make cross-zone totals exceed the raster's global valid count; excluded categories or different denominators make cross-table reconciliation inappropriate unless explained.

Check: Assert sum class counts equals valid cell denominator per disjoint scope; proportions sum to 1 (within floating tolerance) where denominator > 0; compare area total and output records against expectations.

Sources: [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/masks.rst.txt)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independently supplied reference suite was available; five helper checks and supplementary probes were self-authored and establish only expected behavior on those cases.
- The package does not include an end-to-end production zonal pipeline; CRS/data validity, overlap semantics, library versions, and real-data suitability must be checked for each job.
- Area accuracy depends on the input CRS and chosen area method; guidance cannot select an appropriate projection or area weighting without the study region and accuracy requirement.
- No independent expert review or unseen-task evaluation was performed.
