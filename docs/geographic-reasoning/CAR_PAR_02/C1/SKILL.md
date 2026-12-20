# Air-Quality Cartography with Python GIS

## Purpose

Create accurate, interpretable, and reproducible maps of air-quality observations and modeled surfaces using Python geospatial tools. Use this skill for monitoring data, gridded model outputs, satellite-derived products, administrative-area summaries, and public-facing air-quality maps.

The central rule is to keep **what was measured, what was modeled, and what was summarized** distinct throughout the workflow. A polished map must not imply more spatial or temporal certainty than the source data supports.

## When to use this skill

Apply this workflow when you need to:

- Map pollutant concentrations at monitoring stations or across a region.
- Compare concentrations across time periods or administrative areas.
- Display a model or satellite-derived air-quality surface.
- Produce a map for technical review, public communication, or planning.
- Check whether a proposed interpolation or aggregation is defensible.

## Core concepts

### 1. Define the air-quality quantity before mapping

Record, at minimum:

- Pollutant, such as PM₂.₅, PM₁₀, ozone (O₃), NO₂, SO₂, or CO.
- Value and unit, such as µg/m³, mg/m³, or ppb.
- Averaging period, such as hourly, daily, or annual.
- Date, time zone, and treatment of daylight-saving time.
- Whether the value is measured, modeled, satellite-derived, or calculated.
- Data completeness rules and any quality-control flags.
- Applicable standard or index, including the jurisdiction and version.

Values for different pollutants, units, or averaging periods are not interchangeable. A daily mean and a daily maximum 8-hour ozone value describe different quantities, even if both are labeled with the same date.

Air-quality indices (AQIs) are generally nonlinear, pollutant-specific transformations, often with category breakpoints. Do not average or interpolate AQI values as though they were concentrations. If mapping an index, identify its definition, jurisdiction, reporting period, and method for combining multiple pollutants.

### 2. Understand what each source represents

Common sources include:

- **Regulatory monitors:** Direct observations at specific locations. They may not represent conditions across an entire neighborhood or region.
- **Low-cost sensors:** Potentially dense observations, but affected by calibration, siting, humidity, drift, and instrument-specific uncertainty.
- **Chemical transport or statistical models:** Gridded estimates dependent on model inputs, resolution, and assumptions.
- **Satellite products:** Often measure a related quantity, such as aerosol optical depth, rather than surface-level pollutant concentration. Do not label a satellite variable as ground-level concentration unless a documented retrieval or model supports that interpretation.
- **Administrative-area summaries:** Aggregated values whose meaning depends on the statistic, weighting, and source data. An area average is not automatically a population-exposure estimate.

Keep source type and limitations visible in the map, legend, caption, or accompanying documentation.

### 3. Treat spatial reference systems as part of the analysis

- Confirm the source CRS from metadata or the provider. Do not infer it from coordinate magnitudes alone.
- Use a suitable projected CRS for distance-based operations such as interpolation, buffers, or area calculation.
- For local work, a suitable UTM zone may be appropriate. For broad or multi-zone regions, choose a regional projection suited to the analysis.
- Use an equal-area CRS when comparing or calculating area-based quantities.
- Use a suitable geographic or conformal projection for visual presentation when appropriate, while keeping analysis in a CRS suited to the operation.
- Never calculate distances in degrees.

### 4. Distinguish point observations from continuous surfaces

A monitor map shows measurements at monitor locations. It does not, by itself, establish concentrations between monitors. An interpolated or modeled raster is a separate product with its own method, assumptions, and uncertainty.

Make the distinction explicit in titles and legends, for example:

- “Daily PM₂.₅ at monitoring stations”
- “Interpolated PM₂.₅ estimate — IDW, 5 km grid”
- “Modeled annual mean PM₂.₅ — source model and year”

Do not present an interpolated surface as though every pixel had been measured.

---

## Recommended workflow

### Step 1: Establish the map question and reporting period

