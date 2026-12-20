# Python terrain cartography

## Capability and scope

Use this skill to inspect georeferenced elevation data, choose terrain derivatives, create relief maps, and validate both the analysis and its cartographic presentation. Typical inputs are one-band DEM GeoTIFFs plus optional vector context; typical tools are Rasterio, NumPy, GDAL, Matplotlib and a GIS renderer. The objective may be descriptive visualization, measurement, or a publication map—these are not interchangeable. There is no assumed region, resolution, CRS, vertical datum, audience, output scale, or specific library version. Ask for consequential missing requirements when possible; otherwise state assumptions. Never infer elevation units or vertical datum from numeric ranges alone.

## Geographic decision contract: landforms before rendering

Treat the DEM as a **sampled representation of a physical surface**, not a neutral image. Before selecting slope, hillshade, aspect, contour intervals or a colormap, identify the landform or process the user needs to understand: terrain shape, directional exposure, steepness, drainage-relevant gradients, or elevation relative to a stated reference. Specify whether the source represents bare earth, vegetation/buildings, bathymetry or another surface; when, at what spatial support, with which vertical datum and positional accuracy it was measured.

**Choose parameters from the geography:** select a derivative neighborhood that resolves the landform scale of interest without claiming smaller features than the DEM supports; distinguish a display illumination direction from real sunlight or a physical process; justify vertical exaggeration as communication only, not a correction of measurement. Check whether slope units are physically coherent given horizontal/vertical units, resolution and projection distortion. A fine output pixel size cannot restore a landform absent from coarse elevation observations.

For suspicious ridges, pits, stripes or sharp edges, test competing explanations—true terrain, drainage alteration, vertical datum boundary, different acquisition methods, resampling, void filling or tile seams—using the original elevation values, source metadata and neighboring terrain. Do **not** repair an apparent landform by arbitrary smoothing or changing the light angle until the cause is understood.

**Evidence required:** target geomorphic interpretation, geographic extent and DEM support, chosen derivative and scale, CRS/vertical units, plausible artifacts investigated, and conclusions allowed by the available elevation quality. A successful render is not proof of topographic accuracy.

## Terrain concepts and method selection

- **Elevation** is sampled surface height, not automatically bare-earth terrain. Check whether the source is a DTM/DEM/DSM and identify its provenance, units, vertical datum, resolution, interpolation and coverage.
- **Slope** measures local gradient. Express as degrees or percent rise (they are not the same); use it for steepness analysis or an auxiliary visual layer. Its estimate changes with pixel size, smoothing, gradient algorithm and horizontal/vertical scaling.
- **Aspect** is the direction of downslope steepest descent, conventionally circular in degrees; flat cells have no defined direction. Use circular color ramps or direction bins, not a linear ramp where 0° and 360° appear far apart. Confirm whether a tool reports compass azimuth (north=0°, east=90°) or mathematical angle.
- **Hillshade** simulates illumination from a chosen light and communicates landform. It is a visual encoding, not an elevation measurement. A single light can hide slopes facing away from illumination; multidirectional or combined illumination can make relief more uniformly legible, but reduces a single intuitive light direction. Use hillshade to inspect artifacts as well as to render terrain.
- **Hypsometric tint** colors elevation. A restrained tint under translucent shading often communicates both elevation zones and local form. Select a ramp appropriate to context and audience; avoid implying universal elevation classes or color meanings.
- **Curvature, ruggedness, openness, geomorphons and multiscale relief** can answer specialized landform questions, but depend on neighborhood scale and algorithm. Do not add them by default: define the geomorphic question and scale first, then disclose method and parameters.

Use slope/aspect/other metrics when the user asks about those quantities; use shaded relief for shape perception; combine elevation tint and shading when both elevation and form matter. Contours can add a quantitative elevation reference but depend on interval and scale. For a quick exploratory map, a hillshade is often useful; it is not a substitute for validating DEM quality or derivative units.

## Decision workflow

### 1. Inspect inputs before processing

