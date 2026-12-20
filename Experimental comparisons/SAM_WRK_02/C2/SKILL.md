---
name: python-terrain-analysis
description: Decision guidance for defensible Python GIS workflows on elevation rasters: DEM preflight, terrain derivatives, hydrologic terrain processing, implementation and validation.
---

# Python terrain analysis for GIS agents

## Purpose and scope

Use this skill when a GIS task asks you to inspect elevation data or derive/interpret terrain properties in Python. It covers raster DEM/DTM workflows: slope, aspect, curvature, hillshade, neighborhood terrain measures, and common flow-routing products. It helps choose a method, preserve spatial meaning, and test outputs. It is not a universal terrain-processing pipeline or a replacement for hydrologic/geomorphologic expertise.

Assume no particular DEM product, CRS, resolution, software version or output format until inspected. First clarify the analytical question and intended scale if they change the method. If they are unavailable, proceed with explicit bounded assumptions and report them. Never infer accuracy, datum or units solely from a filename, EPSG code, pixel size or visually plausible appearance.

## Core concepts

- **DEM** is a sampled elevation surface. A bare-earth DTM and a surface model including canopy/buildings are not interchangeable. Source, acquisition date, vertical datum, interpolation, resolution, accuracy, artifacts and voids affect every derivative.
- **Horizontal georeferencing** has two parts: CRS and a pixel-to-world transform. In a typical north-up raster, columns increase east and rows increase downward; the y pixel scale is commonly negative. CRS metadata do not by themselves establish elevation units or datum.
- **Scale matters.** A cell size is not the same as the neighborhood support of a derivative. Terrain interpretation depends on source resolution, resampling, kernel/window, smoothing and map scale. State the actual analysis scale, not just output resolution.
- **First derivatives:** slope is gradient magnitude; aspect is downslope direction. Aspect is circular (0° and 360° coincide) and undefined on flats. **Second derivatives**, such as profile/plan curvature, characterize local changes in surface shape and are particularly sensitive to noise and implementation definitions.
- **Hillshade** simulates illumination from selected sun azimuth/altitude and is useful for visualization; it is not a measured illumination or an intrinsic terrain variable. Multiple illumination directions can reveal forms missed by a single light source.
- **Neighborhood metrics** (e.g. local relief, terrain position index/TPI) compare a cell with a specified surrounding neighborhood. Their meaning changes with neighborhood shape/size and edge handling; no universal window or classification threshold exists.
- **Hydrologic derivatives** depend on depression treatment, flat resolution, routing method, boundary/outlet handling and accumulation convention. They encode modeling assumptions, not observed flow.

## Terrain process decides the derivative and its geographic scale

**A terrain algorithm computes a property of a specified surface at a chosen scale; its output is not automatically a property of real slopes, drainage or landforms.** Identify the geographic phenomenon before choosing a DEM derivative or kernel. Flood routing, hillslope stability, landscape position, visibility and erosion can require different surface definitions, vertical accuracy, resolutions and forms of conditioning.

Establish whether input elevation is bare-earth, a canopy/building-inclusive surface or bathymetric, with horizontal/vertical datums, acquisition period, cell support and source uncertainty. Decide the natural feature size and process: a narrow gully can vanish at coarse resolution, a large valley cannot be inferred from a tiny TPI neighborhood, and a depression may represent a genuine wetland or closed basin rather than noise to be filled. A false vertical offset can appear as steep terrain near mosaic seams.

Derive **slope/aspect/curvature/TPI kernel size and method** from landform scale, terrain interpretation and measurement accuracy, not library defaults. Hillshade is a visualization of simulated illumination, not a scientific substitute for aspect or elevation. For runoff, select D8, MFD, breach/fill/preserve, cell area, outlet and boundary conditions to reflect the water-movement question and known local hydrology. Do not force a continuous stream network where real basins are internally drained.

**Decision record:** geomorphic/hydrological question, actual surface type, landform scale, source support and vertical units, selected derivative or routing model, conditioning/edge policy, expected physical behavior and uncertainty.

## Decision workflow

### 1. Translate the question into a product

Choose the simplest derivative that addresses the objective:

