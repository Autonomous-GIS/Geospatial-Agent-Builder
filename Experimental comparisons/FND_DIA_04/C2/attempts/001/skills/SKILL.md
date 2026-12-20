# Python GIS for terrain and land-cover analysis

## Capability and limits

Use this guide to plan, implement and verify raster-centered terrain and land-cover work in Python: input inspection, raster alignment, terrain derivatives, class/area summaries, zonal comparisons and reproducible outputs. Typical tools are Rasterio/GDAL, NumPy, GeoPandas, PyProj and (when needed) SciPy/xarray. Confirm installed versions and APIs before choosing optional tools.

The request does not specify datasets, AOI, CRS, resolution, legend, accuracy requirements or target statistic. Do not silently choose these. Ask the caller when a choice could change the result; otherwise state a defensible assumption and keep it visible. This is not a substitute for image-classification training/accuracy assessment, hydrologic conditioning/modeling, causal inference or source-data validation. Do not infer class meanings, vertical datum, positional accuracy or thematic accuracy from numeric codes alone.

## Geographic landscape processes determine the terrain–land-cover workflow

A DEM and a land-cover classification represent **different geographic properties**: one records a surface and its topography; the other records categorical conditions with a specific observation design and mapping legend. Before selecting slope derivatives or resampling rules, determine which landscape phenomenon the user intends to examine—terrain controls on vegetation, land-cover change by landform, runoff potential, landslide exposure or descriptive distribution across elevation classes.

Establish whether elevation represents bare earth or a surface containing vegetation/buildings; identify vertical datum, spatial scale and acquisition dates. For land cover, verify whether classes denote physical cover, land use or habitat condition, and whether mixed pixels and minimum mapping units are material. An apparent relation between steep slopes and forest may reflect actual ecological processes, correlated accessibility and land-use history, a biased source classification, or a coarse DEM; a raster overlay cannot determine causation.

Derive analysis support from the question: choose a resolution sufficient for terrain features but no finer than the original data warrant, use meaningful slope/aspect neighborhood and vertical-to-horizontal ratios, and treat resampling class labels separately from physical elevation. Where datasets differ in vintage, acknowledge possible landscape change rather than assuming they describe the same world. Decide whether the statistic requires per-class elevation distributions, pixel counts or *physical* class areas; these have different denominators and sensitivity to spatial support.

**Decision record:** specific process and hypothesis, landform/land-cover entities, temporal and grid support, allowed transformations, measurement and mask assumptions, geographic alternate explanations, and limits on ecological interpretation.

## First establish what the data mean

Inspect each dataset before processing. For rasters, record CRS, bounds, affine transform, width/height, band count, dtype, NoData and mask, band units/descriptions, scale/offset, resolution and tags. For vector data, inspect CRS, geometry type/validity, identifiers and relevant attributes. Check elevation units and vertical datum; check the land-cover product's date, legend, class definitions, and any confidence/quality layers. Determine whether elevation represents bare earth (DEM/DTM) or surface objects (DSM): a DSM may make buildings and canopy dominate derivatives. A class map is a nominal categorical variable, not a measurement scale.

Keep three things distinct in notes and outputs: observed metadata/evidence, assumptions adopted for processing, and unresolved uncertainty. If a datum or scale is unknown, do not invent one. A limited descriptive analysis can still be useful if the uncertainty is disclosed and it does not invalidate the requested quantity.

## Grid, CRS, resampling, and validity

Before cell-by-cell analysis, choose a single grid deliberately: target CRS, pixel size, origin/alignment, extent, width/height, and AOI/zone inclusion policy. A CRS suitable for local distance/area is not automatically suitable elsewhere; select a locally appropriate projected CRS for a compact AOI or an appropriate equal-area CRS for area totals. Evaluate distortion for the AOI and express units. Do not use raw degree-squared area, and do not assume Web Mercator is an area-accurate choice. Rasterio's reprojection maps a destination grid's coordinates to the source grid; `calculate_default_transform` can suggest a grid, but it does not know the analytical objective.

