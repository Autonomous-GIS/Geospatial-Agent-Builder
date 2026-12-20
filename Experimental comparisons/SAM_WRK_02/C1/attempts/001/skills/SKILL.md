# Python GIS Terrain Analysis

## Purpose

Use this skill to plan, implement, and verify terrain analyses from digital elevation models (DEMs) with Python. It covers raster preparation, terrain derivatives, hydrology, landform metrics, visibility, interpretation, and quality control.

Terrain results depend on the DEM’s source, resolution, vertical accuracy, coordinate system, processing choices, and analysis scale. Treat outputs as measurements derived from a particular input and method—not as ground truth.

## Core principles

1. **Understand the DEM before analyzing it.** Check its CRS, units, affine transform, resolution, extent, nodata value, elevation range, and provenance.
2. **Use appropriate horizontal units.** Many terrain algorithms assume horizontal distances are in linear units such as meters or feet. Geographic coordinates in degrees are generally unsuitable for slope, distance, and neighborhood calculations.
3. **Keep rasters aligned.** Inputs combined cell by cell should have the same CRS, transform, dimensions, resolution, and grid origin.
4. **Make scale explicit.** Slope, curvature, neighborhood indices, and hydrologic flow paths depend on raster resolution and neighborhood size.
5. **Preserve nodata and edge behavior.** Do not silently treat missing elevations as zero or let neighborhood operations create unsupported values.
6. **Record methods and parameters.** Save software versions, inputs, resampling choices, conditioning methods, cell size, and algorithm options with each output.
7. **Separate calculation from interpretation.** A terrain index can support an interpretation, but thresholds and geomorphic labels are context-dependent.

## Useful Python tools

- **Raster I/O and reprojection:** `rasterio`, `rioxarray`, GDAL
- **Vector data:** `geopandas`, `shapely`, `pyproj`
- **Array and neighborhood operations:** `numpy`, `scipy.ndimage`, `xarray`
- **Terrain and hydrologic tools:** GDAL `gdaldem`, WhiteboxTools (`whitebox`), GRASS GIS, SAGA GIS
- **Plotting and inspection:** `matplotlib`, `rasterio.plot`

Prefer established GIS implementations for specialized algorithms such as flow routing, sink filling, curvature, and viewsheds. Record the algorithm and software version because implementations can differ.

## Initial workflow

### 1. Clarify the analysis

Before processing, identify:

- The question being answered and intended use
- Study area, required output format, and acceptable resolution
- DEM source, acquisition date, vertical datum, and known limitations
- Horizontal and vertical units
- Whether the DEM is a surface model (DSM) or bare-earth terrain model (DTM)
- Whether water bodies, bridges, culverts, roads, or buildings should affect the analysis
- Whether the task requires a hydrologically conditioned DEM
- Suitable neighborhood size or analysis scale

If these are unknown, state assumptions and avoid presenting results as definitive.

### 2. Inspect the raster

```python
import rasterio
import numpy as np

path = "dem.tif"

with rasterio.open(path) as src:
    print("CRS:", src.crs)
    print("Bounds:", src.bounds)
    print("Shape:", src.height, src.width)
    print("Transform:", src.transform)
    print("Resolution:", src.res)
    print("Nodata:", src.nodata)
    print("Dtype:", src.dtypes)

    dem = src.read(1, masked=True)
    valid = dem.compressed()
    if valid.size:
        print("Elevation min/max:", valid.min(), valid.max())
        print("Valid cell count:", valid.size)
```

Check that the CRS is defined and suitable for the region and operation. A missing CRS must not be guessed from coordinate values alone. Confirm whether coordinate units are meters, feet, or degrees, and determine the elevation units independently; raster metadata may be incomplete.

### 3. Prepare a consistent analysis grid

- Reproject to a suitable projected CRS before computing distance-based terrain metrics over a region where degree-based measurements would be distorted.
- Clip to the area of interest, but retain a buffer at least as large as the largest neighborhood used. Otherwise, edge cells may be incomplete.
- Align all rasters to a shared reference grid using the same CRS, transform, width, height, and pixel origin.
- Choose resampling by data type:
  - **Continuous elevations:** bilinear or cubic may be appropriate for reprojection; nearest neighbor avoids interpolation but can look blocky.
  - **Categorical rasters:** nearest neighbor.
  - **Flow directions and other encoded categorical values:** do not use bilinear or cubic.