Before coding, decide:

1. What geographic area is being mapped?
2. What pollutant and statistic are required?
3. What time period and time zone apply?
4. Is the output a point map, source raster, interpolated surface, or area summary?
5. Who will use the map, and what decision or comparison should it support?

Use a statistic that matches the question. For example, annual means, daily maximum values, exceedance counts, and short-term episodes answer different questions.

### Step 2: Load and inspect source data

Inspect:

- Columns, types, row count, and coordinate ranges.
- Units, timestamps, missing-value codes, and quality flags.
- Duplicate station-time records.
- Whether coordinates are longitude/latitude or projected coordinates.
- Whether reported values are already aggregated or converted.

Do not treat sentinel values (for example, `-9999`) as real concentrations. Convert them to missing values using the provider’s documentation.

```python
import pandas as pd

df = pd.read_csv("monitor_data.csv")

print(df.head())
print(df.dtypes)
print(df.isna().sum())
print(df["pollutant"].value_counts(dropna=False))
print(df["unit"].value_counts(dropna=False))
```

Parse timestamps explicitly and document the time zone. Avoid silently treating local timestamps as UTC or vice versa.

```python
df["time"] = pd.to_datetime(df["time"], errors="coerce")
```

If the source provides time-zone information, preserve and use it. If it does not, establish the correct time zone from the source documentation before calculating time-based aggregates.

### Step 3: Create spatial data and set the source CRS correctly

For tabular longitude/latitude data, `x` is longitude and `y` is latitude. Set the CRS to the **known source CRS**, then reproject for analysis.

```python
import geopandas as gpd

# This assignment is valid only if the source coordinates are documented
# as longitude/latitude in WGS 84.
gdf = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(df["longitude"], df["latitude"]),
    crs="EPSG:4326",
)

# Choose an analysis CRS appropriate for the region and task.
analysis_gdf = gdf.to_crs("EPSG:32610")  # Example only; select for your region.
```

Assigning a CRS labels coordinates; it does not transform them. Use `to_crs()` to transform coordinates. Do not substitute one for the other.

### Step 4: Apply quality checks and temporal aggregation

Follow the provider’s quality flags and completeness rules. Check for:

- Invalid or implausible values.
- Duplicate records.
- Missing or inconsistent units.
- Unexpected coordinate locations.
- Insufficient observations for the requested period.
- Inconsistent time zones or averaging intervals.
- Changes in station location, instrument, or method.

Use explicit filters and retain a record of exclusions. Do not remove unusual high values merely because they appear inconvenient; determine whether they are valid events, instrument problems, or data-entry errors.

When aggregating, define the statistic and completeness rule explicitly. For example, a daily mean based on a small fraction of expected hourly observations may be misleading. Document the minimum completeness threshold used.

### Step 5: Choose a spatial representation

#### A. Monitor point map

Use when the objective is to show observations at reporting stations.

- Encode concentration with a perceptually ordered color scale or graduated symbol size.
- Keep station markers visible over the background.
- Consider displaying station labels only where they are useful; dense labels can obscure the map.
- Include monitor count and reporting period where relevant.

**Assumption:** Each marker represents a valid observation or documented aggregate at that location.

**Common error:** Coloring a whole region based only on the nearest station or implying that monitor values apply uniformly between stations.

#### B. Source raster or model grid

Use the source grid directly when it already represents the desired pollutant and period.

- Preserve the source resolution and nodata mask unless resampling is necessary.
- Confirm units, coordinate system, pixel interpretation, and time aggregation.
- Resample only for a stated purpose. Resampling changes the displayed grid and does not create new information.

**Assumption:** The provider’s grid is appropriate for the requested quantity and period.

**Common error:** Treating a fine display grid as higher-resolution evidence after upsampling a coarse source.

#### C. Interpolated surface

Use only when a continuous estimate is justified by the data, study design, and validation. Choose an interpolation method based on the spatial process, monitor distribution, intended use, and available validation data.