Read the Rasterio profile and inspect CRS, units, affine transform, dimensions, resolution, band count/type, nodata, dataset mask, bounds, representative pixel values, tags and provenance. Check whether the raster is north-up; rotated/sheared grids need careful handling. Validate that elevation units and horizontal units are compatible. Geographic-degree pixels are not uniform ground distances; for measurements or derivatives, reproject to a suitable local projected CRS or use a method that correctly accounts for spatially varying scale. Inspect pixel size at the study location, not just CRS name. Compare overlay CRS/bounds and align grids before cellwise operations.

Keep known facts separate from assumptions. If vertical units, datum, or surface type are unknown, you may still make a clearly labelled descriptive relief visualization, but do not claim accurate slope, vertical comparison, or datum-specific elevations. Do not silently “fix” apparent nodata, spikes, or seams.

### 2. Match derivative and settings to purpose

First identify the landform scale, physical quantity, source DEM resolution and intended geographic inference; then select the gradient/derivative algorithm, neighborhood scale, illumination and resampling method to preserve those phenomena. Record the geographic rationale, software and parameters. Ensure elevation and horizontal distances use compatible units; use x/y scale factors if they differ. Vertical exaggeration is a cartographic choice, not a correction for unknown units. Test it conservatively against the unexaggerated result. For multiscale products, prepare resolution-appropriate terrain rather than expecting one derivative to work equally at every zoom.

For a single illumination, choose a direction that reveals the important landforms and avoid relying on an inherited default without review. Northwestern illumination is a convention, not a physical truth; terrain with strong directional structure can appear inverted or biased under one azimuth. Compare a second azimuth or multidirectional shading if interpretation depends on slopes facing different directions. Gradient algorithms such as Horn and Zevenbergen–Thorne may produce different local detail; investigate alternatives where that changes the result.

GDAL example (GDAL 3.11+ command family; check installed version and `gdal raster hillshade --help`):

```bash
gdal raster hillshade dem.tif shade.tif \
  --azimuth 315 --altitude 45 --gradient-alg Horn \
  --variant multidirectional
```

This is only a starting point. If vertical/horizontal units differ, supply correct x/y scales or z-factor according to the installed GDAL version and CRS; do not copy arbitrary factors. GDAL's hillshade output is 8-bit and its nodata/edge behavior is configurable; inspect it, especially at boundaries and around voids. Tool behavior and command syntax vary across GDAL releases.

### 3. Implement with explicit georeferencing and masks

A safe Rasterio reading pattern:

```python
import rasterio

with rasterio.open("dem.tif") as src:
    print(src.profile)       # dimensions, bands, dtype, CRS, transform, etc.
    print(src.bounds, src.res, src.nodata, src.mask_flag_enums)
    z = src.read(1, masked=True)
    transform, crs = src.transform, src.crs
```

In GDAL valid-data masks, nonzero (often 255) means valid; in a NumPy masked array, `True` in `.mask` means invalid. Do not reverse these senses accidentally. Derivatives require neighborhood values, so an edge or nodata buffer can be expected; decide whether to keep a masked border, use the tool's documented interpolation behavior, or process a buffered crop then trim the buffer. Never replace nodata with zero before gradients: that creates false cliffs.

Prefer established GDAL terrain algorithms for production derivatives rather than ad hoc array formulas unless you have specified and tested the exact algorithm, units, edge handling and masks. For large rasters, process windows with a neighborhood halo and trim the halo from each result; processing tiles without halos creates seams. Preserve a common grid for cellwise combination. Resample continuous elevations with a suitable continuous method and categorical classes with nearest neighbor; resampling alters terrain and should be documented.

When writing a derived GeoTIFF, copy the source profile only as a starting point. Deliberately set output dtype, count, nodata/mask, compression and any tags; preserve or intentionally change CRS, transform, dimensions and resolution. A float slope/aspect output should not inherit an 8-bit DEM dtype. A hillshade's valid range and nodata encoding need to be represented correctly.

### 4. Compose and communicate the map