Reproject/resample each input to the agreed grid (or use a carefully configured virtual warp). For categorical land cover, use nearest neighbor so output codes remain members of the original legend. For continuous elevation or terrain surfaces, choose an interpolation method (for example bilinear/cubic) according to whether smoothing is acceptable; aggregate/downsample with a method appropriate to the quantity. Any resampling changes the sampled surface; record it. Do not repeatedly resample. Resampling is not a repair for a poor-resolution source.

A matching shape is not proof of alignment. Confirm CRS, transform/origin, resolution, bounds, and pixel centers. Handle nodata/masks explicitly. In Rasterio, a GDAL valid-data mask uses nonzero for valid, while a NumPy masked array uses `True` for invalid; polarity mistakes invert the study area. A numeric value such as zero may be a valid elevation or class. Do not replace unknown/masked cells with zero. Build a joint valid mask for each paired analysis (land cover AND terrain AND AOI), and report excluded/valid counts.

Example alignment pattern (choose `dst_crs`, destination grid and nodata intentionally; assumes the source's nodata metadata is correct):

```python
import numpy as np
import rasterio
from rasterio.warp import reproject
from rasterio.enums import Resampling

with rasterio.open("landcover.tif") as src, rasterio.open("reference_grid.tif") as ref:
    nodata = 0  # ONLY if 0 is not a valid class and is documented as output NoData
    dst = np.full((ref.height, ref.width), nodata, dtype=src.dtypes[0])
    reproject(
        source=rasterio.band(src, 1), destination=dst,
        src_transform=src.transform, src_crs=src.crs, src_nodata=src.nodata,
        dst_transform=ref.transform, dst_crs=ref.crs, dst_nodata=nodata,
        resampling=Resampling.nearest, init_dest_nodata=True,
    )
```

If a source has a separate mask/alpha band or no reliable `src.nodata`, inspect and warp its validity mask deliberately rather than assuming the sentinel handles it. Choose an output sentinel that cannot collide with a valid value, or write a dataset mask. Use a floating output dtype for interpolated continuous data and preserve meaningful NoData. For large rasters, process windows/chunks rather than loading everything into memory; ensure window transforms and masks are correct.

## Terrain analysis: select a measure that answers the question

Terrain derivatives estimate local shape from a DEM/DSM; their values depend on input resolution, neighborhood/algorithm, surface noise, vertical/horizontal units, and edge/NoData handling. Use the finest resolution only when it represents reliable terrain at the scale of interest; finer grids can amplify noise. For a multiscale question, compute and label results at multiple justified scales instead of implying one is universally correct.

- **Slope** measures gradient magnitude; specify degrees or percent (percent = 100 × rise/run; degrees = arctan(rise/run)). A percent value can exceed 100; degree slope is bounded by 90 in the ideal definition. Confirm the software's convention.
- **Aspect** gives direction of steepest descent/ascent per the software convention. Verify whether it reports clockwise from north, whether flats get a sentinel, and how circular direction is summarized. Ordinary arithmetic averaging of angles (e.g. 359° and 1°) is wrong; use circular statistics or report directional categories.
- **Hillshade** is a visualization under a chosen artificial illumination, not a physical land-cover or elevation metric. Record azimuth/altitude and vertical exaggeration; do not use as a quantitative substitute for terrain.
- **Curvature, roughness, TRI, TPI, and local relief** answer different neighborhood/scale questions. Define neighborhood and sign/units from the chosen implementation, and validate against synthetic surfaces. Do not assume similarly named indices from different packages are interchangeable.

A critical unit check: confirm horizontal CRS units and vertical elevation units before computing gradients. If x/y are metres and z is feet, convert or supply the correct vertical/horizontal scale; do not assume an algorithm guessed correctly. Avoid calculating terrain derivatives directly in angular coordinates. At high latitudes or broad extents, geographic coordinate distances vary and may require reprojection; do not apply an equatorial constant correction universally. Record gradient algorithm, scale factors, output unit, DEM source, resolution and edge policy.

GDAL's `gdal raster slope` (introduced in GDAL 3.11; check installed GDAL version) supports degree/percent units, scale factors, gradient algorithms (Horn or Zevenbergen–Thorne), and edge behavior. Use explicit options and inspect the command's installed-version help. Other libraries are viable only after confirming their method, units, defaults and nodata behavior. A default setting is not evidence that it suits the task.

## Land-cover and zonal summaries

For class counts or proportions, use a categorical histogram/crosstab (`numpy.unique(..., return_counts=True)` or an equivalent) after masking invalid cells. Never average class codes or interpolate them as if values were continuous. Join codes to the source legend for interpretation; preserve unknown codes as unknown rather than relabeling them by guess.

For polygon zones, reproject zones to the raster CRS before rasterization/masking. Specify the pixel inclusion rule. Rasterio's default center-based rule includes pixels whose centers lie within a polygon (with a line rasterization rule); `all_touched=True` includes every touched pixel. The latter changes results near boundaries and can assign one cell to multiple adjacent zones. Choose based on the question and report it; compare both for boundary-sensitive/small zones. Define how overlapping polygons are handled (independent zone summaries can legitimately reuse cells; a partitioned total cannot).

For each zone, report class pixel counts, valid included pixel count, class proportions with denominator, and exclusions. Distinguish a class with zero observed pixels from a zone with no valid raster coverage. Reconcile sums: class counts should sum to valid included pixels and proportions to 1 (subject to stated rounding and included classes). If zones have differing coverage, use each zone's own valid denominator.

Area is not always count × a constant. For a suitable projected grid with known linear units and constant pixel footprint, pixel area is the affine determinant `abs(a*e - b*d)` in squared map units (convert to square metres as needed); account for projection distortion and non-metre units. For geographic grids or variable ground area, use per-cell geodesic/ellipsoidal pixel areas or a suitable equal-area workflow. Do not report class area from pixel counts alone as physical area when cell ground areas vary.

To compare terrain by class, first align the grids, form a joint valid mask, and report paired sample counts for every class. Means/medians/distributions describe association, not causal effect or land-cover classification accuracy. Consider stratification/uncertainty and spatial dependence before inferential tests; pixels are not automatically independent samples.

Illustrative histogram and count invariant for already aligned arrays:

```python
valid = (lc_valid & terrain_valid & zone_mask)
classes, counts = np.unique(lc[valid], return_counts=True)
assert int(counts.sum()) == int(valid.sum())
# Map `classes` through the documented legend; do not interpret as ordered values.
```

Here `lc_valid`, `terrain_valid`, and `zone_mask` must be Boolean arrays with identical alignment/shape; use `True` to mean included in this expression. Keep that convention distinct from NumPy masked-array masks (`True` means excluded).

## Implementation and delivery practice

Prefer explicit, small steps with named parameters over opaque chains. Use context managers for raster datasets, preserve source metadata only when still correct, and create output profiles intentionally (driver, CRS, transform, dimensions, dtype, compression, nodata/mask). Avoid copying a source profile unchanged when output dtype, band count or nodata differs. For vectors, preserve stable zone IDs and write the CRS. Log software versions (Python, Rasterio/GDAL, PROJ, GeoPandas), inputs/version/date, CRS/grid, resampling, masks, algorithm parameters and outputs. Use a scratch output and atomic replacement where practical; do not overwrite source data.

Do not silently repair invalid geometries, fill DEM voids, clip edge artifacts, or change class schemes. If necessary, define the repair/fill method, preserve an unmodified copy, and quantify its effect. Visual inspection (map/hillshade/class map) is useful for gross artifacts but cannot replace numerical validation. For huge rasters, windowed processing and streaming accumulators can control memory; test results against an in-memory small subset.

### Geography-based plausibility checks

Inspect steep slopes, narrow valleys, ridge lines, forest–urban edges, water bodies, cloud/no-data boundaries and tile seams where applicable. Verify that any terrain–class relationship persists under justified grid/scale and inclusion choices; investigate unexpected distributions that follow raster alignment, mismatched data years or classification errors. Check terrain derivative units and the representation of true depressions before treating apparent landform features as artifacts. An aligned pair of grids does not independently validate the physical relationship they appear to show.

## Verification checklist: test the result, not just successful execution

1. **Input/CRS:** Confirm CRS is known and plausible, coordinate units and elevation units are known, AOI intersects data, bounds are sensible, and source nodata/mask interpretation is checked. A CRS label cannot correct coordinates stored in the wrong CRS.
2. **Alignment:** Assert CRS, transform, dimensions, bounds and pixel centers agree for all cellwise inputs. Check valid overlap and that output coverage matches intended AOI. Check class codes remain allowed after warping.
3. **Terrain:** On a synthetic plane, confirm slope magnitude/direction; on a flat plane, confirm near-zero slope and expected aspect/flat handling. Verify degree versus percent and vertical scaling. Inspect finite values, plausible ranges, nodata borders/void propagation, and known locations; compare selected samples to a second implementation or hand calculation. A one-cell edge difference may be expected from neighborhood algorithms but must be understood.
4. **Land cover/zones:** Check class histogram against valid mask; sum counts; recalculate proportions from counts; reconcile areas with valid zone area under the same pixel rule. Test center/all-touched sensitivity and overlap behavior. Confirm no-data is not a class and no invalid code was invented.
5. **Outputs:** Reopen every output and inspect CRS, transform, dimensions, dtype, nodata/mask, bounds and tags. Check sampled values and summary totals against source arrays/reference calculations. Keep a reproducible parameter/provenance record. Report test results, units, assumptions, exclusions, scale, known limitations and any unresolved uncertainty.

Expected outcomes are aligned, interpretable rasters with explicit units/masks; per-zone/class counts, proportions or areas with defined denominators; and terrain summaries tied to documented resolution and algorithm. If key metadata are absent, the correct outcome may be a qualified partial result or a focused request for clarification—not a confident invented value.

## Evidence and source-specific cautions

This guide's processing choices are supported in part by official documentation: Rasterio reprojection/resampling and nodata-mask topics; Rasterio feature masking semantics; GeoPandas `GeoSeries.area`; and GDAL slope. GDAL `gdal raster slope` is documented as added in GDAL 3.11, so check local availability. Documentation establishes software behavior, not the validity of a chosen study design or the source data's accuracy. Sources: [Rasterio reprojection](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [Rasterio resampling](https://rasterio.readthedocs.io/en/latest/topics/resampling.html), [Rasterio masks](https://rasterio.readthedocs.io/en/latest/topics/masks.html), [Rasterio feature API](https://rasterio.readthedocs.io/en/stable/api/rasterio.features.html), [GeoPandas area](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html), [GDAL slope](https://gdal.org/en/stable/programs/gdal_raster_slope.html).

No dataset-specific workflow or implementation has been executed in this build. This is reusable decision guidance, not a claim of independently validated analytical code.

## Decision rules and supporting evidence

### choose_valid_common_grid

When: When combining rasters or rasterizing zone geometries, especially when inputs differ in CRS, transform, resolution, or bounds.

Action: Determine the relevant landform and landscape pattern first, including spatial scale, physical surface meaning, classification ontology and temporal comparability. Choose a documented destination CRS appropriate to the AOI and measurement; explicitly define target transform, resolution, extent, and dimensions, and warp each layer to it. Use nearest-neighbor for categorical labels; select interpolation/statistical resampling for continuous surfaces based on the analysis. Preserve/propagate validity masks and report the resampling and overlap policy.

Limits: Do not treat automatically estimated output grids as analytically optimal. Do not resample class identifiers with bilinear/cubic. Equal array shapes alone do not establish alignment. A projected CRS is not automatically area/distance suitable; assess distortion and units for AOI.

Check: After warping, compare CRS, affine transform, width/height, bounds, and pixel-center locations for every input. Check valid-mask overlap and AOI coverage; confirm categorical unique values are a subset of documented class codes plus NoData. Test a small synthetic categorical raster and known coordinate mapping.

Sources: [Reprojection — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [Resampling — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/resampling.html)

### derive_terrain_with_units

When: When calculating slope, aspect, hillshade, or other neighborhood terrain derivatives from an elevation grid.

Action: Establish horizontal CRS units and elevation units/scale before differentiating; use a suitable projected CRS with locally meaningful linear units or correctly account for geographic-unit variation. Choose algorithm, neighborhood/resolution, degree versus percent, and edge/NoData policy deliberately. Record method, scale, units, and DEM provenance.

Limits: Slope/aspect are scale-dependent summaries, not resolution-independent ground truth. Do not assume z and x/y units match or that software inferred scale correctly. Avoid computing terrain derivatives in angular coordinates, particularly at high latitudes, without justified correction. Curvature and other derivatives need additional method-specific checks.

Check: Test on a synthetic planar DEM with known gradient and direction, verify degree/percent conversion and expected aspect convention, inspect finite range/units and NoData footprint, and compare spot values with an independent GIS implementation or manual difference calculation.

Sources: [gdal raster slope — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_slope.html), [gdal raster slope — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_slope.html)

### summarize_categorical_landcover

When: When computing land-cover class counts, areas/proportions, zonal statistics, or terrain summaries by class or polygon zone.

Action: Treat class IDs as nominal categories, not continuous numbers. Exclude invalid/NoData cells with the explicit shared-validity mask; retain class legend. Define zone-pixel inclusion (center-based versus all-touched) and overlap rules. Compute class counts and per-zone valid denominators; convert to area using suitable equal-area/local projected pixel areas or geodesic/geographic pixel-area methods, not raw degree-squared area. For terrain-by-class summaries, align grids and report valid paired sample counts.

Limits: Pixel count times nominal pixel area is inaccurate where pixel ground area varies materially or grid is geographic. All-touched polygons can double-count pixels across neighboring zones unless designed to partition. A category raster reprojected with continuous interpolation creates invalid classes. Descriptive associations do not establish causal effects or class accuracy.

Check: For each zone reconcile class counts with valid included pixels and sum class areas to the total area under the same inclusion convention; distinguish no coverage from zero class. Compare center/all-touched estimates for boundary-sensitive zones; check unexpected classes against legend and record valid paired counts for terrain summaries.

Sources: [rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/api/rasterio.features.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html)

### audit_masks_provenance_outputs

When: Before analysis with incomplete metadata, when masks/nodata are present, and before delivering derivative or summary outputs.

Action: Inspect CRS, transform, units, nodata values/masks, band descriptions, scale/offset, data range, class legend and source provenance; keep evidence and assumptions separate. Use explicit masks rather than sentinel assumptions, documenting semantics. Save parameters/software versions and counts; write appropriate dtype/nodata metadata, reopen outputs, and verify grid and summary accounting.

Limits: Missing metadata should be reported, not silently inferred; it may still permit bounded descriptive work when a safe assumption is declared. Do not replace unknown nodata with zero, or describe descriptive summaries as validated accuracy/causal inference. This check does not validate source positional/thematic accuracy.

Check: Reopen every written raster/vector and check dimensions, CRS, transform, dtypes, nodata/mask and bounds; compare output valid-pixel counts and summary totals with inputs. Test a known masked value and spot-check independent statistics; include reproducible inputs, parameters and software versions.

Sources: [Nodata Masks — rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance: no executable helper is included and no executable checks were run.
- No independently supplied reference cases or unseen-task comparisons were available; no independent correctness or improvement claim is made.
- No specific input dataset, CRS, vertical datum, classification legend, GDAL/Rasterio environment, or analytical objective was validated; the caller must verify source-specific assumptions and installed API/version behavior.
