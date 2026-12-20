---
name: python-raster-coverage
summary: Assess raster footprint and valid-data coverage of an AOI in Python with explicit grid, mask, and denominator assumptions.
---

# Python raster coverage assessment

## Capability and scope

Use this guidance when a GIS agent must determine whether georeferenced raster data cover an area of interest (AOI), quantify usable pixels, locate gaps, or compare several tiles/scenes. “Coverage” is ambiguous: report **geometric footprint coverage** and **valid-data coverage** separately. This skill assumes local raster/vector data and GDAL-backed Python tooling (Rasterio, NumPy; optionally GeoPandas, Shapely, pyproj). No AOI schema, quality threshold, band policy, time aggregation, or definition of “usable” is presumed.

Coverage is a descriptive spatial-data check, not a measure of positional/thematic accuracy, temporal completeness, or fitness for a downstream model. Never invent a universal pass percentage. Use user-specified criteria only.

## Geographic observation footprint determines raster coverage

**Raster coverage is a statement about where an eligible geographic phenomenon was actually observed or modeled, not merely where an array's rectangular bounds intersect an AOI.** Establish what the study area represents and which parts of the source footprint should count before selecting masks, grid resolution and coverage calculations.

An AOI may be an administrative region, watershed, populated catchment, vegetation habitat or environmental process footprint. For a coastline, a NoData water mask may be correct when the target is land vegetation but missing information when mapping coastal bathymetry. A valid land-cover cell at 30 m does not demonstrate that a narrow stream is accurately observed within it. For multispectral imagery, some bands may be missing independently; source footprints and acquisition dates can differ. A single global percent can conceal an unobserved village, a cloud-obscured critical habitat or a time window relevant to the actual scientific question.

**Choose denominator and inclusion from geography:** eligible land area versus total administrative area, valid population-support cells versus all grid cells, and temporal observations during the requested season/event are distinct. Derive center, all-touched or fractional area treatment from AOI boundary scale and actual pixel support, and make overlapping scenes count once for unique geographic coverage. Where projection distortion is relevant, report ground-area coverage rather than only count of nonuniform cells.

**Decision record:** geographic phenomenon and AOI purpose, source footprint/date/resolution, eligible spatial/temporal support, band-specific validity, pixel inclusion/ground-area model, overlaps and gaps, uncertainty and the limited claim coverage can support.

## Concepts and decision path