Use a terrain-tint layer plus restrained hillshade when elevation and form both matter. Adjust shading opacity/contrast to preserve color variation; do not let a dark shadow layer erase thematic overlays. Keep other layers simplified and subordinate. Use hillshade-only for form-focused maps where elevation values are not being read from shade. If aspect is shown, use a cyclic palette and clearly explain its direction convention; mask flat cells or label how they are treated. Use an elevation legend tied to actual values/classes, not the hillshade grayscale as a height legend.

Design at the intended display/print scale. Inspect the final rasterized export, not only an interactive zoomed view. Consider CRS/extent, projection suitability, scale bar, north/orientation indication, readable labels, title, data source/date, derivative settings and uncertainty notes. Do not add a scale bar or north arrow mechanically where it would be misleading or unnecessary; include information needed to interpret the map.

## Python display sketch

This sketch is deliberately limited to a quick view; it does not compute a derivative, validate vertical units, or produce a finished map. `extent` from Rasterio is appropriate for an axis-aligned north-up raster; use a proper reprojection/rendering workflow for rotated grids or mixed-CRS layers.

```python
import matplotlib.pyplot as plt
import rasterio

with rasterio.open("dem.tif") as src:
    z = src.read(1, masked=True)
    extent = (src.bounds.left, src.bounds.right,
              src.bounds.bottom, src.bounds.top)

fig, ax = plt.subplots(figsize=(9, 7))
ax.imshow(z, extent=extent, origin="upper", cmap="terrain")
ax.set_aspect("equal")
ax.set_title("Elevation (units and source should be stated)")
plt.show()
```

For production plots, determine robust display limits from valid data rather than blindly using extrema if outliers dominate, but do not clip away meaningful extremes without disclosure. Use a separate, explicit scale for each quantitative layer. Matplotlib array plotting does not automatically reproject vector context; transform all layers into a suitable map CRS before overlay.

## Common failure modes

- **Degrees treated as metres / feet treated as metres:** wrong slopes, exaggerated or flattened shading. Verify coordinate and elevation units; set scales explicitly.
- **Nodata turned into zeros:** cliff-like borders and spikes. Preserve a mask through every operation; inspect output nodata.
- **Wrong aspect palette or convention:** directions reversed, wraparound discontinuity, or flats assigned an invented direction. Confirm tool convention; use cyclic encoding and mask/label flats.
- **Single hillshade interpreted as landform truth:** facing slopes vanish or appear inverted. Compare lighting directions or use multi-illumination; describe it as simulated illumination.
- **Automatic stretch hides relief or exaggerates noise:** inspect valid-value distributions, use robust but justified display limits, and compare the raw elevation and shaded layers.
- **Mismatched grids or CRS on overlay:** spatial shift, wrong extent, or resampling seams. Reproject/align intentionally and check control points/bounds.
- **Blind profile copying:** truncated floating derivatives, incorrect nodata, wrong band count. Set output metadata for the product, then reopen and verify.
- **Unbuffered tile processing:** derivative seams at tile boundaries. Use halos sized for the neighborhood and trim consistently.
- **Assuming smoothness means accuracy:** source smoothing, interpolation, vegetation/buildings or sensor artifacts may dominate. Consult provenance and compare reference sources.

### Geographic interpretation and artifact diagnosis

Inspect prominent landforms against the original DEM, known physical context or independent terrain evidence when available. Compare steep and flat regions, boundaries and terrain where directional shading may hide slopes. Check whether a changed azimuth, neighborhood radius or resampling method alters only appearance or also a claimed topographic measurement. If a pattern follows raster tile seams or data voids, investigate acquisition and edge processing before describing it as a geomorphic boundary. Explicitly label unsupported features, vertical reference uncertainty, and derivatives whose resolution is inadequate for the process being discussed.

## Verification and expected outcomes

A successful descriptive map should show coherent terrain at intended scale, preserve valid-data boundaries, have no unexplained shifts/seams, and make relief readable without obscuring context. A correct analytical derivative must additionally have justified units, spatial scale, algorithm, nodata policy and interpretation.