- Record any resampling. It changes elevation values and can affect derivatives.

With `rasterio.warp.reproject`, explicitly supply source and destination CRS, transforms, nodata values, destination dimensions, and a resampling method. Do not rely on matching array shapes as evidence that rasters are aligned.

## Terrain concepts and methods

### Elevation

Elevation is the input surface, not a terrain derivative. Check for unexpected seams, voids, spikes, pits, striping, and abrupt datum changes. Distinguish a **DTM** from a **DSM**: buildings and vegetation can substantially change slope, visibility, and flow routing.

### Slope

Slope is the steepest local rate of elevation change, commonly reported in degrees or percent.

- Degrees range from 0° (flat) toward 90° (vertical).
- Percent slope is `100 × rise / run`; it is not degrees.
- Common algorithms estimate local gradients from a 3×3 neighborhood. Results vary with algorithm, grid resolution, and edge handling.
- Ensure vertical and horizontal units are compatible. When using GDAL, `gdaldem slope -s` expects a vertical-to-horizontal unit ratio. For elevations in feet and horizontal coordinates in meters, the ratio is approximately `0.3048`; for elevations in meters and horizontal coordinates in feet, it is approximately `3.28084`. Verify tool documentation and version.

Example using the GDAL command-line tool:

```bash
gdaldem slope dem_projected.tif slope_degrees.tif \
  -s 1.0 -compute_edges
```

Use `-s 1.0` only when vertical and horizontal units are both meters (or both feet). Do not apply this example unchanged to a geographic-coordinate DEM.

**Expected output:** a continuous raster of slope values. Inspect the range and compare steep features against the input terrain. Values outside the expected range may indicate a unit, nodata, or processing problem.

### Aspect

Aspect is the direction of steepest descent or slope orientation, usually in degrees clockwise from north. Flat areas have no meaningful aspect, and conventions for flat cells and nodata vary between tools.

Aspect is circular: 359° and 1° are close, not far apart. Do not average aspect angles arithmetically. For statistical analysis, convert angles to sine and cosine components. Northness and eastness are commonly calculated as:

- `northness = cos(aspect)`
- `eastness = sin(aspect)`

Confirm the software’s aspect convention before using these formulas; some products define angles differently or report direction of steepest ascent. Exclude flat or invalid cells from directional summaries.

**Expected output:** a circular-direction raster, often with special values for flats or nodata. Verify the convention with a simple known slope or the tool documentation.

### Hillshade

Hillshade is a visualization of illumination from a specified azimuth and altitude. It is not an elevation measurement and does not uniquely represent terrain. Different illumination directions can reveal or conceal features.

Use hillshade for visual inspection, preferably with multiple illumination directions or multidirectional hillshade. Do not interpret dark pixels as lower elevation or treat hillshade intensity as a physical terrain value.

### Curvature

Curvature describes changes in slope or surface shape, usually using second derivatives. Terms such as profile curvature and plan curvature refer to different directions and can use different sign conventions across software.

Use curvature when the analytical question requires local convexity or concavity, such as examining potential flow convergence or landform shape. Curvature is sensitive to noise, resolution, smoothing, neighborhood definition, and implementation. Document the algorithm, units, scale, and sign convention. Validate it against a synthetic surface or software documentation before assigning geomorphic meaning.

### Neighborhood indices: TPI, TRI, and related metrics

- **Topographic Position Index (TPI):** elevation at a cell minus the mean elevation in a neighborhood. Positive values indicate a position above the neighborhood mean; negative values indicate a position below it. Values depend strongly on neighborhood shape and size.
- **Terrain Ruggedness Index (TRI):** summarizes elevation differences among neighboring cells. Multiple TRI definitions exist; report the exact formula or implementation.
- **Roughness:** often describes local elevation range or variability; definitions differ.

Use a neighborhood size appropriate to the feature scale. A small neighborhood characterizes local surface texture; a larger neighborhood may describe hillslope or broader landform position. Avoid applying a single universal classification threshold across regions or resolutions.

For masked arrays, neighborhood calculations must account for invalid cells. A plain convolution that fills nodata with zero will create artificial values near gaps and raster edges. Use a mask-aware filter or calculate both neighborhood sums and valid-cell counts, then divide only where sufficient valid neighbors exist.

