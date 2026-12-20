---
name: environmental-monitoring-cartography
description: Plan, analyze, validate, and produce reproducible environmental monitoring maps using Python GIS tools.
---

# Environmental Monitoring Cartography with Python

## Purpose

Use this skill to turn environmental monitoring data into accurate, readable, reproducible maps and spatial summaries. It applies to point observations, sampling sites, administrative or ecological boundaries, gridded measurements, satellite products, and time-series monitoring.

The agent should distinguish **data processing**, **spatial analysis**, and **cartographic presentation**. A map is not a substitute for a statistical analysis, and a visually compelling map does not establish causation or data quality.

## Operating principles

1. **Inspect before processing.** Identify geometry, coordinate reference system (CRS), units, time zone, measurement units, missing-value conventions, and quality flags.
2. **Preserve source data.** Read inputs without overwriting them. Keep raw, processed, and presentation outputs separate.
3. **Make spatial operations in appropriate CRSs.** Use a suitable projected CRS for distance, area, or buffering; use a well-defined geographic or projected CRS for display as appropriate.
4. **Treat time and measurement metadata as data.** Preserve timestamps, units, methods, detection limits, quality flags, and provenance through transformations.
5. **Represent uncertainty and limitations honestly.** Do not imply continuous spatial coverage from sparse samples without a defensible model.
6. **Make results reproducible.** Record input sources, parameters, software versions, CRS choices, and processing steps.
7. **Validate every transformation and map.** Check both numeric outputs and visual plausibility.

---

## 1. Typical toolset

Use the simplest stack that supports the task. Confirm installed package versions and consult their current APIs when exact behavior may differ by version.

| Task | Common Python tools |
|---|---|
| Vector data and spatial operations | `geopandas`, `shapely`, `pyogrio` or `fiona` |
| CRS and coordinate operations | `pyproj` |
| Raster reading and processing | `rasterio`, `rioxarray`, `xarray` |
| Tabular and time-series work | `pandas`, `numpy` |
| Plotting and map layout | `matplotlib`, optionally `cartopy` |
| Interactive maps | `folium`, `leafmap`, or similar |
| Spatial statistics | `scipy`, `statsmodels`, and specialist spatial-statistics packages |
| Reproducibility and testing | `pathlib`, `logging`, `pytest`, `json` or YAML metadata |

Avoid adding a dependency solely for a simple task that established libraries already handle. For substantial workflows, use a pinned or recorded environment.

---

## 2. Workflow

### Step 1: Clarify the intended map and decision

Establish:

- The audience and purpose: field operations, public communication, compliance, exploration, or scientific analysis.
- The geographic extent and intended map scale.
- The variable, units, valid range, and whether larger or smaller values indicate concern.
- The time period and temporal aggregation method.
- Whether the map should show observations, modeled estimates, change, exceedance, or uncertainty.
- The required output format: static image, PDF, GIS file, web map, or analysis-ready dataset.

Do not silently choose a time period, threshold, interpolation method, or classification scheme when the choice changes the interpretation. Ask for clarification or document a justified default.

### Step 2: Inventory and inspect inputs

For each file, inspect:

- File format, layer name, geometry type, and record count.
- CRS and coordinate bounds.
- Field names, data types, null counts, unique categories, and units.
- Date fields, time zones, duplicate records, and temporal coverage.
- Raster dimensions, band descriptions, resolution, transform, CRS, and NoData values.
- Source metadata, quality flags, and any known limitations.

Useful initial checks:

```python
import geopandas as gpd
import pandas as pd
import rasterio

sites = gpd.read_file("monitoring_sites.gpkg")
print(sites.head())
print(sites.crs)
print(sites.geom_type.value_counts(dropna=False))
print(sites.is_valid.value_counts(dropna=False))
print(sites.isna().sum())

with rasterio.open("measurement.tif") as src:
    print(src.crs, src.bounds, src.width, src.height)
    print(src.count, src.dtypes, src.nodata, src.res)
```

