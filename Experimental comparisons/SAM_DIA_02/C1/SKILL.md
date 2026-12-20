# Air-Quality Monitoring Comparisons with Python GIS

## Purpose

Use this skill to compare air-quality measurements across monitoring sites, time periods, gridded products, or spatial areas using Python and GIS methods. The goal is to produce comparisons that are reproducible, spatially sound, temporally aligned, and explicit about data quality and uncertainty.

A comparison is only meaningful when the observations measure compatible quantities over compatible periods. Spatial proximity alone does not establish that two observations are comparable.

## When to use this skill

Apply this skill when asked to:

- Compare pollutant concentrations between monitoring stations or regions.
- Match ground observations to model, satellite, or gridded estimates.
- Assess how well a model or sensor agrees with reference monitors.
- Summarize air quality by neighborhood, administrative area, or other geography.
- Create maps of measurements, differences, trends, or interpolated surfaces.
- Compare conditions before and after an intervention or over multiple seasons.
- Evaluate spatial representativeness or identify nearby stations.

First determine which comparison the user needs. Do not treat a map, a correlation, and an agreement assessment as interchangeable analyses.

## Core concepts

### Measurement compatibility

Before joining or summarizing measurements, establish:

- **Pollutant:** for example, PM2.5, PM10, ozone, or NO₂.
- **Quantity and averaging period:** instantaneous, hourly, daily, or another statistic.
- **Units:** for example, µg/m³ or ppb.
- **Measurement basis:** such as ambient conditions versus standardized temperature and pressure.
- **Instrument and method:** reference, equivalent, low-cost sensor, satellite retrieval, or model output.
- **Quality status:** raw, quality-controlled, validated, or flagged.

Do not combine incompatible averaging periods or units without a documented conversion or aggregation. A unit conversion for gases may depend on temperature and pressure; do not assume a universal conversion between mass and mixing-ratio units.

### Temporal alignment

Comparisons must use the same time basis and compatible intervals. Common issues include:

- Local time versus UTC.
- Daylight-saving transitions.
- Different timestamp conventions (interval start, interval end, or observation time).
- Different averaging windows and reporting schedules.
- Missing or duplicated observations.

For paired comparisons, align observations to an explicitly selected common time interval. Do not use an unrestricted nearest-time join: it can pair measurements from substantially different conditions.

### Spatial compatibility

Coordinate reference systems (CRSs) determine how coordinates and distances are interpreted.

- Assign a CRS only when the source CRS is known; `set_crs()` does not reproject coordinates.
- Use `to_crs()` to transform coordinates from a known source CRS.
- For local distance or area calculations, use a suitable projected CRS, such as an appropriate local UTM zone.
- Use geodesic distance or a geographic-aware method for large extents or cross-zone work.
- Record the CRS used for distance, area, or raster extraction operations.

A station near a grid cell, administrative boundary, or another station may still represent a different environment. Consider land use, elevation, roadside influence, inlet height, and site classification.

### Statistical meaning

- **Correlation** measures co-variation, not agreement. Two datasets can correlate strongly while one is consistently biased.
- **Bias** measures average signed difference under a declared subtraction convention.
- **MAE** and **RMSE** measure typical absolute and squared error, respectively.
- **Spatial interpolation** estimates values between observations; it does not create new measurements.
- **Averaging by area** requires an explicit weighting rule. An unweighted mean of stations is not automatically a population-weighted or area-weighted mean.

## Recommended workflow

### 1. Define the question and comparison unit

Clarify, or state as an assumption:

- Which pollutant and units are in scope?
- What time period and time zone should be used?
- What temporal statistic is required?
- Are the observations to be compared by station, grid cell, site pair, or region?
- Is the goal descriptive comparison, model evaluation, trend analysis, or regulatory assessment?
- What completeness or quality criteria apply?

If a key choice is unspecified, choose a defensible default, state it prominently, and avoid implying that it is a regulatory standard.

### 2. Inspect and preserve source data

Load raw inputs without overwriting them. Inspect:

- Columns, types, units, CRS, date range, row count, and missing values.
- Duplicate station-time records.
- Station identifiers and name changes.
- Coordinate plausibility and missing geometries.
- Quality flags and documented detection limits.
- Whether values are numeric and whether sentinel values (for example, `-9999`) encode missing data.

Keep an audit trail of filters, conversions, exclusions, and aggregation choices.

### 3. Apply quality controls

Use source-specific quality flags and documentation whenever available. Do not silently remove flagged data or infer that every non-null value is valid.

Typical checks include:

- Valid pollutant ranges, using documented thresholds where possible.
- Duplicate records at the intended observation resolution.
- Impossible timestamps or coordinates.
- Negative concentrations, which may be valid for some corrected instrument outputs; do not automatically discard them without method documentation.
- Calibration, maintenance, wildfire, smoke, or exceptional-event flags where relevant.

Report how many records were retained, excluded, or changed and why. Preserve the original value in a separate column if transforming or flagging records.

### 4. Normalize time and units

Convert timestamps to a consistent representation, usually UTC for joining and computation, while retaining local time if local-day summaries are needed. Confirm whether the timestamp marks the start or end of an averaging interval.

Convert units only with a documented conversion. Preserve original units and values, and store converted values and units separately.

### 5. Aggregate and assess completeness

Aggregate to the requested time scale only after documenting how the source observations relate to that scale. For example, compute an hourly mean from sub-hourly values only if the aggregation is appropriate and the completeness rule is defined.

Completeness should be evaluated against the expected schedule, not just the number of non-null rows. Consider:

- Expected sampling frequency.
- Minimum observations per period.
- Whether a period with partial coverage is eligible.
- Whether completeness is calculated per station, pollutant, and time interval.

Do not call an incomplete daily average a full-day average unless the applicable rule permits it.

### 6. Create paired observations or spatial matches

For monitor-to-monitor comparisons, pair by pollutant, aggregation period, and aligned timestamp. For monitor-to-grid comparisons, define whether to sample the containing cell, nearest valid cell, or a neighborhood statistic. Record that choice.

For spatial joins, verify CRS compatibility and inspect ambiguous matches. If a point falls on a polygon boundary or multiple polygons, define and document a tie-breaking rule.

### 7. Analyze and visualize

Use paired metrics for paired observations. Show sample count and time coverage alongside metrics. Where appropriate, stratify by season, hour, concentration range, or site type.

Use maps to show locations, coverage, and spatial patterns, but do not present an interpolated surface as observed data. For temporal comparisons, use time-series plots and residual or difference plots in addition to maps.

### 8. Verify and report

Validate inputs, joins, units, time alignment, spatial operations, and summary statistics. Report:

- Data sources and versions.
- Pollutant, units, averaging period, and time zone.
- CRS and spatial matching method.
- QA/QC and completeness rules.
- Pairing or aggregation rules.
- Number of valid pairs or records.
- Metrics, uncertainty, limitations, and assumptions.
- Whether results are descriptive or intended for a formal evaluation.

## Python implementation guidance

Common packages:

- `pandas`, `numpy`: tabular preparation, time handling, and metrics.
- `geopandas`, `shapely`, `pyproj`: vector geometries, joins, and CRS operations.
- `rasterio`, `xarray`, `rioxarray`: raster and multidimensional gridded data.
- `scipy`, `statsmodels`, `scikit-learn`: statistics, regression, and validation.
- `matplotlib`, `seaborn`, `contextily`: plotting and basemaps.

Record package versions for reproducible production work. Use authoritative input metadata to set CRSs and units.

### Example: normalize times, pair two station series, and calculate metrics

This example assumes both data frames have already been filtered to the same pollutant, compatible units, and the same averaging interval. It also assumes each timestamp identifies the same interval in both sources.

```python
import numpy as np
import pandas as pd

def prepare_series(df, value_col, timestamp_col="timestamp"):
    out = df.copy()
    # Use this when timestamps are timezone-aware or represent UTC.
    # If timestamps are naive local time, localize with the correct source
    # timezone before converting to UTC.
    out[timestamp_col] = pd.to_datetime(
        out[timestamp_col], utc=True, errors="coerce"
    )
    out[value_col] = pd.to_numeric(out[value_col], errors="coerce")
    out = out.dropna(subset=[timestamp_col, value_col])

    # A duplicate key must be resolved using source documentation or an
    # explicit aggregation rule; do not silently keep an arbitrary row.
    return out

a = prepare_series(station_a, "concentration")
b = prepare_series(station_b, "concentration")

# Resolve duplicates before this merge. Pair only exact, aligned intervals.
paired = a[["timestamp", "concentration"]].merge(
    b[["timestamp", "concentration"]],
    on="timestamp",
    how="inner",
    suffixes=("_a", "_b"),
    validate="one_to_one",
)

x = paired["concentration_a"].to_numpy(dtype=float)
y = paired["concentration_b"].to_numpy(dtype=float)
ok = np.isfinite(x) & np.isfinite(y)
x, y = x[ok], y[ok]

if len(x) == 0:
    raise ValueError("No valid paired observations after alignment.")

difference = y - x  # State this convention in the report.
metrics = {
    "n_pairs": int(len(x)),
    "mean_difference_b_minus_a": float(np.mean(difference)),
    "mae": float(np.mean(np.abs(difference))),
    "rmse": float(np.sqrt(np.mean(difference**2))),
    "correlation": (
        float(np.corrcoef(x, y)[0, 1])
        if len(x) > 1 and np.std(x) > 0 and np.std(y) > 0
        else np.nan
    ),
}
```