### Hydrologic terrain analysis

Hydrologic analyses commonly derive flow direction, flow accumulation, stream networks, and catchments from an elevation surface. They are sensitive to depressions, barriers, roads, culverts, DEM resolution, and flow-routing method.

Typical workflow:

1. Prepare a projected, aligned elevation raster with correct nodata handling.
2. Inspect depressions and known hydrologic features.
3. Decide whether to fill, breach, or otherwise condition depressions. Do not fill all pits blindly: some represent real lakes, wetlands, sinkholes, or closed basins.
4. Calculate flow direction using a documented method, such as D8 or a multiple-flow-direction method.
5. Calculate accumulation and, if needed, delineate streams and watersheds.
6. Compare results with mapped hydrography, known drainage divides, and outlets.

Flow accumulation may be reported as number of upstream cells, contributing area, or another quantity. Check the tool’s definition and convert cell counts to area only when appropriate. A stream threshold is not universal; it should reflect the resolution, terrain, and purpose of the analysis.

Use hydrologic conditioning that matches the application. For example, road embankments may block modeled flow unless culverts are represented; enforcing a mapped stream network can improve drainage continuity but may also impose errors if the network is misaligned.

**Expected output:** direction codes, accumulation values, and optionally stream or basin rasters/vectors. Confirm that drainage follows plausible topography, outlets connect to expected channels, and sinks are either intentional or explained.

### Viewshed and visibility

Viewsheds require observer locations, observer height, target height if relevant, a surface model, and a distance or curvature/refraction policy. A DSM may be appropriate when buildings and vegetation obstruct visibility; a DTM models bare-earth visibility.

Confirm observer coordinates and height units, raster resolution, output interpretation (visible/not visible or count of observers), and software assumptions about Earth curvature and atmospheric refraction. Viewsheds are resolution-dependent and should not be presented as exact line-of-sight predictions when obstructions are missing from the surface.

## Implementation guidance

### Prefer established terrain algorithms

Use GDAL, WhiteboxTools, GRASS, or another documented GIS implementation for standard derivatives. Check command options against the installed version, and record the full command or parameters. For example, GDAL tools can be invoked through Python’s `subprocess.run`; use argument lists rather than shell-interpolated strings, check the return code, and capture error output.

For custom numerical calculations:

- Work in floating-point arrays.
- Respect the raster affine transform; do not assume square north-up pixels unless verified.
- Use physical cell dimensions in the derivative calculation.
- Mask invalid cells before and after processing.
- Handle array edges explicitly.
- Test the implementation on synthetic surfaces with known behavior.
- Compare against an independent GIS implementation on a small sample.

A basic raster-writing pattern:

```python
import rasterio
import numpy as np

with rasterio.open("dem.tif") as src:
    data = src.read(1).astype("float32")
    profile = src.profile.copy()
    nodata = src.nodata
    valid = np.isfinite(data)
    if nodata is not None:
        valid &= data != nodata

# Replace this with a validated terrain calculation.
result = np.full(data.shape, np.nan, dtype="float32")
# result[valid] = ...

profile.update(
    dtype="float32",
    count=1,
    nodata=-9999.0,
    compress="deflate",
)

out = np.where(np.isfinite(result), result, -9999.0).astype("float32")
with rasterio.open("output.tif", "w", **profile) as dst:
    dst.write(out, 1)
```

This pattern preserves the input grid, but it does **not** make an arbitrary derivative calculation correct. Update metadata if the output uses a different grid, units, or nodata convention. Avoid using a nodata sentinel that could also be a valid result.

### Manage large rasters

For rasters larger than memory:

- Use windowed reads and writes with `rasterio`.
- Use block-aligned windows when possible.
- For neighborhood operations, read a halo around each processing window and discard the halo when writing the core window.
- Ensure the halo is at least the filter radius; otherwise, window boundaries create seams.
- Consider GDAL command-line tools or chunked `xarray`/Dask workflows for large datasets.
- Avoid loading several full-size rasters into memory without estimating memory requirements.

## Common errors and how to prevent them