A file can be readable and still be incorrectly referenced, contain invalid geometries, or encode missing values incorrectly.

### Step 3: Standardize without losing meaning

- Rename fields only when needed and keep a documented mapping from original names.
- Parse dates explicitly; do not assume ambiguous strings or time zones.
- Convert units only with a documented conversion and preserve original values when useful.
- Apply quality flags and valid-range rules before computing summaries.
- Distinguish **missing**, **below detection limit**, **censored**, **invalid**, and **not sampled** values. They are not interchangeable.
- Keep an audit trail of rows excluded and why.

Example:

```python
import pandas as pd

df = pd.read_csv("observations.csv")
df["sample_time"] = pd.to_datetime(df["sample_time"], errors="coerce", utc=True)

# Example only: determine acceptable flags and valid ranges from source documentation.
valid = (
    df["quality_flag"].eq("accepted")
    & df["result"].notna()
    & df["result"].between(0, 1000)
)
excluded = df.loc[~valid].copy()
observations = df.loc[valid].copy()
```

Do not use a generic plausible range as a substitute for instrument- or program-specific rules.

### Step 4: Choose a method that matches the data

Prefer direct observations when the map is about sampling locations or observed values. Use aggregation, interpolation, or raster analysis only when the data and question support it. Record the chosen method and its assumptions.

### Step 5: Create analysis outputs before styling

Keep the processed data in a usable GIS format, such as GeoPackage, GeoTIFF, or a documented tabular file. Create the visual map from these outputs rather than making the image the only deliverable.

### Step 6: Validate, compose, export, and record

Validate spatial and numeric results, inspect the map at its final dimensions, export with a clear legend and metadata, and record the workflow.

---

## 3. Coordinate reference systems and spatial integrity

### CRS concepts

- A **geographic CRS** stores angular coordinates, usually longitude and latitude in degrees. Degrees are not linear distance units.
- A **projected CRS** maps locations to a planar coordinate system, often in meters or feet. Distortion varies by projection and location.
- **Assigning** a CRS declares what existing coordinates mean. **Reprojecting** transforms coordinates into another CRS.

In GeoPandas:

```python
# Assign only when the source coordinates are known to be in this CRS
gdf = gdf.set_crs("EPSG:4326")

# Transform coordinates to another CRS
projected = gdf.to_crs("EPSG:26910")  # Example only; choose for the location and task
```

Never assign a CRS merely to make layers appear aligned. First determine the coordinates’ actual reference system from trustworthy metadata or source documentation.

### CRS selection

- For distance and area calculations, use a suitable local projected CRS with appropriate linear units.
- For broad regions, select a projection suitable for the area and purpose; avoid using one local UTM zone for a region it does not represent.
- For web tile backgrounds, Web Mercator (EPSG:3857) is commonly used for display, but it is generally not suitable for accurate area or distance calculations.
- For longitude/latitude data, verify the expected axis order and coordinate ordering. GeoJSON convention is longitude then latitude.

A basic alignment check:

```python
assert sites.crs is not None
assert boundaries.crs is not None

boundaries_for_overlay = boundaries.to_crs(sites.crs)
```

Use `to_crs`, not an assumption that two layers share the same CRS. Before a spatial operation, check that their coordinate ranges and locations are plausible.

### Geometry checks and repairs

Inspect empty, missing, and invalid geometries:

```python
bad = (
    sites.geometry.isna()
    | sites.geometry.is_empty
    | ~sites.geometry.is_valid
)
print(sites.loc[bad])
```

Repair only when appropriate and document the change. A geometry repair may alter geometry type or boundaries. Recheck validity and geometry type after repair; do not assume repair has preserved the intended feature.

### Spatial joins and overlays

Use a spatial join to assign points to polygons, or an overlay to create new geometries. Choose the predicate according to boundary behavior:

- `within`: point strictly inside a polygon.
- `intersects`: includes boundary intersections and may match multiple adjacent polygons.
- `contains`/`covers`: direction and boundary semantics differ.

Example:

```python
sites_in_areas = gpd.sjoin(
    sites,
    boundaries[["area_id", "geometry"]],
    how="left",
    predicate="within",
)
```

Check for points that receive no area and points that match multiple areas. Boundary points may need a documented tie-breaking rule, such as a program’s official assignment, rather than an arbitrary first match.

### Buffers and distances

Buffer distances use the units of the active CRS. Reproject to a suitable projected CRS before buffering:

```python
analysis_crs = "EPSG:26910"  # Example only; select for the study region
sites_m = sites.to_crs(analysis_crs)
buffers = sites_m.copy()
buffers["geometry"] = sites_m.geometry.buffer(500)  # 500 CRS units, typically meters here
```

Verify the CRS units and intended buffer radius. A buffer of `500` in a geographic CRS is not a 500-meter buffer.

---

## 4. Environmental observations and time series

### Point observations

For station or sample-site maps:

- Map observation locations separately from measured values where useful.
- Use symbols that communicate the variable and avoid obscuring nearby sites.
- For repeated measurements, state whether the mapped value is a single sample, period mean, median, maximum, or another statistic.
- Show sample counts or station availability when coverage differs.
- Do not represent a station result as applying uniformly across a region.

### Temporal preparation

Typical checks include:

- Parse timestamps with an explicit time-zone policy.
- Detect duplicate sample IDs, repeated records, and irregular sampling intervals.
- Confirm whether a “day” or month is defined in local time or UTC.
- Separate a missing sample from a measured zero.
- Confirm that units and methods are consistent across time.

Example monthly aggregation:

```python
obs = observations.copy()
obs = obs.set_index("sample_time").sort_index()

monthly = (
    obs.groupby("site_id")["result"]
       .resample("MS")
       .agg(["mean", "median", "count"])
       .reset_index()
)
```

This aggregation is only appropriate if a monthly statistic answers the question and the sampling pattern does not make it misleading. Sparse or seasonally biased samples can make a simple monthly mean unrepresentative. Preserve count and, where appropriate, spread or uncertainty alongside the mean.

### Change and trend maps

A trend map should state:

- The analysis period and time unit.
- How missing values and irregular sampling were handled.
- The statistical method and any required assumptions.
- Whether the displayed result is magnitude, direction, significance, or both.
- Whether multiple testing or spatial dependence was considered.

Do not color a map of p-values as if they were effect sizes. A statistically significant trend may be small in practical terms; a large estimated trend may be uncertain.

### Threshold and exceedance maps

Before mapping exceedances:

- Identify the authoritative threshold, its units, applicable averaging period, and effective date.
- Confirm that the sample statistic matches the threshold definition.
- Distinguish a single exceedance from repeated or period-based exceedance.
- Avoid classifying values near a threshold without considering measurement precision or uncertainty.

Include threshold source and definition in the map notes or metadata.

---

## 5. Raster and gridded data

### Inspect raster metadata

Check CRS, transform, resolution, bands, dtype, scale/offset, mask, and NoData metadata. Some formats store values that require a scale or offset to obtain physical units. Confirm this from metadata instead of assuming the stored pixel values are already final measurements.

```python
import rasterio

with rasterio.open("measurement.tif") as src:
    print(src.crs, src.transform, src.bounds)
    print(src.width, src.height, src.count, src.dtypes)
    print(src.nodata, src.scales, src.offsets)
```

### Masking by a study area

Raster and vector geometries must be in compatible CRSs. Use the correct raster mask and preserve NoData:

```python
import geopandas as gpd
import rasterio
from rasterio.mask import mask

area = gpd.read_file("study_area.gpkg")

with rasterio.open("measurement.tif") as src:
    area_in_raster_crs = area.to_crs(src.crs)
    clipped, clipped_transform = mask(
        src,
        area_in_raster_crs.geometry,
        crop=True,
        filled=False,
    )
```

A masked array helps distinguish masked pixels from valid numeric values. Check whether the input geometry extends beyond the raster and whether the output contains valid pixels.

### Reprojection and resampling