Do not use this exact join when timestamps represent different interval conventions or sampling schedules. In that case, first resample or aggregate to a documented common interval; if tolerance-based matching is justified, set and report an explicit tolerance and prevent multiple observations from being matched unintentionally.

### Example: create station point geometries and calculate distances

```python
import geopandas as gpd

stations_gdf = gpd.GeoDataFrame(
    stations,
    geometry=gpd.points_from_xy(stations["longitude"], stations["latitude"]),
    crs="EPSG:4326",
)

# Select a suitable projected CRS for the study area before measuring distance.
# Do not use this example CRS blindly for a different location or large region.
local = stations_gdf.to_crs("EPSG:32610")
local["distance_m"] = local.geometry.distance(local.geometry.iloc[0])
```

Choose an appropriate projected CRS for the actual study area. Check that input longitude and latitude are in the expected order and range. For broad geographic extents, prefer geodesic distance or a suitable global method rather than a single local projection.

### Example: nearest-station matching with GeoPandas

```python
import geopandas as gpd

# Both layers must have valid geometries and a known source CRS.
target_projected = targets.to_crs(distance_crs)
stations_projected = stations.to_crs(distance_crs)

matches = gpd.sjoin_nearest(
    target_projected,
    stations_projected,
    how="left",
    max_distance=5000,  # meters only if distance_crs uses meters
    distance_col="distance_m",
)
```

Inspect ties and multiple matches. A nearest station is not necessarily a representative station; use site type, elevation, land use, or other criteria where the question requires them.

### Example: point-in-polygon assignment

```python
points = points.to_crs(polygons.crs)
assigned = gpd.sjoin(points, polygons, how="left", predicate="within")
```

`within` excludes points exactly on polygon boundaries. If boundary cases matter, use an appropriate predicate and a documented tie-breaking rule. Check for duplicated point assignments after the join.

## Methods and when to apply them

### Paired monitor-to-monitor comparison

Use when instruments or sites have observations at matching intervals.

Recommended outputs:

- Number and fraction of eligible paired intervals.
- Mean signed difference with a declared direction (for example, B minus A).
- MAE and RMSE.
- Correlation as a supplementary measure.
- Time series, scatter plot with a 1:1 line, and difference/residual plot.
- Stratification by time, season, site class, or concentration range when justified.

Do not interpret station differences as instrument error unless siting and spatial representativeness are comparable. Nearby stations can experience real gradients.

### Monitor-to-model or monitor-to-grid comparison

Use when estimating model performance or comparing modeled fields with observations.

Decide whether to:

- Sample the containing grid cell.
- Interpolate the grid to the monitor location.
- Average a neighborhood around the monitor.
- Compare area-level aggregates.

Each method answers a different question. Account for grid-cell size, temporal averaging, model output time conventions, and station representativeness. Include the number of valid pairs and consider evaluation by season, site type, and concentration range. Avoid tuning and evaluating on the same observations without disclosing it.

### Spatial summaries by area

Use polygon joins to summarize station values or observations within administrative or other regions. Define:

- Which observations and time intervals contribute.
- Whether stations or observations are weighted equally.
- How areas with no monitors are represented.
- Whether the result describes monitor locations or the whole area.

A station average is not necessarily a population exposure estimate. A population-weighted estimate requires suitable population data and an explicit weighting method.

### Spatial interpolation

Use interpolation only when the data density, geography, and intended use support it. Potential methods include:

- Nearest neighbor: simple and transparent, but creates abrupt boundaries.
- Inverse distance weighting (IDW): distance-based and easy to explain, but sensitive to power, neighborhood, and uneven sampling.
- Kriging: models spatial dependence, but requires defensible variogram assumptions and diagnostics.
- Regression or land-use models: can use covariates, but require suitable training data and validation.

Use spatially structured cross-validation when assessing map accuracy. Random train/test splits can overstate performance because nearby locations are correlated. Show monitoring sites and communicate where estimates are weakly supported. Do not extrapolate confidently beyond the sampled domain.

### Trends and before/after comparisons

Time trends can be confounded by seasonality, meteorology, changes in instruments, and changes in site coverage. Consider:

- Seasonal and calendar effects.
- Meteorological adjustment if appropriate and supported by data.
- Consistent-site analyses versus all-site summaries.
- Instrument or method changes and station relocations.
- Autocorrelation and multiple testing.

A before/after difference alone does not establish that an intervention caused a change. Causal claims require a suitable design, such as a justified control group and difference-in-differences assumptions.

## Assumptions to state explicitly

Depending on the analysis, document assumptions about:

- Equivalent pollutant definitions, measurement methods, units, and averaging windows.
- Timestamp interpretation and time-zone conversion.
- Quality flags and completeness thresholds.
- Missing data and duplicates.
- Spatial CRS, distance, and match rules.
- Representativeness of stations for their surroundings.
- Weighting of stations, periods, or areas.
- Interpolation model and spatial validation.
- Whether the result is descriptive, model-evaluation evidence, or a regulatory statistic.

Never imply regulatory compliance or equivalence unless the applicable jurisdiction’s approved procedures, monitoring requirements, and quality-assurance criteria have been followed.

## Common errors and how to prevent them

| Error | Why it matters | Prevention |
|---|---|---|
| Treating longitude/latitude as projected coordinates | Distances and areas can be invalid | Confirm CRS and reproject before planar measurement |
| Using `set_crs()` to transform coordinates | Coordinates remain unchanged | Use `to_crs()` after assigning the correct source CRS |
| Joining local timestamps as if they were UTC | Creates false temporal matches | Localize to the actual source time zone, then convert consistently |
| Pairing observations with unrestricted nearest-time matching | Pairs different air-quality conditions | Aggregate to shared intervals or use an explicit tolerance |
| Comparing different averaging periods | Statistics represent different exposures | Align periods or clearly label the non-equivalence |
| Computing correlation only | Correlation does not measure agreement | Include bias and error metrics plus plots |
| Ignoring duplicate station-time rows | Inflates or distorts counts and averages | Identify and resolve duplicates using source rules |
| Counting records instead of expected samples for completeness | Overstates coverage | Build an expected schedule or use documented completeness rules |
| Treating nearby monitors as interchangeable | Local gradients and siting can dominate differences | Review station metadata, land use, and site classification |
| Averaging stations as if they represent populations | Can misrepresent exposure and coverage | State the estimand and use explicit weighting where needed |
| Interpolating sparse or clustered data without validation | Produces misleadingly smooth maps | Evaluate coverage, use spatial validation, and show uncertainty |
| Silently dropping flags or negative values | Can bias results or erase valid data | Apply documented rules and report exclusions |
| Reporting metrics without sample size or coverage | Hides selection and completeness issues | Report pair counts, period coverage, and filters |

## Verification checklist

Before accepting results, verify all of the following:

### Data and metadata

- Pollutant, units, averaging period, and measurement basis are known.
- Timestamp conventions and time zones are understood.
- Source CRSs are known and geometries appear in plausible locations.
- Quality flags, sentinel values, and duplicate records are addressed.
- Filtering and transformations are reproducible and recorded.

### Temporal processing

- Time ranges are plausible and timestamps parse without unexpected failures.
- Paired records represent the same interval.
- Aggregation and completeness rules match the intended statistic.
- Daylight-saving or local-day handling is intentional where relevant.

### Spatial processing

- Inputs are in compatible CRSs before joins.
- Distance operations use an appropriate projected or geodesic method.
- Join results are inspected for unmatched, duplicated, or ambiguous features.
- Raster extraction handles nodata, grid alignment, and cell selection correctly.
- Maps include useful context without suggesting unsupported precision.

### Statistical results

- Metrics are calculated from valid paired values only.
- The difference direction is explicit.
- Metrics are accompanied by sample count and time coverage.
- Correlation is not presented as proof of agreement.
- Results are inspected for outliers, seasonal patterns, and concentration-dependent error.
- Interpolation or predictive methods use an appropriate validation strategy.

### Reproducibility and communication

- Input sources, analysis choices, software versions, and output units are recorded.
- Key results can be reproduced from the saved workflow.
- Assumptions and limitations are visible in the report or map.
- Conclusions do not exceed what the design and data support.

## Expected outcomes

A well-executed comparison should produce:

1. A documented, quality-controlled set of comparable observations.
2. A clear account of spatial and temporal matching rules.
3. Summary metrics and visualizations suited to the comparison question.
4. Maps that distinguish observations from modeled or interpolated estimates.
5. Explicit coverage, uncertainty, assumptions, and limitations.
6. A reproducible workflow that another analyst can inspect and rerun.