1. **Input audit:** record profile, CRS/units, transform/resolution, mask/nodata, provenance and elevation metadata. Verify layer alignment and inspect a raw DEM hillshade for pits, spikes, striping, void fill and seams.
2. **Numerical sanity:** inspect valid-cell count, min/max and distribution, units, dtype and nodata. Slope should be nonnegative and within its stated convention; percent slope is not degrees. Aspect should follow its stated convention, wrap circularly, and be undefined on flats unless the tool explicitly maps flats to zero. Check flat and known-gradient synthetic surfaces when feasible.
3. **Spatial integrity:** reopen every output and compare shape, bounds, CRS, transform, resolution, mask/nodata and pixel placement against the intended grid. Verify any reprojection/resampling and inspect boundaries.
4. **Cartographic review:** render at delivery size and inspect color/contrast, directional bias, artifacts, overlay hierarchy, label legibility, legend meaning and attribution. Compare a second hillshade/gradient setting when the result is sensitive to it.
5. **Independent check:** where the result matters quantitatively, compare a cropped test region against a second implementation or known reference and explain differences in algorithms/scales. Agreement is a diagnostic, not proof of accuracy.

Report actual parameters, data source and remaining limits. Do not claim visual inspection proves vertical accuracy; do not discard descriptive results solely because ancillary metadata is missing, if the uncertainty is explicitly bounded.

## Evidence and validation status

This guidance is grounded in the linked official Rasterio 1.4.4 and GDAL documentation passages recorded with the skill's evidence rules. The documented mask polarity, required dataset profile fields, hillshade unit/edge behavior, and aspect convention are version-specific enough to check against the installed versions. General cartographic advice is presented as context-dependent practice, not as a universal parameter prescription. No helper code or derivative has been independently validated in this build; code excerpts are labelled sketches and should be adapted and tested on the user's files.

## Decision rules and supporting evidence

### inspect_dem_metadata_and_masks

When: Before deriving terrain or combining the DEM with other layers, especially when metadata provenance or validity is unclear.

Action: Inspect CRS and coordinate units, affine transform and pixel spacing, dimensions, band/dtype, nodata and dataset mask, elevation units/vertical datum and source/resolution; compare bounds and CRS with overlays. Treat missing metadata as unknown, not a guessed unit or datum.

Limits: A valid-looking CRS or pixel range does not establish vertical units or datum. If elevation units or geographic-coordinate scale are unknown, retain descriptive visualization only with an explicit caveat; do not claim physical slope or vertical accuracy.

Check: Check Rasterio profile, CRS, transform, bounds, nodata, read_masks() and representative elevations; confirm mask polarity and layer alignment. Record which metadata came from the file versus accompanying provenance.