Common choices:

- **Nearest neighbor:** Preserves observed values but creates abrupt boundaries. Useful for categorical assignment or a simple proximity display; often poor for smoothly varying concentrations.
- **IDW (inverse distance weighting):** Simple, transparent, and useful for exploratory surfaces. Assumes nearby observations are more influential. Sensitive to station spacing, barriers, search radius, and power parameter.
- **Kriging:** Can model spatial autocorrelation and estimate uncertainty, but depends on a defensible variogram and modeling assumptions. It is not automatically superior to IDW.
- **Splines:** Produce smooth surfaces but can overshoot or behave poorly near sparse boundaries.
- **Regression or land-use models:** Can use roads, emissions, meteorology, land cover, and other predictors, but require appropriate training, diagnostics, and independent validation.

Do not interpolate across large data gaps, coastlines, mountain barriers, or other discontinuities without a defensible method for handling them. Mask or clearly mark unsupported regions. Avoid extrapolation beyond a defensible study area.

**Assumption:** The method’s spatial assumptions are suitable for the observations and region.

**Common error:** Selecting a method based only on visual smoothness.

#### D. Administrative-area summary

Use when the communication question is about areas such as counties or districts.

- State the summary statistic, such as mean, median, maximum, or exceedance count.
- Explain whether the value comes from point monitors, raster cells, or a model.
- Use a documented spatial-aggregation method.
- Distinguish an area average from a population-weighted estimate.

A polygon’s average value is not necessarily representative of the people living there. Population-weighted exposure requires an appropriate population surface and a clearly defined weighting procedure.

### Step 6: Implement an interpolation carefully

The following pattern illustrates IDW on projected point data. It is an exploratory method, not a universal recommendation. Select the power, neighbor count, search distance, resolution, and study-area mask based on the analysis and validation. The code deliberately masks cells beyond the search distance.

```python
import numpy as np
from scipy.spatial import cKDTree

def idw_grid(x, y, values, bounds, resolution, power=2, k=8,
             max_distance=None):
    """
    Return an IDW grid with rows ordered from north to south.

    x, y must use a projected CRS with distance units appropriate
    for `resolution` and `max_distance`.
    bounds = (xmin, ymin, xmax, ymax)
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    values = np.asarray(values, dtype=float)

    valid = np.isfinite(x) & np.isfinite(y) & np.isfinite(values)
    x, y, values = x[valid], y[valid], values[valid]

    if len(values) < 2:
        raise ValueError("IDW requires at least two valid points.")
    if resolution <= 0 or power <= 0:
        raise ValueError("resolution and power must be positive.")

    xmin, ymin, xmax, ymax = bounds
    if not (xmin < xmax and ymin < ymax):
        raise ValueError("Invalid bounds.")

    nx = int(np.ceil((xmax - xmin) / resolution))
    ny = int(np.ceil((ymax - ymin) / resolution))

    # Pixel-center coordinates; y is ordered north to south.
    gx = xmin + (np.arange(nx) + 0.5) * resolution
    gy = ymax - (np.arange(ny) + 0.5) * resolution
    xx, yy = np.meshgrid(gx, gy)
    query_xy = np.column_stack([xx.ravel(), yy.ravel()])

    points = np.column_stack([x, y])
    tree = cKDTree(points)
    k = min(max(1, int(k)), len(values))

    distance, index = tree.query(
        query_xy,
        k=k,
        distance_upper_bound=max_distance,
    )

    # Keep a consistent (number_of_cells, k) shape, including k=1.
    distance = np.asarray(distance).reshape(-1, k)
    index = np.asarray(index).reshape(-1, k)

    valid_neighbor = np.isfinite(distance) & (index < len(values))
    result = np.full(len(query_xy), np.nan, dtype=float)

    # Exact-point matches use the matching observation rather than
    # an unstable inverse-distance weight.
    exact = valid_neighbor & (distance <= 1e-12)
    has_exact = exact.any(axis=1)
    if has_exact.any():
        exact_rows = np.flatnonzero(has_exact)
        for row in exact_rows:
            chosen = exact[row]
            result[row] = values[index[row, chosen]].mean()

    ordinary_rows = np.flatnonzero(~has_exact & valid_neighbor.any(axis=1))
    for row in ordinary_rows:
        keep = valid_neighbor[row]
        d = distance[row, keep]
        idx = index[row, keep]
        weights = 1.0 / np.power(d, power)
        result[row] = np.sum(weights * values[idx]) / np.sum(weights)

    return result.reshape(ny, nx), (xmin, ymax, resolution, resolution)
```

