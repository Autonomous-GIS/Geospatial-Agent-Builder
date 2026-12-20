# Python GIS Skill: Air-Quality Monitoring Comparisons

## Purpose

Use this skill to compare air-quality observations from monitoring stations, low-cost sensors, gridded products, satellite-derived estimates, or model outputs using Python and GIS methods. Produce comparisons that are spatially and temporally defensible, reproducible, and explicit about uncertainty and limitations.

The central rule is:

> Compare measurements only after checking that they represent compatible pollutants, units, averaging periods, locations, and times.

A visually convincing map or a high correlation does not, by itself, establish that two datasets agree.

---

## When to use this skill

Apply this workflow when asked to:

- Compare observations from two or more monitoring networks.
- Validate model, satellite, or gridded estimates against ground monitors.
- Compare low-cost sensors with reference instruments.
- Match measurements to nearby stations, locations, polygons, or raster cells.
- Map concentration differences, bias, or spatial patterns.
- Summarize agreement by station, pollutant, period, or geographic area.
- Assess whether a comparison is suitable for scientific or regulatory interpretation.

First establish what the user means by “compare.” It may mean:

1. **Paired measurement agreement** — compare values representing the same place and time.
2. **Spatial proximity** — compare a monitor to nearby monitors or grid cells.
3. **Regional pattern comparison** — compare distributions or spatial patterns over an area.
4. **Exposure or area summaries** — aggregate measurements or estimates to polygons.
5. **Regulatory comparison** — assess against a jurisdiction’s specific standard and prescribed calculation.

These are different analyses and should not be substituted for one another.

---

## Core concepts

### 1. Comparability of measurements

Before analysis, document the following for each dataset:

- Pollutant and measurement method.
- Units and any unit-conversion assumptions.
- Averaging interval, such as hourly, daily, or annual.
- Timestamp convention, time zone, and interval labeling (start, end, or midpoint).
- Location and coordinate reference system (CRS).
- Instrument type, calibration status, and quality flags.
- Data coverage and missing-value conventions.
- Whether values are raw, corrected, modeled, or quality-assured.

Two values can have the same pollutant name and unit but still be incomparable. For example, hourly readings should not be compared directly with daily averages, and a satellite estimate may represent a grid-cell average rather than a point measurement.

Do not convert between mass and mixing-ratio units (for example, µg/m³ and ppb) without the required pollutant molecular weight and, where applicable, temperature and pressure assumptions. Do not assume these conversions are universal.

### 2. Spatial support

A monitoring station is approximately a point measurement, though its inlet and local surroundings affect what it represents. A model or gridded product represents an area or grid cell. A satellite retrieval may have a footprint and retrieval-specific sampling.

Nearest-neighbor matching is often a useful first comparison, but “nearest” does not mean “representative.” Consider:

- Distance between the monitor and the grid-cell center or model site.
- Grid resolution and cell geometry.
- Terrain, elevation, coastlines, land use, and local sources.
- Urban, roadside, industrial, rural, or background setting.
- Whether a monitor falls inside a cell or near a cell boundary.

### 3. Temporal support

A timestamp may label the start or end of an interval. Confirm this before joining datasets. Also confirm:

- Time zone (UTC versus local time).
- Daylight-saving-time handling.
- Whether an observation is instantaneous or interval-averaged.
- Whether timestamps are regularly spaced.
- Whether source data are complete enough to meet a stated completeness rule.

Do not silently round timestamps or aggregate to a coarser interval. State the matching tolerance and aggregation rule.

### 4. Pairing

Agreement metrics require matched observations. Pair records using a defensible rule, such as:

- Exact station ID and timestamp for collocated instruments.
- Nearest time within an explicit tolerance for instruments with slightly offset clocks.
- A spatial match to a defined nearest station or grid cell, combined with a temporal match.
- Aggregated values over the same defined time window when the source resolutions differ.

Retain the match distance, time offset, and number of matched records so the comparison can be audited.

---

## Recommended workflow

### Step 1: Clarify the question and analysis unit

Determine:

- Which datasets and pollutants are being compared?
- Is the comparison intended to be point-to-point, monitor-to-grid, network-wide, or area-based?
- What time period, averaging period, and geographic extent apply?
- Is the goal exploratory, scientific validation, operational monitoring, or regulatory assessment?
- What output is required: metrics, maps, tables, or a reproducible data product?