1. **Define the question and denominator.** Is the requested result bounds/footprint intersection, valid fraction of AOI, valid fraction only within the raster footprint, or a union across sources? Specify band(s), dates, and whether every required band/source must be valid. Do not report a percentage without naming its denominator. If the AOI extends outside a raster, a mask made only on that raster's dimensions omits the outside portion; it therefore reports validity *within the rasterized extent*, not coverage of the whole AOI.
2. **Check georeferencing before overlay.** Inspect `crs`, `transform`, `width`, `height`, bounds, nodata, `mask_flag_enums`, band descriptions/color interpretation and relevant metadata. A raster transform maps pixel/line positions into coordinates; pixel `(0, 0)` is a corner and `(0.5, 0.5)` its center. Rotated grids make axis-aligned bounds envelopes potentially misleading. If georeferencing uses GCPs/RPCs rather than an affine transform, do not treat the affine transform/bounds as authoritative. A missing CRS is not fixable by guessing.
3. **Put geometries in the raster or analysis-grid CRS.** Reproject AOI vectors with `GeoDataFrame.to_crs(raster_crs)` or `rasterio.warp.transform_geom`; do not merely assign CRS labels. Check empty/invalid geometries and handle repair explicitly rather than silently changing the AOI. For antimeridian/polar AOIs or unsuitable projections, choose a suitable transformation/area method and inspect results.
4. **Choose a footprint metric.** Bounds overlap is a fast screening test, not coverage. For affine rasters, construct the actual grid footprint polygon from the transformed outer corners `(0,0)`, `(width,0)`, `(width,height)`, `(0,height)` in raster CRS; intersect with AOI for geometric overlap. For non-affine georeferencing, derive footprint using the actual geolocation model. Report overlap relative to AOI with a stated area method/CRS when area fraction is needed.
5. **Choose pixel coverage semantics.** Rasterize AOI on a declared grid. Rasterio's default selects pixels whose centers are inside (with Bresenham line behavior); `all_touched=True` selects every touched cell and commonly inflates narrow-boundary counts. Neither is universally correct. Keep this choice consistent and disclose it. Rasterized cell counts are not exact fractional AOI area, especially at boundaries.
6. **Define valid data, not just nonzero data.** Use `src.read_masks(band) > 0` as a band mask where appropriate; GDAL mask nonzero means valid. NumPy masked-array masks have inverse polarity (`True` means invalid). Inspect per-band versus dataset-wide masks and alpha semantics. Use selected band's validity for single-band coverage; combine masks with AND if all bands are required, OR if any one is sufficient. A nodata sentinel of zero may collide with legitimate zero-valued samples. Apply extra domain exclusions (clouds, QA flags, saturation, physically impossible values) only from product documentation/user criteria and record them.
7. **Decide whether a common grid is necessary.** Per-raster AOI statistics can be computed in each raster's CRS/grid after reprojecting the AOI. Pixel-wise union/overlap or cross-source cell comparisons require an explicit common target CRS, transform, extent and resolution; warp validity masks consistently and make out-of-footprint cells invalid. Raw pixel counts from different grids are not directly comparable. A warp changes sampling and boundary membership; record resampling/edge policy. For categorical validity masks, nearest-neighbor is a usual choice, but a conservative “any source contribution” or “all contributors valid” policy may be needed for the application.
8. **Aggregate with an explicit meaning.** On aligned grids, union-of-any-valid-source is Boolean OR and all-sources-valid is AND; count the resulting cells once. Do not sum tile areas when overlap exists. Keep different dates separate unless “available at any date” or another temporal rule is explicitly requested. A mosaic's source precedence is a different question from coverage union.
9. **Report and verify.** Include source IDs, band/date, AOI and raster CRS, grid dimensions/transform/resolution, validity rule, pixel boundary rule, denominator, selected AOI cells, valid cells, invalid cells, percentage, geometric overlap, uncovered region/gaps, and warnings. State whether areas are planar in a projected CRS, geodesic, or pixel-count approximations. Empty denominator is undefined (`None`), not 0% or 100%.

## Practical Rasterio pattern

This pattern computes a *within-this-raster-grid pixel fraction*. The AOI geometries must already be in `src.crs`; the denominator does not include AOI parts beyond the raster's dimensions. The boolean polarity is made explicit to avoid confusing Rasterio geometry masks with NumPy masked-array masks.

```python
import numpy as np
from rasterio.features import geometry_mask

band = 1
# geoms: iterable of GeoJSON-like/Shapely geometries in src.crs
outside = geometry_mask(
    geoms,
    out_shape=(src.height, src.width),
    transform=src.transform,
    all_touched=False,  # choose and document; True means any touched pixel
    invert=False,
)
aoi_on_raster = ~outside                 # geometry_mask False means selected
valid = src.read_masks(band) > 0          # mask nonzero means valid
in_aoi_valid = aoi_on_raster & valid
n_aoi = int(np.count_nonzero(aoi_on_raster))
n_valid = int(np.count_nonzero(in_aoi_valid))
percent_within_grid = 100 * n_valid / n_aoi if n_aoi else None
```

For **whole-AOI coverage** including portions outside a dataset, rasterize the AOI on a declared analysis grid spanning the entire AOI, then project/warp the raster's validity mask onto that grid. Cells in AOI beyond the source footprint must remain invalid in the full denominator. Alternatively calculate geometric AOI∩footprint area separately, and label valid fraction within footprint distinctly. Do not quietly change denominator based on what happens to intersect the file.

For multiple sources on the same exact grid:

```python
union_valid = np.logical_or.reduce(valid_masks)  # any source valid
all_valid = np.logical_and.reduce(valid_masks)   # every required source valid
```

Require same shape **and** same CRS/transform/grid before applying these operations. Reproject/warp if they do not match.

A small tested count helper is in [`coverage_math.py`](coverage_math.py). Its `aoi_cells` must already represent the full chosen denominator; `valid_cells` must be false outside the source footprint. It rejects differently shaped arrays and returns `coverage_percent=None` for an empty AOI grid. It does not perform geospatial reprojection, AOI rasterization, validity interpretation, or area weighting.

### Geographic completeness challenge