| Question | Candidate product | Important caveat |
|---|---|---|
| How steep is each location? | Slope, degrees or percent | Percent rise is 100 × rise/run; degrees are arctan(rise/run). Do not compare without units and algorithm. |
| Which direction does a hillslope face? | Aspect/azimuth | Mask flats/undefined values; check azimuth convention and north orientation. |
| Is the terrain locally convex/concave? | Profile, plan or other defined curvature | Name the exact definition/sign convention, kernel and units; “curvature” alone is ambiguous. |
| How should the surface be visually read? | Hillshade, optionally multi-directional | Specify illumination and vertical exaggeration; do not analyze display brightness as elevation. |
| Is a site locally high/low relative to its surroundings? | TPI or local relief | Specify neighborhood size, shape, statistic and edge policy; consider multi-scale results. |
| Where do modeled water and catchments go? | Flow direction, contributing area, streams/basins | Decide whether sinks are artifacts or real storage; name routing and conditioning method. |

Ask for the target scale or intended interpretation when it could materially alter the result. Otherwise select a defensible scale from the question and DEM support, and state it. If interpretations are threshold-based, provide sensitivity results rather than inventing a universal threshold.

### 2. Preflight the DEM (do not skip)

Inspect raster metadata and sample data before calculations. With Rasterio, check `src.crs`, `src.transform`, dimensions, `src.res`, `src.bounds`, `src.nodata`, `src.dtypes`, band tags/units and masks. Check whether georeferencing relies on affine transform, GCPs or another mechanism. Inspect metadata/provenance for horizontal and vertical units/datums, DEM type, source resolution, quality, void filling and acquisition.

Resolve these conditions explicitly:

- **Coordinate units and distortion:** For local derivatives prefer an appropriate projected CRS with known linear units, or apply defensible x/y scale factors. Geographic degrees are not constant ground distances; east-west scale varies with latitude. A projected CRS may still have scale distortion. Do not assume x and y ground lengths are identical for all locations or grid geometries.
- **Vertical/horizontal mismatch:** Elevation in feet with horizontal pixels in metres, for example, requires a correct conversion. Ensure scale factors describe elevation units relative to horizontal units. Do not assume current GDAL can infer units from poorly populated metadata.
- **Grid alignment/resampling:** If combining DEMs or vectors, align CRS, transform, pixel grid, resolution and extent intentionally. Reprojection changes sampled elevations; choose resampling suitable for continuous elevation and document it. Metadata editing is not reprojection.
- **NoData and edges:** Confirm nodata is a mask/value and not a real elevation (zero can be valid). Neighbourhood methods need support around each cell; voids and raster boundaries can create interpolated, missing or artificial derivatives. Choose whether to mask incomplete neighborhoods or interpolate, and avoid filling voids without justification.
- **Quality and surface meaning:** Look for spikes, striping, seams, pits, steps, vegetation/buildings and water artifacts. Keep the source DEM unchanged; create derived/intermediate copies with provenance.

If an important metadata item is missing, distinguish what can still be described from what cannot be responsibly quantified. For instance, visualization may be possible while metric slope is not defensible until units are resolved.

### 3. Select and calculate the derivative

Use documented, maintained geospatial tools (e.g. GDAL command line/Python bindings, Rasterio for raster I/O, and a version-appropriate terrain/hydrology library). Confirm installed versions and the exact API/options locally; “GDAL” and other library interfaces and defaults evolve. GDAL slope documentation offers Horn and Zevenbergen–Thorne gradient algorithms and degree/percent units. Do not treat one default as universally best: the GDAL documentation describes Zevenbergen–Thorne as more suited to smooth landscapes and Horn as performing better on rougher terrain. Test consequential choices on representative terrain.

Practical patterns:

```python
import rasterio

with rasterio.open("dem.tif") as src:
    z = src.read(1, masked=True)  # respect raster mask/nodata
    profile = src.profile.copy()
    print(src.crs, src.transform, src.res, src.bounds)
    print(src.nodata, src.dtypes, src.tags(1))
# Use profile when writing only if the output grid is unchanged.
```

For slope/aspect/hillshade, prefer a documented GDAL terrain operation when appropriate and pass units, x/y scale, gradient algorithm, edge/nodata policy and illumination options explicitly. Example command syntax varies by GDAL release; consult the installed command’s help. Do not silently rely on defaults for units or edge interpolation. For custom NumPy/SciPy gradients, derive x/y distances from the affine transform and account for row-down orientation; a naïve `np.gradient(z)` is in pixels, not map units, and assumes a simple grid. Rotated/sheared grids need a full coordinate-aware method, not just pixel-size scalars. Curvature likewise requires a clearly defined method rather than an arbitrary second difference.