Reproject when a raster must align with another grid or a display CRS. Select resampling based on data type:

- **Nearest neighbor:** categorical classes, IDs, masks, and flags.
- **Bilinear or cubic:** continuous surfaces for visualization or analysis when smoothing is acceptable.
- **Aggregation methods:** downsampling continuous data may require a method such as average; categorical downsampling needs a deliberate rule.

Resampling changes pixel values and can affect statistics. Record the method and target grid. Aligning rasters requires a common CRS, transform, resolution, width, and height—not merely matching CRS labels.

### Raster summaries and NoData

Exclude NoData and masked pixels from statistics. Do not treat NoData as zero. Verify valid-value ranges, counts, and masks after processing. If a raster is plotted with a color scale, set the scale using documented physical limits or a stated robust rule; do not hide meaningful extremes without disclosure.

### Raster display

For a quick static map, `rasterio.plot.show` or `matplotlib.imshow` can be useful. Ensure extent and orientation are correct; raw arrays plotted without geospatial extent can be misplaced or vertically flipped. Set colorbar units and label it with the variable and time period.

---

## 6. Interpolation and spatial modeling

Interpolation produces estimates between observations; it does not create new measurements. Use it only when:

- The variable is meaningfully spatially continuous at the chosen scale.
- Sampling locations cover the region sufficiently.
- The method’s assumptions are reasonable.
- The result can be validated, ideally with spatially appropriate cross-validation.
- Uncertainty or prediction error can be communicated.

Methods may include inverse distance weighting, kriging, or scientifically specified process models. The appropriate choice depends on the variable, sampling design, spatial structure, barriers, and intended use.

Common errors:

- Extrapolating far beyond sampled locations without marking it.
- Treating nearby observations as independent when spatial autocorrelation matters.
- Ignoring coastlines, watersheds, elevation, or other meaningful barriers.
- Choosing parameters solely because the output “looks smooth.”
- Evaluating a model using random train/test splits when spatial separation is important.
- Mapping a prediction without uncertainty or sample-density context.

Expected outputs should distinguish observed data, predictions, and uncertainty. Verify predictions against held-out or otherwise appropriate observations, inspect residuals and spatial patterns, and mark unsupported areas.

---

## 7. Cartographic design for monitoring maps

### Visual hierarchy

A map should make its main message easy to find. Use a clear order:

1. The environmental variable or message.
2. The geographic context.
3. Important secondary information.
4. Data source, date, CRS, method, and caveats.

Include, where relevant:

- Descriptive title and time period.
- Legend with units and meaningful class labels.
- Scale bar for maps where scale is meaningful.
- North arrow only when orientation is not obvious or needed.
- Data sources, processing notes, and required attribution.
- Inset map for a small or distant area of interest.
- NoData or unsampled-area explanation.

Avoid decorative elements that compete with the data. Ensure labels, symbols, and boundaries remain legible at the final output size.

### Color and classification

Choose color schemes that match the variable:

- **Sequential:** ordered low-to-high quantities.
- **Diverging:** values with a meaningful central reference, such as zero or a standard.
- **Categorical:** distinct classes without numeric order.

Use a perceptually ordered palette where possible. Check color-vision accessibility, grayscale legibility, and contrast against the background. Do not imply a meaningful midpoint where none exists.

Choose classification based on the purpose:

- **Fixed thresholds:** regulatory or operational categories; keep boundaries consistent across maps and time.
- **Equal interval:** simple, interpretable ranges; can produce imbalanced counts for skewed data.
- **Quantiles:** similar counts per class; class values differ between datasets and may hinder comparison.
- **Natural breaks:** data-dependent groupings; not automatically suitable for comparing different time periods.
- **Continuous scale:** useful for dense raster surfaces when the audience can interpret the scale.

For time-series comparisons, use consistent class breaks, color limits, and map extent unless changing them is explicitly part of the analysis. Document any clipping, transformation, or robust color scaling.

### Symbols and overplotting

For monitoring sites:

- Size symbols based on a clearly defined quantity only when area scaling is handled correctly.
- Use outlines to preserve visibility over varied backgrounds.
- Avoid using both size and color to encode unrelated variables without a clear legend.
- Address overlapping points through aggregation, clustering, transparency, or a large-scale inset. Do not jitter locations unless the map explicitly indicates that the displayed positions are displaced.

### Basemaps and attribution

A basemap can provide context but must not overpower measurements. Check licensing, attribution requirements, network availability, and reproducibility before using online tiles. For offline or publication workflows, prefer suitable local reference data or cache the permitted tiles. Do not treat a web map’s visual alignment as proof that the data CRS is correct.

---

## 8. Static map implementation pattern

A simple point-observation map using GeoPandas and Matplotlib:

```python
import matplotlib.pyplot as plt
import geopandas as gpd

# sites should already contain a numeric field named "result".
# Choose a CRS appropriate for the map extent and analysis.
map_crs = "EPSG:26910"  # Example only
sites_map = sites.to_crs(map_crs)
boundary_map = boundaries.to_crs(map_crs)

fig, ax = plt.subplots(figsize=(10, 8), constrained_layout=True)

boundary_map.plot(
    ax=ax,
    facecolor="#f4f3ef",
    edgecolor="#555555",
    linewidth=0.7,
)

sites_map.plot(
    ax=ax,
    column="result",
    cmap="viridis",
    markersize=24,
    edgecolor="white",
    linewidth=0.35,
    legend=True,
    legend_kwds={"label": "Measured concentration (units)"},
    missing_kwds={"color": "lightgray", "label": "Missing result"},
)

ax.set_title("Monitoring results — stated sampling period")
ax.set_axis_off()

fig.savefig("monitoring_map.png", dpi=300, bbox_inches="tight")
plt.close(fig)
```

Adapt this pattern rather than using it blindly:

- Confirm the map CRS is suitable for the extent.
- Set consistent value limits and classes for comparisons.
- Add source, date, method, and caveat text.
- Ensure the legend explains units and missing values.
- Check that symbol sizes and boundaries remain legible at final dimensions.
- Close figures in batch workflows to avoid memory growth.

For publication-quality layouts, use separate axes for title, map, legend, and notes where necessary. Save a vector output such as PDF or SVG when appropriate, but check that fonts and transparency render correctly in the target application.

---

## 9. Common failure modes

| Failure | Why it matters | Prevention or correction |
|---|---|---|
| Assigning the wrong CRS | Layers may appear misplaced and measurements become invalid | Identify the source CRS; assign only when known, then reproject |
| Calculating distance or area in degrees | Results are not meaningful linear measurements | Use an appropriate projected CRS with known units |
| Mixing data from different time periods | The map may imply a false spatial comparison | Filter and document dates, sampling period, and aggregation |
| Treating missing or censored values as zero | Biases summaries, trends, and color scales | Preserve distinct status codes and apply documented handling |
| Ignoring quality flags | Unreliable measurements may enter the map | Apply source-specific QA rules and report exclusions |
| Interpolating sparse observations without validation | Creates misleading spatial coverage and apparent precision | Map observations, validate predictions, and show uncertainty/support |
| Resampling categorical rasters bilinearly | Produces invalid class values | Use nearest-neighbor or an explicit aggregation rule |
| Treating raster NoData as zero | Distorts statistics and display | Use masks and correctly interpreted NoData metadata |
| Changing color limits between dates | Apparent change may be only a legend change | Use shared limits or disclose the change |
| Using an unsuitable projection for buffering | Buffer distances may be distorted | Select an appropriate local or regional projected CRS |
| Dropping units or field meaning | Results become difficult to interpret or compare | Carry units and definitions into tables, legends, and metadata |
| Using a point-in-polygon join without checking boundaries | Boundary sites may be omitted or assigned inconsistently | Check unmatched/multiple matches and define a rule |
| Exporting only an image | Analysis is hard to inspect, reuse, or audit | Deliver processed GIS data and metadata where appropriate |
| Letting a basemap dominate the map | Environmental patterns become hard to read | Reduce basemap contrast or omit it |