Inspect a coastal boundary with valid water masks, a narrow river or habitat corridor, a cloud-obscured critical portion of the AOI, and scenes overlapping in space but not time where relevant. Compare coverage counts with eligible ground area and actual band/time validity; avoid inflating unique coverage by summing overlapping source pixels. If high total coverage masks missing observations in the area or season of interest, report that specific scientific gap. A completely valid raster mask does not establish sufficient spatial resolution, source accuracy or fitness for the downstream geographic question.

## Verification and common failure modes

- **CRS mismatch or mislabeled CRS:** visually plausible but displaced overlay. Verify CRS identifiers/units and known locations; transform geometries, do not relabel them.
- **Bounds used as data footprint:** rectangular extent can include nodata borders, rotated grid envelopes, or internal holes. Compare actual affine footprint and validity mask; map uncovered cells.
- **Wrong denominator:** AOI extends past dataset yet denominator counts only pixels inside dataset. Use a full-AOI grid or report a separate within-footprint fraction.
- **Mask polarity reversal:** `geometry_mask` defaults to False inside selected geometry, while `read_masks()>0` means valid; use named boolean arrays and verify with a toy shape.
- **Zero treated automatically as missing:** valid zeros can exist. Inspect masks, product docs and samples; do not infer data validity from pixel values alone.
- **Per-dataset mask used for band-specific question:** dataset mask may combine/represent bands differently. Inspect per-band masks and decide whether all/any bands are required.
- **Boundary policy hidden:** center-rule versus all-touched can materially change small/narrow AOIs. Report and test the selected setting.
- **Raw counts compared across grids/CRSs:** pixel sizes, orientations, ground area and alignment differ. Use common grid for cell-wise comparison or suitable area-weighted geometry calculations.
- **Overlapping tiles summed:** double counts overlap. Use Boolean union/intersection or exact geometric union.
- **Resampling silently alters coverage:** choose target grid and validity resampling rule deliberately; compare before/after counts and inspect edges.
- **A percentage presented as exact area:** pixel count fraction weights cells equally. Use fractional cell/AOI intersections, or area calculations in a suitable equal-area projection/geodesic method, when exact area fractions matter.

Verification should include: a tiny hand-checkable mask with valid zero and invalid cells; an AOI partly outside the raster; a boundary-touching geometry under both pixelization policies; overlapping/disjoint sources; and deliberate CRS/grid mismatch. Reconcile `valid <= AOI denominator`, `invalid = denominator - valid`, percentage range `[0,100]`, and expected union counts. Independently inspect a map of AOI, footprint, valid cells, and gaps for consequential assessments. No acceptance decision is warranted when the user supplied no threshold.

## Evidence basis and limitations