If writing this grid to a raster, confirm that the CRS, transform, dimensions, nodata value, and units are stored correctly. Apply a study-area mask when appropriate. Do not infer a useful prediction boundary solely from the rectangular raster bounds.

### Step 7: Validate before mapping

For interpolated or modeled surfaces:

- Compare predictions with observations at locations withheld from model fitting.
- Prefer spatial or block cross-validation over a purely random split when spatial autocorrelation could make random validation overoptimistic.
- Report suitable metrics such as mean error, MAE, and RMSE. Interpret metrics in the pollutant’s units and against the intended use.
- Inspect residual maps for systematic geographic patterns.
- Check sensitivity to method parameters and boundary choices.
- Compare predictions with a simple baseline, such as the regional mean or nearest-station prediction.
- Preserve uncertainty information where available. A single color-filled surface should not imply equal confidence everywhere.

For source rasters, inspect metadata, units, nodata handling, grid alignment, and whether a sample of values agrees with the provider’s documentation.

### Step 8: Design the map for interpretation

#### Color and symbol choices

- Use a **sequential** color ramp for nonnegative concentration values that increase in one direction.
- Use a **diverging** ramp for quantities centered on a meaningful reference, such as a difference from a baseline. Label the center and direction.
- Use a qualitative palette for categories, not for continuous concentration values.
- Prefer perceptually ordered, color-vision-accessible palettes. Avoid a rainbow palette for continuous concentrations.
- Choose class breaks based on the map’s purpose. If using regulatory or health categories, use the applicable standard’s breakpoints and identify the jurisdiction and version.
- Do not imply health safety from a low concentration color unless the applicable threshold, averaging period, and interpretation support that message.

#### Layout and context

Include, as relevant:

- A specific title naming pollutant, statistic, and period.
- Units in the legend or colorbar.
- A legend that distinguishes monitors, modeled surfaces, and boundaries.
- Data source, method, date accessed, and notable limitations.
- A scale bar when distance interpretation matters.
- A north arrow only when it helps orientation.
- A projection appropriate to the map extent.
- A background that provides geographic context without competing with the air-quality layer.

For public-facing maps, avoid excessive basemap detail and ensure that labels, boundaries, and symbols remain legible at the final output size.

### Step 9: Export reproducibly

Record:

- Source files and retrieval dates.
- Software and key package versions.
- CRS and any reprojection steps.
- Filters, aggregation rules, units, and completeness thresholds.
- Interpolation or classification method and parameters.
- Validation results and caveats.
- Map dimensions, DPI, color choices, and export format.

Export vector and raster products with their CRS and metadata intact where practical. A static image is not a substitute for a georeferenced data product when downstream spatial analysis is expected.

---

## Python tool guidance

Commonly useful packages:

- **pandas:** Tabular cleaning, time parsing, and aggregation.
- **GeoPandas:** Vector data, CRS transformations, spatial joins, and plotting.
- **pyproj:** CRS inspection and coordinate transformations.
- **rasterio:** Raster reading, writing, masking, and georeferencing.
- **xarray / rioxarray:** Multidimensional or time-indexed gridded data.
- **NumPy / SciPy:** Numerical operations, interpolation, and spatial search.
- **Matplotlib:** Static map composition, legends, and export.
- **contextily:** Optional web basemaps for suitable projected displays; check usage terms and attribution requirements.