If essential metadata are unavailable, state assumptions and qualify the result rather than silently inferring them.

### Step 2: Inspect and preserve the source data

Read source files without overwriting them. Preserve original fields and create derived fields for cleaned values, timestamps, coordinates, and quality decisions.

Check:

- Row counts and date ranges.
- Column names and data types.
- Unique station IDs and coordinates.
- Duplicate station-time records.
- Missing, sentinel, or flagged measurements.
- Plausible value ranges and abrupt changes.
- Coordinate validity and CRS metadata.
- Whether timestamps parse unambiguously.

Do not treat zeros, negative values, or large sentinel numbers as missing unless the data documentation supports that decision.

### Step 3: Standardize data

Create consistent fields for:

- Station or site ID.
- Pollutant.
- Measurement value and unit.
- Timestamp, normalized to a clearly declared time basis.
- Longitude and latitude or geometry.
- Quality-control status.
- Averaging period.

Keep raw values alongside cleaned or corrected values. Record all filtering and conversion rules.

### Step 4: Apply quality control transparently

Use source-provided quality flags whenever possible. Common checks include:

- Removing documented invalid or calibration periods.
- Detecting duplicate records.
- Checking impossible coordinates and implausible measurements.
- Reviewing abrupt changes and persistent flat-lines.
- Confirming completeness before computing aggregates.

Do not remove outliers solely because they worsen agreement. Distinguish data errors from genuine high-pollution events, and report excluded records and reasons.

### Step 5: Match in space and time

Choose the matching strategy appropriate to the question. Record the spatial and temporal tolerances. Avoid repeated reuse of a single observation across many comparisons unless that is intentional and accounted for.

### Step 6: Calculate metrics and describe coverage

Report metrics alongside:

- Number of matched pairs.
- Number and proportion of records excluded.
- Date range and matching tolerance.
- Spatial matching distance or grid-cell size.
- Completeness and station coverage.
- Any data transformations.

### Step 7: Map and summarize carefully

Maps should show context relevant to interpretation: monitor locations, match distances, grid resolution, boundaries, and units. Use an appropriate projected CRS for distance or area operations. Do not imply spatial detail finer than the data support.

### Step 8: Validate results and save reproducible outputs

Retain the matching table, processing parameters, software versions where relevant, and a short methods description. Validate counts, units, CRS, and calculations before delivery.

---

## Choosing a comparison method

| Question | Recommended starting method | Important qualification |
|---|---|---|
| Do two collocated instruments agree over time? | Pair by site and time; calculate paired metrics and inspect time series | Check clock offsets, averaging periods, calibration, and data completeness |
| How does a model or grid compare with monitors? | Sample the corresponding grid cell or use a documented nearest-cell rule, then pair in time | Grid-cell averages and point measurements have different spatial support |
| How do nearby monitoring sites compare? | Use projected distances and a stated maximum distance; stratify by site type | Nearby sites may represent different microenvironments |
| What are regional spatial patterns? | Compare maps or area summaries on a common grid and common time period | Pattern similarity is not the same as pointwise agreement |
| What is a polygon-level summary? | Use a stated aggregation method and distinguish monitor density from spatial coverage | A simple average of stations is not necessarily a population- or area-weighted estimate |
| Where are concentrations between monitors? | Interpolate only when scientifically justified and supported by data | Interpolation creates estimates, not observations; quantify uncertainty and validate independently |
| Does a result meet a legal standard? | Apply the jurisdiction’s specified metric, completeness rules, and methods | Generic statistics are not a regulatory determination |

---

## Spatial methods

### Coordinate systems and distance

- Geographic coordinates such as longitude and latitude are angular units. Do not calculate Euclidean distances in degrees.
- Reproject to a suitable local projected CRS for distance and area calculations.
- For broad or multi-zone regions, choose a projection suited to the extent or use geodesic distance methods.
- Confirm that both datasets use the intended CRS before spatial operations.

Example:

```python
import geopandas as gpd

monitors = gpd.read_file("monitors.geojson")
sites = gpd.read_file("sites.geojson")

if monitors.crs is None or sites.crs is None:
    raise ValueError("Input CRS is missing; identify it from source metadata.")

# Use an appropriate local projected CRS for the study area.
analysis_crs = "EPSG:32618"  # Example only; select for the actual location.
monitors_m = monitors.to_crs(analysis_crs)
sites_m = sites.to_crs(analysis_crs)

nearest = gpd.sjoin_nearest(
    monitors_m,
    sites_m,
    how="left",
    max_distance=5000,       # Example tolerance in projected CRS units.
    distance_col="distance_m",
)
```

`max_distance` uses the units of the projected CRS. Verify the output CRS units and inspect ties or multiple candidates. A nearest-site result is a geometric match, not proof of environmental comparability.

### Point-in-polygon and buffer analysis

Use spatial joins to assign monitors to administrative areas or land-use zones. Use buffers for explicitly defined proximity questions, not as a substitute for understanding a monitor’s representativeness.

For area-based summaries, document:

- Whether boundaries are administrative, ecological, or operational.
- Whether observations are weighted equally, by time completeness, area, population, or another justified factor.
- How polygons with no observations are handled.
- Whether point locations on polygon boundaries require special handling.

### Raster sampling

When sampling a raster at monitor locations:

1. Confirm raster CRS, resolution, band meaning, units, nodata value, and timestamp.
2. Transform coordinates into the raster CRS.
3. Choose a cell rule (typically containing cell or nearest cell) and document it.
4. Do not bilinearly interpolate categorical rasters.
5. Consider whether interpolation is appropriate for the raster variable and grid.
6. Check nodata and out-of-extent samples explicitly.

Example for sampling a single raster band:

```python
import numpy as np
import rasterio
from pyproj import Transformer

with rasterio.open("concentration.tif") as src:
    if src.crs is None:
        raise ValueError("Raster CRS is missing.")

    transformer = Transformer.from_crs(
        monitors.crs, src.crs, always_xy=True
    )
    xs, ys = transformer.transform(
        monitors.geometry.x.to_numpy(),
        monitors.geometry.y.to_numpy(),
    )

    samples = np.array(
        [v[0] for v in src.sample(zip(xs, ys))]
    )

    if src.nodata is not None:
        samples = np.where(samples == src.nodata, np.nan, samples)

monitors["raster_value"] = samples
```

This example samples the raster cell at each transformed point. It does not address temporal matching, quality flags, scale factors, offsets, or multiband interpretation; handle these according to raster metadata.

### Interpolation

Methods such as inverse-distance weighting (IDW), ordinary kriging, and splines can be used to estimate spatial fields, but only when appropriate to the pollutant, sampling design, and spatial process.

- **IDW:** simple and transparent; strongly influenced by power and neighborhood settings.
- **Kriging:** models spatial autocorrelation and can provide uncertainty estimates; requires variogram choices and diagnostics.
- **Splines:** can produce smooth surfaces but may overshoot or imply unjustified smoothness.
- **Thiessen/Voronoi allocation:** assigns nearest-station values to areas; does not model a continuous concentration field.

For any interpolation:

- Use a projected CRS with suitable distance units.
- Inspect station spacing and clustering.
- Choose parameters based on validation, not appearance alone.
- Use spatial cross-validation where feasible.
- Map uncertainty or support limitations.
- Mask regions outside the defensible study area.
- Do not present an interpolated surface as if every cell were measured.

---

## Temporal methods

### Resampling and aggregation

Aggregate both datasets to compatible windows before comparing. Use the same:

- Time zone and interval boundaries.
- Window definition and labeling convention.
- Minimum completeness rule.
- Treatment of invalid or missing observations.

For example, a daily average should not be computed from a handful of hourly samples unless the task’s completeness criteria permit it. Regulatory completeness rules vary by pollutant and jurisdiction; do not invent or generalize a legal threshold.

### Nearest-time matching

Use a time tolerance based on sampling cadence and known clock accuracy. Retain the time offset for quality checks.

```python
import pandas as pd

# left and right should already contain compatible station keys,
# normalized timestamps, and comparably defined measurements.
left["time"] = pd.to_datetime(left["time"], utc=True)
right["time"] = pd.to_datetime(right["time"], utc=True)

left = left.sort_values("time")
right = right.sort_values("time")

paired = pd.merge_asof(
    left,
    right,
    on="time",
    by="station_id",
    direction="nearest",
    tolerance=pd.Timedelta("30min"),
    suffixes=("_obs", "_reference"),
)

paired = paired.dropna(subset=["value_obs", "value_reference"]).copy()
```