Aspect is angular/circular: do not average degree values linearly around north. Use circular statistics (e.g. average sine/cosine components) when combining directions. Some tools emit a nodata sentinel such as -9999 for flat aspect; preserve it as masked/undefined, not as an azimuth. Check whether the tool uses compass azimuth (north=0°, east=90°) or mathematical/trigonometric angles.

For large rasters, process by blocks/windows with enough overlapping halo for the full neighborhood, then trim halo outputs to prevent seams. Ensure windows share a consistent transform and nodata policy. Prefer float output for derivatives; retain units, method and provenance in tags/sidecar metadata. Reopen every output after writing.

### 4. Decide hydrologic conditioning and routing

Apply this branch only for flow direction, contributing area, stream extraction or catchments. First inspect sinks/depressions and terrain/context. Some are DEM artifacts; some are real lakes, wetlands, karst basins or endorheic storage. Do not fill every depression by reflex. Choose among preserving sinks, explicit depression masks, filling, breaching or another documented conditioning method based on the hydrologic question and known outlets. Keep an unconditioned DEM and report what changed.

Name the flow method: D8/single-flow routes each cell to one neighbor; multiple-flow methods partition flow across downslope neighbors. They can produce different convergence patterns and channel networks. Check the selected tool’s version-specific default: for example, the cited GRASS 7.2 `r.watershed` manual documents MFD as its default and D8 via a flag, while other tools and versions may differ. State whether accumulation is number of contributing cells, specific area or another quantity; convert to area only with correct cell area. Declare flat-resolution, edge/outlet, NoData and stream-threshold choices. A channel threshold is scale-dependent and should be justified or tested for sensitivity.

For large extents, include sufficient upstream terrain beyond the area of interest before clipping results; clipping first can truncate contributing area and redirect edge flow. Force known outlets/breaches only with explicit evidence and record them.

### 5. Write spatially correct outputs

Preserve georeferencing deliberately. When output grid is unchanged, copy the input profile and update count, dtype, compression and nodata as appropriate. When grid changes, calculate new transform/dimensions/CRS intentionally rather than copying stale metadata. Respect masks and avoid encoding valid measurements as nodata. Store method, units, input identity, software version and key parameters in tags or a sidecar. For large rasters use tiled/compressed formats and windowed I/O when useful.

Illustrative write pattern (check driver and nodata/dtype compatibility for the data):

```python
profile.update(count=1, dtype="float32", nodata=-9999.0, compress="deflate")
# Replace masked pixels with the chosen nodata value before writing.
# Do not use this unchanged-grid profile after reprojection/resampling.
```

### Geographic terrain counterexamples

Inspect a true closed depression, a narrow channel, a steep break in slope, a DEM seam and an extensive flat when present. Evaluate whether the computed derivative or flow follows actual landforms and known drainage, or whether the feature appears because of void fill, vertical datum mismatch, arbitrary kernel size or source resolution. Compare plausible derivative scales and inspect affected geographic areas. If conditioning changes basin outlets or terrain shapes, report why those changes are scientifically justified; a raster passing numerical unit tests does not prove its hydrological interpretation.

## Verification: expected outcomes and failure checks

A successful tool exit is not proof of correctness. Use multiple checks appropriate to the product:

1. **Metadata invariants:** Reopen output; verify CRS, transform, bounds, resolution, dimensions, dtype, nodata/mask and units. Check grid alignment and that the output extent/shape are intended.
2. **Synthetic surfaces:** Test a constant flat raster (slope near zero, aspect undefined), a plane with known x/y gradient (slope and downslope azimuth analytically predictable), and a simple bowl/ridge for curvature/flow logic. Use compatible units and ignore/mask kernel borders. These tests catch scaling, sign, axis orientation and convention errors.
3. **Numerical sanity:** Slope in degrees should lie in [0,90] for ordinary terrain; percent rise is nonnegative and unbounded. Aspect should follow tool convention and be masked on flats. Inspect min/max, quantiles, NaN/inf, nodata count and spatial distribution—not only histograms. Curvature units/sign depend on definition, so do not impose generic ranges.
4. **Spatial inspection:** Display hillshade or derivatives over the DEM and imagery/reference features, inspect seams, boundaries, voids, flat zones, steep cliffs and known ridges/valleys. Check orientation by comparing obvious cardinal slopes. Inspect both numeric raster values and rendering stretch/color table.
5. **Hydrology checks:** Review depressions removed/retained, paths through flats, outlets, divides, known streams and basin boundaries. Accumulation should be consistent with its documented convention; compare selected cells or catchments with known controls. Large edge values may indicate a truncated input extent.
6. **Independent checks and sensitivity:** Compare representative cells to an independent implementation or hand calculation. Re-run material choices (kernel, scale/window, conditioning, D8/MFD, threshold) and map where conclusions change. Do not overstate agreement when both methods share the same source data or assumptions.