Select tools based on the source format and task. Do not convert data unnecessarily if doing so risks losing timestamps, nodata information, metadata, or coordinate precision.

---

## Common errors and how to avoid them

| Error | Why it matters | Prevention |
|---|---|---|
| Assigning the wrong CRS or confusing assignment with reprojection | Produces misplaced features or invalid distance calculations | Verify source metadata; assign only the known source CRS, then use `to_crs()` |
| Calculating distances or interpolation in longitude/latitude | Distances are angular and vary spatially | Reproject to a suitable projected CRS before distance-based analysis |
| Mixing pollutants, units, or averaging periods | Produces invalid comparisons | Filter and label explicitly; convert only using documented, valid conversions |
| Treating missing-value codes as measurements | Distorts statistics and color scales | Check provider documentation; convert sentinel values to missing |
| Interpolating sparse monitors into a confident-looking surface | Suggests unsupported detail between observations | Validate, mask unsupported areas, show monitor locations, and label the method |
| Interpolating or averaging AQI as if it were concentration | The index is often nonlinear and category-based | Map pollutant concentrations or apply the specified AQI method consistently |
| Upsampling a coarse raster and calling it high resolution | Adds display pixels, not information | State the native resolution and distinguish display resampling from analytical detail |
| Comparing maps with different scales or class breaks without warning | Can make changes look larger or smaller than they are | Use consistent scales for direct comparisons or clearly label changed scales |
| Using a vivid basemap or rainbow palette | Reduces legibility and can mislead about order | Use restrained context and a perceptually ordered palette |
| Treating area averages as population exposure | Area and population distributions differ | Use suitable population weights and describe the method if estimating exposure |
| Ignoring time zones and completeness | Can shift periods or bias aggregates | Document time zone, aggregation window, and completeness rules |
| Omitting uncertainty or source limitations | Encourages overconfident interpretation | Include concise caveats and, where available, uncertainty layers or diagnostics |

---

## Expected outcomes

A successful workflow should produce:

1. A spatial dataset with verified CRS, units, timestamps, and quality status.
2. A documented representation: points, source grid, interpolated estimate, or area summary.
3. A map whose title, legend, and labels accurately describe the pollutant, statistic, period, and method.
4. Validation evidence appropriate to the product, especially for interpolated or modeled surfaces.
5. A reproducible record of assumptions, exclusions, parameters, and sources.
6. A visual result that communicates the data without implying unsupported precision or geographic coverage.

## Verification checklist

Before delivery, confirm:

- [ ] Pollutant, units, averaging period, date range, and time zone are explicit.
- [ ] Source type is identified as measured, modeled, satellite-derived, or summarized.
- [ ] CRS is verified, and distance-based work uses an appropriate projected CRS.
- [ ] Missing values, duplicate records, quality flags, and completeness were checked.
- [ ] Any aggregation or conversion is documented and scientifically appropriate.
- [ ] Any interpolation or model is labeled, validated, and masked or qualified where unsupported.
- [ ] Monitor locations are visible or otherwise documented when relevant.
- [ ] Color scale, class breaks, and legend match the mapped quantity.
- [ ] Map source, period, method, and meaningful limitations are stated.
- [ ] Exported spatial data has the expected CRS, extent, resolution, and nodata behavior.
- [ ] Results are reproducible from the recorded inputs and settings.

## Operating principles

1. **Do not invent precision.** Display resolution and color detail must not exceed what the data and method support.
2. **Do not hide provenance.** State whether the map shows measurements, model estimates, or derived summaries.
3. **Do not treat visual appeal as validation.** Validate analytical surfaces with suitable diagnostics.
4. **Do not obscure time.** Air quality changes over time; every map must identify its reporting period and statistic.
5. **Prefer transparent assumptions.** If an assumption cannot be verified, state it and describe how it could affect interpretation.