This example assumes matching station IDs are meaningful. If station identities differ, establish spatial matches first and use a stable matched-site key. If duplicates exist at a site and time, resolve them using documented rules before the join. Confirm that the nearest-time behavior does not reuse records in a way inconsistent with the analysis.

---

## Agreement statistics

For matched pairs, define:

- \(O_i\): observed or reference value.
- \(P_i\): paired product, sensor, or model value.
- \(e_i = P_i - O_i\): error.

Common metrics:

- **Mean bias:** \(\mathrm{MB} = \mathrm{mean}(P_i - O_i)\). Positive values indicate overestimation under this sign convention.
- **Mean absolute error:** \(\mathrm{MAE} = \mathrm{mean}(|P_i - O_i|)\).
- **Root mean square error:** \(\mathrm{RMSE} = \sqrt{\mathrm{mean}((P_i - O_i)^2)}\).
- **Pearson correlation:** measures linear association, not agreement.
- **Median bias / median absolute error:** less sensitive to extreme errors.
- **Relative or normalized metrics:** useful only when denominators are meaningful and safely nonzero.

Always state the sign convention and units. Do not rely on correlation alone: a product can correlate strongly while having substantial systematic bias.

Example:

```python
import numpy as np
from scipy.stats import pearsonr

def comparison_metrics(observed, predicted):
    obs = np.asarray(observed, dtype=float)
    pred = np.asarray(predicted, dtype=float)

    valid = np.isfinite(obs) & np.isfinite(pred)
    obs, pred = obs[valid], pred[valid]

    if len(obs) == 0:
        return {"n": 0}

    error = pred - obs
    result = {
        "n": int(len(obs)),
        "mean_bias": float(np.mean(error)),
        "median_bias": float(np.median(error)),
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error ** 2))),
    }

    # Correlation is undefined for constant arrays or fewer than two pairs.
    if len(obs) >= 2 and np.std(obs) > 0 and np.std(pred) > 0:
        result["pearson_r"] = float(pearsonr(obs, pred).statistic)
    else:
        result["pearson_r"] = np.nan

    return result
```

For normalized metrics, check the denominator and explain its interpretation. Avoid dividing by observed values that can be zero or near zero. When concentrations are low, percentage error can become unstable and misleading.

### Stratification and uncertainty

Calculate overall results and, where relevant, stratify by:

- Station or site type.
- Pollutant and concentration range.
- Season, hour of day, or episode type.
- Distance to matched grid cell or site.
- Urban/rural, roadside/background, or other justified categories.

Measurements from the same station and adjacent times are not independent. Avoid interpreting confidence intervals based on random row-level resampling as if every observation were independent. Use station-, day-, or block-based resampling when estimating uncertainty, and describe the resampling unit.

---

## Implementation guidance

### Useful Python tools

- `pandas`: tabular cleaning, time-series handling, joins, and aggregation.
- `geopandas` and `shapely`: vector geometries and spatial joins.
- `pyproj`: coordinate transformations and geodesic operations.
- `rasterio`: raster metadata, sampling, masking, and reprojection.
- `xarray`: labeled multidimensional grids and time-varying model products.
- `numpy` and `scipy`: numeric calculations and statistical summaries.
- `matplotlib` or `seaborn`: plots and diagnostic charts.

Check package versions and file metadata when results depend on CRS handling, raster nodata behavior, or time-zone parsing.

### Recommended data design

Keep a tidy comparison table with one row per matched pair and fields such as:

- `site_id`
- `pollutant`
- `time`
- `observed`
- `predicted`
- `units`
- `time_offset`
- `distance_m`
- `quality_status`
- `source_ids` or provenance fields

Keep source records and comparison records separate. Store matching parameters and exclusion reasons in a methods log or metadata file.

### Recommended plots

Use plots that expose different failure modes:

- Time-series overlays for timing, missingness, and episode response.
- Scatterplots with a 1:1 line for scale and bias.
- Residual-versus-concentration plots for concentration-dependent error.
- Residual-versus-time plots for drift or seasonal structure.
- Histograms or density plots for distribution differences.
- Maps of stations, matched distances, or errors.
- Bland–Altman-style plots when appropriate for paired method comparison.