---

## 10. Validation and verification

Validation should address data, geometry, analysis, and presentation.

### Data validation

- Compare input and output record counts.
- Report excluded rows and reasons.
- Check nulls, duplicates, value ranges, units, and time coverage.
- Confirm expected category values and quality-flag handling.
- Verify that aggregation counts match the source records.

### Spatial validation

- Confirm all layers have defined CRSs.
- Confirm their extents overlap as expected.
- Inspect a sample of transformed coordinates or plot layers together.
- Check geometry validity, empties, and unexpected geometry types.
- Verify joins for unmatched and multiply matched features.
- Check that buffers and area calculations use the intended units.
- Confirm raster masks, pixel dimensions, transforms, and alignment.

### Numeric validation

- Recompute a small sample manually or independently.
- Compare pre- and post-processing summary statistics.
- Verify unit conversions with known reference values.
- Check that classification boundaries assign values as intended.
- Compare raster statistics before and after masking or resampling.
- For modeled surfaces, evaluate error and uncertainty with a suitable validation design.

### Visual validation

Inspect the exported file—not only an interactive notebook display—and check:

- Correct region, orientation, extent, and layer alignment.
- Legible title, legend, labels, units, and source notes.
- Color accessibility and contrast.
- No clipped features, labels, or map furniture.
- No misleading implications of precision, coverage, or time period.
- Consistency between the legend and the values actually displayed.

A useful final test is to have a reader answer, using only the map and its notes: **what is mapped, where and when it applies, what the colors mean, and what important limitations remain?**

---

## 11. Reproducibility and deliverables

Keep source files immutable and use a clear project structure, for example:

```text
project/
  data/
    raw/
    processed/
  outputs/
    maps/
    tables/
  scripts/
  metadata/
```

For each deliverable, record:

- Input filenames, sources, and acquisition dates.
- Processing script or notebook and relevant parameters.
- CRS and units.
- Data filters, QA rules, thresholds, and aggregation definitions.
- Raster resampling or interpolation method, if used.
- Classification and color limits.
- Software and package versions when practical.
- Known limitations and required attribution.

Prefer portable paths and deterministic file names. Avoid relying on undocumented notebook state. Use logging for batch workflows and assertions for critical assumptions.

A useful programmatic check:

```python
assert sites.crs is not None
assert sites.geometry.notna().all()
assert sites.geometry.is_valid.all()
assert "result" in sites.columns
assert sites["result"].dropna().ge(0).all()  # Only if nonnegative values are valid by definition
```

Assertions must encode documented requirements; do not impose arbitrary constraints that remove valid environmental data.

---

## 12. Decision guide

- **Question: Where are samples located?**  
  Map points and study context; do not interpolate unless requested and justified.

- **Question: Which sites exceeded a standard?**  
  Confirm the official threshold and averaging period, classify with fixed limits, and show the applicable time period.

- **Question: How do conditions vary over time?**  
  Define temporal aggregation and coverage, preserve sample counts, and use consistent map scales for comparisons.

- **Question: What is the area-wide condition?**  
  Identify whether the input is an observation network or a defensible spatial model. Do not infer area-wide status from unrepresentative samples without qualification.

- **Question: How much area is affected?**  
  Use raster or polygon area calculations in a suitable equal-area or otherwise appropriate CRS, account for NoData, and document the inclusion rule.

- **Question: Where should more monitoring occur?**  
  Combine coverage, uncertainty, access, and program objectives. Treat the result as a sampling-design aid, not as a direct measurement of environmental condition.

---

## Expected outcome

A successful workflow produces:

1. A map whose CRS, units, time period, data meaning, and limitations are explicit.
2. Processed spatial data that can be inspected and reused.
3. Documented assumptions and methods appropriate to the environmental question.
4. Validation evidence showing that spatial operations, summaries, and display settings are correct.
5. Reproducible outputs that do not overstate what the monitoring data support.