Expected outcome: a georeferenced derivative with explicit physical units, algorithm, support scale and nodata semantics; for hydrology, explicit conditioning and routing assumptions. If metadata or controls are unavailable, provide descriptive outputs with clear uncertainty rather than unsupported accuracy claims.

## Common errors to prevent

- Computing derivatives on longitude/latitude or mismatched z/x/y units without scale correction.
- Treating cell values, CRS, nodata or vertical datum inferred from filenames as known facts.
- Ignoring DEM type (surface vs bare earth), seams, interpolation, artifacts and source uncertainty.
- Assuming resampling creates new terrain detail, or resampling/alignment has no effect.
- Treating aspect as linear numeric values, or assigning a valid aspect to flats.
- Calling a colorized hillshade or display stretch a quantitative terrain measurement.
- Using an undocumented curvature/TPI definition, unspecified neighborhood or universal thresholds.
- Filling sinks indiscriminately, relying on an unexamined flow default, or comparing D8/MFD accumulation as equivalent.
- Clipping before routing, ignoring contributing area beyond the boundary, or confusing accumulation in cells with area.
- Copying raster metadata after changing grid, mishandling row-down arrays, losing masks/units, or using block windows without kernel overlap.
- Accepting plausible appearance, summary statistics or successful execution as validation.

## Reporting

For each output, state the source DEM and surface type if known; CRS and horizontal/vertical units/datum (or what is unknown); grid resolution; algorithm/software version; derivative units and convention; kernel/neighborhood and scale; resampling/nodata/edge policy; hydrologic conditioning/routing/outlet assumptions where relevant; validation performed; and material limitations. Report assumptions as assumptions, not facts. Do not claim accuracy without appropriate independent reference evidence.

## Evidence and checked status

This skill is grounded in the accepted official GDAL documentation for slope/aspect behavior and Rasterio documentation for raster georeferencing, plus the GRASS 7.2 `r.watershed` manual for that manual version’s flow options and accumulation convention. GRASS behavior is version-specific. A terrain-scale paper search returned a redirect rather than inspectable full text and is not used as evidence. No runnable helper has been provided; code fragments are illustrative patterns and need adaptation to the installed environment. No independent benchmark or external evaluation was available during this build.

## Decision rules and supporting evidence

### preflight_units_scale

When: Before any derivative calculation, when DEM horizontal and elevation units, CRS, nodata or edge coverage are not already explicitly validated.

Action: Inspect raster CRS, affine transform/resolution, band units, vertical datum metadata, nodata/mask and source quality. Use a suitable local projected metric CRS or account for geographic coordinate scale; convert elevation and horizontal distances to compatible units or pass correct x/y scale factors. Avoid interpolation across voids unless scientifically justified; document edge treatment.

Limits: A CRS declaration does not prove correct units or vertical datum; unit metadata may be absent or misleading. Degree-to-distance approximations vary spatially; reprojection/resampling changes the surface. GDAL defaults depend on version and recognized metadata.

Check: Record units and CRS in analysis metadata; verify transform/pixel size and masks, sample pixels against source and confirm no-data buffers; run a known planar surface with known unit conversion and ensure derivative matches its expected gradient.

Sources: [gdal raster slope — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_slope.html), [gdal raster slope — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_slope.html)

### choose_derivative_scale

When: When choosing slope/aspect/curvature, hillshade or a neighborhood-based terrain index to address a stated geomorphic or spatial question.

Action: Identify the real landform/hydrologic process, terrain feature size, source surface and vertical reliability before choosing any derivative or neighborhood scale. Use slope for meaningful gradient magnitude, aspect for downslope direction (undefined on flats), curvature for local shape, hillshade only for display, and TPI/neighborhood measures for process-relevant relative position. State algorithm, units, neighborhood/scale and conventions; choose Horn vs Zevenbergen-Thorne explicitly and verify implementation.

