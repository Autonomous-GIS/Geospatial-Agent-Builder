---
name: terrain-cartography
description: Create, analyze, style, and validate terrain maps and terrain-derived rasters with Python GIS tools.
---

# Terrain Cartography with Python GIS

## Purpose

Use this skill to guide a Python-based GIS agent in creating reliable, readable terrain maps and terrain-derived data products. It covers DEM inspection, terrain analysis, cartographic design, implementation choices, common failure modes, and result verification.

Terrain cartography is not just shading a DEM. A sound result depends on the elevation data’s units and resolution, its coordinate reference system (CRS), the terrain-analysis method, the intended map scale, and how the output is checked.

## When to use this skill

Apply this skill when asked to:

- Make a terrain or relief map from a DEM.
- Calculate slope, aspect, hillshade, contours, or other terrain derivatives.
- Combine elevation tinting and shaded relief.
- Prepare elevation products for print, web maps, or further GIS analysis.
- Diagnose terrain outputs that look implausible, noisy, distorted, or incorrectly oriented.

## Core principles

1. **Inspect the DEM before analyzing or styling it.** Check CRS, pixel size, elevation units, nodata, coverage, and data source.
2. **Use a suitable projected CRS for terrain derivatives.** Calculations that depend on horizontal distances should not use angular degrees as though they were linear units.
3. **Make horizontal and vertical units consistent.** A DEM in feet with a horizontal CRS in meters, or vice versa, requires conversion or a correct vertical scale factor.
4. **Separate analysis from display.** A hillshade is a visualization, not an elevation model or an elevation correction.
5. **Match detail to scale.** Fine contours, high-frequency shading, and dense labels may be inappropriate at small map scales.
6. **Preserve provenance.** Record source data, processing parameters, software, and output CRS.
7. **Verify outputs quantitatively and visually.** A plausible-looking map can still have incorrect units, orientation, or nodata handling.

## Useful Python tools

Common choices include:

- **Raster I/O and metadata:** `rasterio`
- **CRS and coordinate operations:** `pyproj`
- **Array analysis:** `numpy`, `scipy`
- **Vector data:** `geopandas`, `shapely`
- **Plotting:** `matplotlib`
- **Terrain processing:** GDAL utilities, WhiteboxTools, `xdem`, or comparable maintained tools
- **Web map context:** `contextily` or a tile service, used only when its CRS, terms, and visual role are appropriate

Do not assume that every package is installed. Check the environment and use the most reliable available tool for the requested operation.

## Workflow

### 1. Clarify the product

Before processing, establish:

- Intended use: analysis, printed map, web map, or presentation graphic.
- Area of interest and required coverage.
- Target map scale or output dimensions.
- Required terrain variables and units.
- Preferred output formats: GeoTIFF, vector contours, PDF, PNG, or others.
- Whether the result must be reproducible or conform to an existing map style.

If details are unspecified, state reasonable assumptions and avoid presenting them as facts.

### 2. Inspect the elevation data

Record at least:

- CRS and whether it is geographic or projected.
- Raster dimensions, pixel size, and affine transform.
- Horizontal coordinate units.
- Elevation units, if known.
- Nodata value and valid-data footprint.
- Elevation range and whether values look plausible.
- Data source, resolution, date, and known processing history.

A quick inspection:

```python
import rasterio
import numpy as np

path = "dem.tif"

with rasterio.open(path) as src:
    print("CRS:", src.crs)
    print("Size:", src.width, src.height)
    print("Transform:", src.transform)
    print("Resolution:", src.res)
    print("Nodata:", src.nodata)
    print("Bounds:", src.bounds)

    dem = src.read(1, masked=True).astype("float32")
    values = dem.compressed()
    if values.size:
        print("Valid range:", float(values.min()), float(values.max()))
        print("Valid pixel count:", int(values.size))
```

Treat a suspiciously large or small elevation range as a prompt to inspect units, offsets, scale factors, and nodata—not as proof of bad data.

### 3. Choose a processing CRS

For slope, aspect, hillshade, and distance-based analysis, use a projected CRS appropriate to the area and use case. Select a projection that limits distortion over the analysis area. For large or multi-zone areas, assess whether one projected CRS is suitable.

Before reprojecting:

- Choose a target resolution that does not imply unsupported detail.
- Use an interpolation method appropriate to the data. Bilinear or cubic resampling is common for continuous elevation; nearest neighbor is generally for categorical data.
- Avoid repeated reprojection, which degrades the raster.
- Preserve an adequate margin around the area of interest for neighborhood-based calculations such as hillshade.