The key implementation semantics are grounded in official [Rasterio masking API](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html), [Rasterio feature API](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html), [Rasterio nodata masks guide](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Rasterio reprojection guide](https://rasterio.readthedocs.io/en/latest/topics/reproject.html), and [GDAL raster data model](https://gdal.org/en/release-3.9/user/raster_data_model.html). The docs establish API behavior and data-model semantics; they do not establish an application-specific validity definition, acceptable threshold, best analysis grid, or universally correct area method. Those must come from task requirements and spatial context.

## Decision rules and supporting evidence

### coverage-distinguish-footprint-and-valid

When: An agent must determine whether a raster covers an AOI, particularly when only bounds/intersection are available or data contain nodata/masked regions.

Action: First determine which real land/water/settlement or environmental area is eligible for the study, what the sensor modeled or observed, and which missing bands/time periods would invalidate the scientific comparison. Report rectangular geometric grid-footprint overlap separately from valid-pixel coverage over that explicitly defined geographic support. Rasterize the AOI on the raster grid with an explicit boundary rule, intersect the AOI pixel-selection mask with the selected band's validity mask, and present selected AOI pixels, valid pixels, and percent. Do not call bounds overlap 'data coverage'.

Limits: Pixel-selected coverage is a grid-based approximation, not exact continuous area intersection; disclose center/Bresenham versus all-touched behavior. For rotated or non-affine georeferencing, use the actual transform/appropriate georeferencing mechanism rather than axis-aligned bounds alone.

Check: On a tiny known raster/AOI, inspect the AOI pixel mask and confirm selected count under the chosen all_touched setting; ensure out-of-raster AOI area is reflected as uncovered rather than omitted from the denominator.

Sources: [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html), [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html)

### respect-band-validity

When: Defining usable raster cells for coverage, especially when nodata sentinels, masks, alpha, or multiband requirements may be present.

Action: Inspect nodata values, per-band mask flags/read_masks, dataset mask and color interpretation; use the selected band's mask for single-band coverage, or explicitly combine per-band masks (usually AND when all required bands must be valid). Treat mask nonzero as valid and NumPy masked-array mask True as invalid. Apply domain-specific exclusions only when justified and recorded.

Limits: Dataset-wide mask semantics may differ from per-band semantics; do not assume all bands are required or that a zero pixel is nodata. No mask means all cells may appear valid to the file format even if semantically invalid. Verify source metadata against samples/domain knowledge.

Check: Create/check cases containing valid zero, nodata sentinel, external/internal mask, and band disagreement; compare read_masks/read(masked=True) outputs with the selected validity rule.

Sources: [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

### common-grid-before-comparison

When: Coverage must be compared across rasters with differing CRS, transforms, pixel sizes, or grids, or exact area statistics are requested.

Action: Transform AOI geometry into each raster CRS for independent per-raster stats. For pixel-wise union/overlap, define an explicit target CRS, affine transform, extent, and resolution, then warp validity masks onto that grid using a documented inclusion/resampling policy. Keep categorical validity masks nearest-neighbor unless a different conservative rule is explicitly required.

Limits: A reprojection changes sampling and may alter edge coverage; a default output grid is only a convenience, not an analytically neutral choice. Do not compare raw pixel counts across differing ground pixel areas. Geographic-degree pixels and projected map-area pixels are not automatically equal-area ground cells.

Check: Print and compare CRS, transform, width/height and resolution; warp a small synthetic validity mask to a defined grid and verify expected source/destination pixel correspondence and nodata edges.

Sources: [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=warp), [Raster Data Model — GDAL documentation](https://gdal.org/en/release-3.9/user/raster_data_model.html)

### union-without-double-counting

When: Coverage across multiple tiles, scenes, dates, or bands is requested.

Action: Choose the aggregation question first: union of any valid data, all required sources valid, per-source coverage, or temporal availability. For same aligned grid, combine boolean validity arrays with OR for any-source union or AND for all-source intersection; count union pixels once, not sum of per-file areas. For nonaligned grids, first define and document a common grid; keep dates/bands separate unless aggregation is intended.

Limits: Different dates are not interchangeable observations. A mosaic's overlap precedence and source priority are distinct from union coverage. Area-weighted aggregation needs appropriate cell areas or exact geometry methods; raw counts only represent grid cells.

Check: Test two synthetic masks: disjoint cells must give union count equal to both sets combined, overlaps count once, and all-source coverage must exclude cells absent from either source.

Sources: [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Reprojection — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/reproject.html?highlight=warp)

### report-auditable-coverage

When: Presenting a raster coverage result or determining whether it meets a user-specified criterion.

Action: Report metric definition and denominator, selected band(s), validity rule, AOI CRS/repair/transform, raster CRS/grid, pixel inclusion rule, counts, percent, footprint overlap, uncovered areas/gaps, overlaps, and warnings. Separate descriptive results from acceptance decisions; apply only a user/task-specified threshold and say when it is absent.

Limits: Pixel fraction is not exact AOI area fraction, especially at boundaries, in geographic CRS, on rotated/non-equal-area grids, or with all_touched. Use fractional pixel intersections or vector area calculations for exact area weighting, with a suitable area CRS/geodesic method. An empty denominator is undefined, not 0% or 100%.

Check: Reconcile AOI-selected cell count, valid cell count and percent; manually inspect a tiny case and map uncovered cells/geometry; state no pass/fail if no threshold supplied.

Sources: [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html), [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.features.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No independent reference-suite evaluation or external expert review was available; helper tests are self-authored count/arithmetic checks only.
- The Rasterio code pattern computes coverage only within the raster's array extent; whole-AOI coverage requires a correctly defined full-AOI analysis grid and explicit warp behavior.
- No particular AOI schema, product-specific validity/QA rules, acceptable percentage threshold, exact area method, or application-specific grid was supplied.
- The package is guidance, not a tested end-to-end GIS workflow for every CRS, rotated/GCP/RPC dataset, raster format, or antimeridian case.