Limits: Derivatives depend on DEM resolution, noise, interpolation, projection and kernel; definitions differ across software. Hillshade is an illumination simulation, not a terrain property. No universally best window or threshold exists. Compare scales where interpretation is parameter-sensitive.

Check: Document method, support neighborhood and scale; test a planar ramp and flat patch for slope/aspect conventions, then compare a justified alternate kernel or scale and map areas of material change.

Sources: [gdal raster slope — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_slope.html), [gdaldem — GDAL documentation](https://gdal.org/gdaldem.html)

### hydrology_conditioning_routing

When: When generating flow direction, contributing area, channel networks or watershed boundaries from a DEM.

Action: First distinguish real internally drained basins from artifacts and decide if conditioning is needed; select fill, breach, preserve-sink, or explicit depression mask based on hydrologic context. Declare routing method (e.g. D8/SFD vs MFD), boundary/outlet treatment, and whether accumulation is cells or area. Do not silently fill all depressions.

Limits: Routing algorithms differ in treatment of flats, sinks, edge outlets, NoData and accumulation conventions. A conditioning choice can redirect large drainage areas. GRASS r.watershed version-specific default is MFD, unlike some tools that default D8; inspect tool documentation for installed version.

Check: Map depressions modified by conditioning; inspect flow paths across flats and at outlets, confirm accumulation is nonnegative/consistent with contributing cells or area, compare known streams/watersheds, and report changes among defensible conditioning/routing choices.

Sources: [GRASS GIS manual: r.watershed](https://grass.osgeo.org/grass72/manuals/r.watershed.html), [GRASS GIS manual: r.watershed](https://grass.osgeo.org/grass72/manuals/r.watershed.html)

### preserve_georeferencing_and_validation

When: When reading, transforming, processing or writing DEM or derivative rasters in Python.

Action: Use Rasterio/GDAL or a terrain library whose APIs match installed versions; keep arrays, CRS and affine transform as separate information. Preserve/explicitly update transform, CRS, nodata/mask, dimensions, resolution and band units when writing; use float outputs where needed and block/window processing for large rasters with adequate kernel halo.

Limits: Array row increases downward and north-up rasters commonly have negative y pixel size; simplistic north-up gradients can be wrong for rotated/sheared grids. Reprojection/resampling is not metadata editing and can smooth terrain. A successful write/run does not validate product.

Check: Reopen outputs and compare CRS, transform, bounds, resolution, shape, dtype, units and masks to intended values; inspect values and run analytical sanity checks using both a synthetic known surface and selected independent pixels/tool implementation.

Sources: [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/georeferencing.rst.txt), [Untitled](https://rasterio.readthedocs.io/en/stable/_sources/topics/georeferencing.rst.txt)

### validate_derivative

When: After producing terrain rasters before interpretation, publishing, or downstream analysis.

Action: Validate both metadata and numerical behavior with invariants and synthetic surfaces; inspect maps against elevation and known controls; test nodata edges, flats, anomalies and output range; use independent implementation or sample calculations when practical. Keep undefined aspect as masked rather than treating as a valid direction.

Limits: Visual inspection alone cannot detect unit mistakes or subtle bias; reference data may share source errors. Expected slope/aspect ranges depend on conventions and flags. Do not mistake hillshade brightness or colorized display values for underlying quantitative raster values.

Check: For derivatives, test flat DEM (slope near zero and aspect undefined), planar ramps with analytically predictable gradient and cardinal aspects, and hillslope orientation; compare selected values with an independent calculation, verify output masks/ranges and map boundary artifacts.

Sources: [gdaldem — GDAL documentation](https://gdal.org/gdaldem.html), [gdal raster slope — GDAL documentation](https://gdal.org/en/stable/programs/gdal_raster_slope.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance only: no passing executable helper checks; the independent check suite was not configured.
- The code examples are illustrative and not validated against a particular installed GDAL/Rasterio version or dataset.
- No independent benchmark, expert review, or unseen-task evaluation is available; accepted source passages establish documentation semantics but not complete scientific correctness.
- Hydrologic conditioning and routing require case-specific domain judgment; rules are not universal prescriptions.