Show sample counts and units. Avoid using a fitted trend line as a substitute for a 1:1 agreement line.

---

## Common errors and how to avoid them

1. **Comparing incompatible averaging periods**  
   Align intervals or aggregate both datasets consistently. State the aggregation and completeness rules.

2. **Ignoring time zones or daylight saving**  
   Normalize timestamps deliberately, preferably to UTC for joins, while preserving the original time convention for reporting.

3. **Treating missing or flagged values as real measurements**  
   Consult metadata and quality flags. Preserve source values and document exclusions.

4. **Calculating distances in longitude and latitude degrees**  
   Use a suitable projected CRS or geodesic distance calculations.

5. **Assuming the nearest point is representative**  
   Review site setting, terrain, land use, distance, and spatial support.

6. **Sampling the wrong raster band or ignoring scale factors**  
   Inspect band descriptions, units, nodata, scale, and offset metadata.

7. **Joining on rounded timestamps without checking offset**  
   Use an explicit tolerance and retain the time difference.

8. **Allowing duplicate station-time rows to create many-to-many joins**  
   Detect duplicates and decide how to aggregate, select, or flag them before matching.

9. **Reporting correlation as accuracy**  
   Include bias and error metrics, and inspect paired plots.

10. **Using percent error near zero**  
    Use absolute metrics or a defensible normalization and explain the limitation.

11. **Overinterpreting interpolated surfaces**  
    Distinguish measured from estimated values, validate spatially, and communicate uncertainty.

12. **Claiming regulatory compliance from generic statistics**  
    Apply the relevant jurisdiction’s exact pollutant-specific metric, completeness rules, and approved methods.

13. **Ignoring dependence among observations**  
    Account for repeated measurements at the same station when making inferential claims.

14. **Changing the dataset without recording the change**  
    Keep a processing log, preserve source data, and make exclusions and conversions reproducible.

---

## Verification checklist

Before reporting results, verify:

### Data and metadata
- [ ] Pollutant, units, averaging period, and measurement meaning are documented.
- [ ] Timestamp convention and time zone are understood.
- [ ] CRS is defined and correctly applied to every spatial layer.
- [ ] Missing values, flags, duplicates, and sentinel values were checked.
- [ ] Any unit conversions or corrections are justified and recorded.

### Matching
- [ ] Spatial and temporal matching rules are explicit.
- [ ] Distances and time offsets are retained and plausible.
- [ ] The matched-pair count agrees with the join logic.
- [ ] Duplicate matches and unintended record reuse were checked.
- [ ] Coverage and excluded-record counts are reported.

### Calculations
- [ ] Metrics were calculated from finite, correctly paired values.
- [ ] Metric units and bias sign convention are stated.
- [ ] Correlation is not presented as a measure of agreement.
- [ ] Normalized metrics have valid denominators.
- [ ] Aggregation and completeness rules are consistent across datasets.

### GIS outputs
- [ ] Spatial operations used an appropriate CRS.
- [ ] Raster CRS, band, units, resolution, and nodata handling were checked.
- [ ] Maps distinguish observations from model or interpolated estimates.
- [ ] Map scale and precision do not imply unsupported spatial detail.

### Reproducibility and interpretation
- [ ] Key processing parameters and software assumptions are recorded.
- [ ] Results are consistent with a sample of manually inspected records.
- [ ] Time-series and residual diagnostics were reviewed.
- [ ] Uncertainty, data limitations, and scope are stated.
- [ ] Regulatory conclusions, if requested, use the applicable official procedure.

---

## Expected outputs

A defensible comparison usually includes:

1. A matched-pair table with observed and comparison values, timestamps, site identifiers, and match diagnostics.
2. A summary table with sample counts and selected agreement metrics.
3. Diagnostic plots, such as time series, scatterplots, and residual plots.
4. A map showing the monitoring network and relevant spatial matches or comparison results.
5. A concise methods note stating data sources, filtering, time and spatial matching rules, units, assumptions, and limitations.
6. Reproducible code or processing steps sufficient to regenerate the outputs.

If the data do not support a valid comparison, explain why, identify the missing information or incompatibility, and recommend the minimum additional information or processing needed.