Sources: [https://rasterio.readthedocs.io/en/stable/topics/masks.html](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [https://rasterio.readthedocs.io/en/stable/topics/profiles.html](https://rasterio.readthedocs.io/en/stable/topics/profiles.html)

### choose_derivative_by_question

When: When deciding whether to compute slope/aspect/hillshade or use elevation-only depiction.

Action: First define whether the geographic question concerns steepness, drainage/exposure orientation, landform shape, or relative height and at what landform scale. Use slope for measured steepness and aspect for downslope direction (circular symbolization); use hillshade to communicate form, not as an elevation measurement. Confirm the DEM is an appropriate surface and its resolution can resolve the target feature before choosing derivative settings. For slope and illumination, harmonize horizontal and vertical units and choose a projected or otherwise appropriately scaled grid. Pick and document a gradient algorithm; test alternatives if local form/detail changes materially.

Limits: Derivative outputs depend on DEM resolution, interpolation, algorithm, units, scale and nodata neighborhoods. Aspect is undefined on flats and its angular convention varies. Avoid treating a relief image or heavily exaggerated shading as quantitative.

Check: Inspect derivative units and ranges; validate aspect convention with a simple inclined plane facing known directions; verify a planar DEM gives near-constant slope and expected illumination; compare map output for relevant algorithms if choice is consequential.

Sources: [gdal raster hillshade — GDAL documentation](https://gdal.org/en/latest/programs/gdal_raster_hillshade.html), [https://gdal.org/en/latest/programs/gdal_raster_aspect.html](https://gdal.org/en/latest/programs/gdal_raster_aspect.html)

### render_for_readability_without_false_authority

When: When making a relief map for print, screen, or exploratory analysis.

Action: Treat hillshade as one visual layer, not ground truth. Compare one directional illumination (clear directional form, but directional bias) with multi-directional/composite shading when detail in opposing slopes matters; test light direction, altitude, restrained vertical exaggeration, and blend with a hypsometric tint. Choose a color ramp and contrast stretch appropriate to terrain and audience; add contextual features only when legible at intended map scale.

Limits: No universal lighting, stretch, exaggeration, or blend mode suits all terrain. Multidirectional shading can reduce illumination bias but may reduce directional cues. Do not infer absolute elevation from brightness; do not let shade bury thematic overlays or imply precision absent from the DEM.

Check: Inspect final export at intended pixel dimensions and print scale; confirm relief remains plausible under a second illumination, meaningful variation is visible on shadowed slopes, nodata is transparent/intentional, overlay hierarchy is clear, and legend/scale/CRS/provenance match the intended claims.

Sources: [gdal raster hillshade — GDAL documentation](https://gdal.org/en/latest/programs/gdal_raster_hillshade.html), [gdal raster hillshade — GDAL documentation](https://gdal.org/en/latest/programs/gdal_raster_hillshade.html)

### preserve_grid_and_mask_semantics

When: When preparing raster inputs, deriving products, warping/resampling, or writing output rasters.

Action: Use Rasterio masked reads or an explicit validity mask; remember NumPy masked-array True means invalid, while GDAL valid-data masks use nonzero for valid. Preserve or deliberately update CRS, affine transform, width/height, dtype and band count through profile-based output; write nodata/mask and units explicitly. Resample elevation with a suitable continuous method and categorical products with nearest neighbor; align grids before cellwise operations.

Limits: Copying a profile blindly can preserve unsuitable dtype, nodata, compression or band count for a derivative. Resampling changes surface detail; any warp changes sampled values. Large rasters may require windowed processing, and neighborhood filters require halos at window boundaries.

Check: Reopen every written raster; compare shape, bounds, CRS, transform, resolution, nodata/mask and dtype with the intended grid. Check valid data fraction, min/max and sample values; verify alignment against source and overlays, and test a small synthetic or cropped case before scaling up.

Sources: [https://rasterio.readthedocs.io/en/stable/topics/masks.html](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [https://rasterio.readthedocs.io/en/stable/topics/profiles.html](https://rasterio.readthedocs.io/en/stable/topics/profiles.html)

### diagnose_dem_limits_and_edges

When: When source quality is uncertain, results show seams/artifacts, or requested interpretation exceeds available metadata and resolution.

Action: Inspect DEM provenance, resolution, acquisition method, voids, spikes, seams, striping, smoothing and edge effects. Use hillshade as an effective artifact detector as well as a visualization; compare suspect features with source data or independent layers. State limitations and separate robust relative landform depiction from uncertain quantitative slope/elevation claims.

Limits: Visual inspection cannot establish vertical accuracy or datum. Nodata interpolation and edge handling can generate synthetic-looking values; avoid inventing or hiding them. Unknown provenance does not automatically invalidate basic descriptive visualization, but it limits precision claims.

Check: Review raw DEM and derivatives with consistent scale; map nodata and seam boundaries, inspect profiles/cross sections through anomalies, compare independent elevation/reference sources if available, and report unresolved issues and data lineage.

Sources: [gdal raster hillshade — GDAL documentation](https://gdal.org/en/latest/programs/gdal_raster_hillshade.html), [https://gdal.org/en/latest/programs/gdal_raster_aspect.html](https://gdal.org/en/latest/programs/gdal_raster_aspect.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional: no runnable helper or executable/self-authored check suite is included; no independently supplied check suite was configured.
- Sources are official documentation passages relevant to Rasterio metadata/masks and GDAL hillshade/aspect behavior, but the broader cartographic guidance has not undergone external expert review.
- No tests on actual DEMs, GIS software environments, or user-specific CRS/vertical datum assumptions were possible; commands and defaults must be checked against installed versions.
- No independent benchmark or skill-versus-baseline evaluation was run; publication is not evidence of universal correctness.