| Error | Likely effect | Prevention |
|---|---|---|
| Calculating derivatives in longitude/latitude degrees | Distorted or invalid slopes and distances | Reproject to an appropriate projected CRS; inspect units |
| Ignoring vertical units or datum | Incorrect slope and elevation comparisons | Verify vertical units and datum; apply documented conversion |
| Treating nodata as zero | Artificial cliffs, pits, or neighborhood bias | Use masks and explicit nodata-aware operations |
| Combining rasters that look aligned but are not | Shifted derivatives or incorrect overlays | Compare CRS, transform, dimensions, resolution, and origin |
| Resampling categorical data bilinearly | Invalid class codes | Use nearest-neighbor resampling |
| Reprojecting flow-direction codes with interpolation | Corrupted directions | Recompute flow products after reprojection |
| Using too small a clip for neighborhood analysis | Edge artifacts and incomplete neighborhoods | Include a buffer, calculate, then crop to the target area |
| Filling every depression automatically | Erased lakes or closed basins; altered flow paths | Inspect sinks and choose a conditioning method for the use case |
| Interpreting aspect as an ordinary numeric variable | Incorrect averages near 0°/360° | Use circular statistics or sine/cosine components |
| Treating hillshade as an elevation layer | Invalid quantitative conclusions | Use hillshade only for visualization |
| Applying universal TPI or stream thresholds | Inconsistent classifications | Choose scales and thresholds for the study context; report them |
| Ignoring algorithm differences | Outputs differ between software | Record algorithm, version, parameters, and conventions |
| Writing output with stale metadata | Incorrect CRS, units, or nodata interpretation | Verify and update raster profile and tags |

## Expected deliverables

A well-documented terrain-analysis result should include:

- Output raster(s) in a defined CRS and grid
- Correct datatype, nodata value, and meaningful units
- A processing record describing input data, software and version, parameters, conditioning, resampling, and output scale
- A brief statement of assumptions and known limitations
- Appropriate visual summaries, such as a map, histogram, and/or summary statistics
- Validation results or notes on how the output was checked

Do not assign units unless they are known. For example, slope in degrees is not unitless percent slope, and elevation units should be retained or converted explicitly.

## Verification and quality control

Use multiple checks where practical:

### Input and grid checks

- Confirm the CRS is present and appropriate.
- Confirm horizontal and vertical units and, where relevant, vertical datum.
- Check raster dimensions, transform, bounds, resolution, nodata, and data type.
- Compare valid-cell counts and ranges before and after processing.
- Inspect maps and histograms for voids, spikes, seams, striping, and unexpected edge effects.

### Output checks

- Confirm output CRS, transform, dimensions, and nodata are correct.
- Check that valid output cells overlap expected valid input cells.
- Check for `NaN`, infinity, unexpected sentinel values, and implausible ranges.
- Compare selected locations with the input raster or an independent reference.
- Inspect the output spatially; statistics alone will not reveal shifted grids or localized artifacts.

### Method checks

- For slope and aspect, test on a synthetic planar surface with known gradient and direction.
- For neighborhood metrics, test on a flat surface and a simple artificial hill; verify expected signs and behavior.
- For hydrology, test known outlets and compare streams and divides with reference hydrography or field knowledge.
- For viewsheds, verify observer locations and test a simple unobstructed case.
- Where possible, compare a small area with an independent software implementation. Differences can be legitimate if algorithms or edge rules differ; investigate rather than assume either result is correct.

### Interpretation checks

- Ask whether the result changes substantially with a reasonable change in resolution, neighborhood size, or conditioning method.
- Report sensitivity when results are intended to support decisions.
- Distinguish numerical validation from real-world validation: a correct implementation can still produce misleading terrain results from a poor DEM or an unsuitable model.

## Reporting template

For each analysis, record:

- **Question and intended use:**
- **Input DEM:** source, date, DTM/DSM, resolution, vertical units and datum
- **Analysis CRS and units:**
- **Preprocessing:** clipping, reprojection, resampling, nodata handling, alignment
- **Method:** algorithm and software/version
- **Parameters:** scale, neighborhood, flow threshold, observer settings, or other relevant values
- **Output:** file, units, CRS, grid, nodata
- **Assumptions and limitations:**
- **Validation:** range checks, visual checks, synthetic tests, reference comparisons
- **Known sensitivity:** resolution, neighborhood size, conditioning, or other influential choices