Resampling changes cell values. It does not create real terrain detail.

### 4. Choose suitable terrain methods

#### Hillshade

**Use when:** communicating landform shape through directional illumination.

**Choose parameters based on:** the desired visual effect, map orientation, terrain, and map scale. A common starting point is an illumination altitude around 30–45 degrees, but this is not a universal standard.

**Limitations:** a single illumination direction can hide slopes facing away from the light and exaggerate some landforms. It does not represent actual solar illumination unless time, location, and atmospheric conditions are intentionally modeled.

Consider multidirectional or other blended relief for general-purpose maps where one direction creates strong dark or flat areas.

#### Slope

**Use when:** showing steepness or supporting terrain analysis.

Slope is commonly expressed in degrees or percent. Percent slope is `100 × rise / run`; it is not interchangeable with degrees.

#### Aspect

**Use when:** analyzing or communicating the downslope direction.

Aspect conventions vary among tools. Confirm whether the tool reports downslope azimuth, whether azimuth is clockwise from north, and how flat cells are represented. Flat terrain has no meaningful aspect.

#### Contours

**Use when:** readers need elevation values, terrain structure, or a line-based terrain representation.

Select contour intervals based on terrain, map scale, data resolution, and intended use. Avoid implying a level of vertical accuracy unsupported by the source DEM. Label index contours selectively and keep labels legible.

#### Elevation tint

**Use when:** communicating elevation zones or adding geographic context to shaded relief.

Choose an ordered, perceptually clear palette with meaningful treatment of lowlands and high elevations. Avoid rainbow ramps unless there is a strong, explicit reason; abrupt hue changes can imply false boundaries.

#### Curvature and other derivatives

**Use when:** a specific analysis calls for them, such as examining terrain convexity or concavity. These products can be sensitive to resolution, interpolation, and neighborhood size. Document the method and scale; do not present curvature as a simple, scale-independent property.

## Implementation guidance

### Unit-aware derivatives for a north-up DEM

The example below calculates slope, downslope aspect, and a directional hillshade using NumPy. It is intended as a transparent, educational implementation for **north-up rasters with unrotated pixels**. For production work, compare with an established terrain-processing tool and use its documented edge and nodata behavior.

Assumptions:

- The raster CRS is projected.
- The raster axes use consistent linear units.
- The DEM elevation unit is known.
- The affine transform has no rotation or shear.
- The raster is large enough for a local gradient calculation.
- Nodata is represented by the raster mask or nodata metadata.

Convert `vertical_to_m` using the elevation source’s documented units: `1.0` for meters, `0.3048` for international feet, for example. Do not guess this value.

```python
import numpy as np
import rasterio
from pyproj import CRS

def terrain_derivatives(
    dem_path,
    vertical_to_m=1.0,
    sun_azimuth_deg=315.0,
    sun_altitude_deg=45.0,
):
    """
    Return slope (degrees), downslope aspect (azimuth clockwise from north),
    and directional hillshade (0–1) for a north-up projected raster.

    NaN values mark cells where a derivative could not be computed.
    """
    with rasterio.open(dem_path) as src:
        if src.crs is None:
            raise ValueError("DEM has no CRS; establish its CRS before analysis.")

        crs = CRS.from_user_input(src.crs)
        if not crs.is_projected:
            raise ValueError(
                "Use a suitable projected CRS before calculating terrain derivatives."
            )

        transform = src.transform
        if not np.isclose(transform.b, 0.0) or not np.isclose(transform.d, 0.0):
            raise ValueError(
                "This example requires a north-up, unrotated raster. "
                "Use a tool that handles the full affine transform or warp "
                "to a suitable north-up grid."
            )

        # Convert horizontal CRS units to meters using the first projected axis.
        axes = crs.axis_info
        if not axes or axes[0].unit_conversion_factor is None:
            raise ValueError("Could not determine projected CRS unit conversion.")
        horizontal_to_m = axes[0].unit_conversion_factor

        dx_m = abs(transform.a) * horizontal_to_m
        dy_m = abs(transform.e) * horizontal_to_m
        if dx_m <= 0 or dy_m <= 0:
            raise ValueError("Invalid raster pixel dimensions.")

        z = src.read(1, masked=True).astype("float64").filled(np.nan)
        z *= vertical_to_m

    # For a north-up raster, rows increase southward. Convert row derivative
    # into derivative toward north by negating it.
    dz_drow, dz_dcol = np.gradient(z)
    dz_d_east = dz_dcol / dx_m
    dz_d_north = -dz_drow / dy_m

    slope_rad = np.arctan(np.hypot(dz_d_east, dz_d_north))
    slope_deg = np.degrees(slope_rad)

    # Downslope vector is the negative elevation gradient.
    # Aspect is azimuth clockwise from north, in [0, 360).
    aspect_deg = (
        np.degrees(np.arctan2(-dz_d_east, -dz_d_north)) + 360.0
    ) % 360.0
    aspect_deg = np.where(slope_rad == 0, np.nan, aspect_deg)

    az = np.deg2rad(sun_azimuth_deg)
    alt = np.deg2rad(sun_altitude_deg)

    # Unit surface normal proportional to (-dz/dx, -dz/dy, 1).
    norm = np.sqrt(dz_d_east**2 + dz_d_north**2 + 1.0)
    nx = -dz_d_east / norm
    ny = -dz_d_north / norm
    nz = 1.0 / norm

    # Sun azimuth is clockwise from north; altitude is above the horizon.
    sx = np.cos(alt) * np.sin(az)
    sy = np.cos(alt) * np.cos(az)
    sz = np.sin(alt)

    hillshade = np.clip(nx * sx + ny * sy + nz * sz, 0.0, 1.0)

    invalid = ~np.isfinite(z)
    for arr in (slope_deg, aspect_deg, hillshade):
        arr[invalid] = np.nan

    return slope_deg, aspect_deg, hillshade
```

**Important limitations of this example:**

- A masked or nodata cell can affect nearby gradient calculations. Inspect and, where needed, buffer or mask the affected neighborhood.
- The simple gradient is not identical to all GIS software’s slope or hillshade algorithms.
- Some software uses different edge handling, aspect conventions, or illumination scaling.
- For rotated grids, large regions, or strict compatibility requirements, use a mature terrain-processing implementation that correctly handles the grid geometry.

### Write a derived raster safely

Preserve the input transform and CRS, and assign a nodata value that cannot be confused with a valid output value.

```python
def write_float_geotiff(reference_path, output_path, array, units=None):
    nodata = -9999.0

    with rasterio.open(reference_path) as src:
        profile = src.profile.copy()

    profile.update(
        driver="GTiff",
        count=1,
        dtype="float32",
        nodata=nodata,
        compress="deflate",
        predictor=3,
    )

    out = np.asarray(array, dtype="float32")
    out = np.where(np.isfinite(out), out, nodata)

    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(out, 1)
        if units:
            dst.set_band_description(1, units)
            dst.update_tags(1, units=units)
```

Write meaningful metadata, including the variable, units, method, parameters, source DEM, processing CRS, and software version where practical. Do not assume that a GeoTIFF’s numeric values or units will be self-evident to its next user.

### Use established processing tools when appropriate

Prefer GDAL, WhiteboxTools, `xdem`, or another documented implementation when:

- Reproducibility with a known GIS workflow is required.
- The raster has rotation, complicated nodata boundaries, or very large dimensions.
- The derivative method must match an established standard or prior product.
- You need terrain methods beyond the transparent example above.
- Processing performance or memory use is important.

Check each tool’s documentation for parameters, output units, nodata behavior, and conventions. Tool defaults are not universal definitions.

## Cartographic design guidance

### Relief and color

- Use hillshade to clarify form, not to encode elevation.
- Combine elevation tint with hillshade using controlled contrast. Excessive shading can overwhelm the color ramp or make lowlands appear black.
- Consider multidirectional shading where a single light direction obscures important landforms.
- Do not interpret brighter or darker hillshade pixels as higher or lower elevation.
- Keep shading subtle enough that boundaries, labels, and thematic overlays remain visible.

### Contours and labels

- Choose interval and line weight for the final scale and output size.
- Use index contours to support quick reading, with lighter intermediate contours where needed.
- Avoid placing contour labels over dense relief, important symbols, or other labels.
- Verify that contour generation uses the intended vertical interval and elevation units.
- Apply clipping and masking thoughtfully; abrupt contour endings at the map frame may need a neatline or explanatory treatment.

### Context and layout

Use hydrography, boundaries, roads, settlements, or place labels only when they support the map’s purpose. Keep reference features visually subordinate to the terrain when relief is the main subject.

For print products, check final-size readability, color reproduction, line weights, and export resolution. For web products, check rendering at intended zoom levels, tile boundaries, and performance.

## Common errors and how to avoid them

| Error | Likely effect | Prevention |
|---|---|---|
| Calculating terrain derivatives in longitude/latitude degrees | Incorrect distances and distorted slopes | Reproject to a suitable projected CRS or use a method that correctly handles geographic grids |
| Ignoring vertical units or elevation scale factors | Slopes, aspect shading, and relief appear too steep or too flat | Confirm source units and convert elevations and horizontal distances consistently |
| Applying a feet-to-meters conversion without evidence | Systematic, plausible-looking but wrong results | Verify units from metadata or provider documentation |
| Assuming one aspect convention | Directions are rotated, reversed, or interpreted incorrectly | Verify whether aspect is downslope or upslope and how azimuth is measured |
| Treating flat-cell aspect as a real direction | Noisy or arbitrary aspect values on flat terrain | Mask or specially encode flat cells |
| Using a single hillshade as analytical elevation information | Directional bias and false interpretation | Label it as shaded relief; retain the DEM for elevation analysis |
| Ignoring nodata edges | Halos, streaks, or spurious gradients | Process with a buffer, preserve masks, and inspect boundaries |
| Reprojecting repeatedly | Blurring and altered terrain | Choose a final grid once and minimize resampling |
| Using a contour interval finer than the data supports | False precision and clutter | Consider DEM resolution, vertical accuracy, map scale, and purpose |
| Resampling to a finer grid and claiming added detail | Misleading appearance of precision | State the source resolution and avoid implying new information |
| Cropping before neighborhood analysis | Edge artifacts near the area boundary | Process a buffered extent, then crop the derived result |
| Using excessive hillshade contrast | Dark pits, lost valleys, and obscured context | Adjust blend and contrast at final display size |
| Omitting provenance and parameters | Results cannot be reproduced or interpreted | Add metadata and a concise processing record |

## Expected outcomes

A well-executed terrain-cartography task should produce:

- An inspectable source-data record and explicit processing assumptions.
- Terrain derivatives whose units, conventions, and CRS are known.
- A map in which landforms are legible without implying unsupported precision.
- Outputs with valid CRS, transform, nodata, and descriptive metadata.
- A reproducible account of tools, parameters, and any resampling.

A map that looks attractive is not, by itself, evidence that its analysis is correct.

## Verification checklist

### Data and metadata checks

- [ ] Source DEM CRS, horizontal units, vertical units, nodata, and resolution are known or explicitly marked unknown.
- [ ] The processing CRS is suitable for the area and analysis.
- [ ] Output CRS, transform, dimensions, and nodata are correct.
- [ ] Output units and method are documented.
- [ ] The valid-data footprint and expected coverage are preserved.

### Numerical checks

- [ ] Elevation statistics are plausible for the location and source.
- [ ] Slope is finite over valid terrain and lies within the expected range; degrees should generally be between 0 and 90.
- [ ] Aspect is in the documented range and flat cells follow the chosen convention.
- [ ] Hillshade is finite over valid terrain and within its documented range.
- [ ] Nodata cells have not been inadvertently turned into valid elevation or derivative values.
- [ ] Results do not contain unexplained stripes, seams, extreme spikes, or broad constant-value areas.

### Analytical checks

- [ ] Compare a sample or summary against an independent trusted implementation when accuracy matters.
- [ ] Test the derivative workflow on a synthetic planar surface with known slope and direction.
- [ ] Check a few locations against source elevations or trusted reference data.
- [ ] Inspect the raster boundaries for neighborhood and nodata artifacts.
- [ ] Confirm that output changes are consistent with changes to resolution, CRS, or vertical scale.

### Visual checks

- [ ] View the map at its intended final size and scale.
- [ ] Inspect hillshade from more than one illumination direction if directional bias is a concern.
- [ ] Confirm that landforms read clearly and that shading does not obscure labels or overlays.
- [ ] Check contours for clipping, clutter, mislabeled units, and false precision.
- [ ] For exported graphics, verify color, resolution, page size, and embedded or accompanying CRS information as applicable.

## Reporting pattern

When delivering a result, summarize:

1. Source DEM and known resolution or units.
2. Processing CRS and any reprojection or resampling.
3. Terrain methods and key parameters.
4. Output files, CRS, units, and nodata conventions.
5. Checks performed and any limitations or assumptions.

If source units, vertical accuracy, or processing history cannot be established, clearly disclose that uncertainty rather than silently choosing a value.