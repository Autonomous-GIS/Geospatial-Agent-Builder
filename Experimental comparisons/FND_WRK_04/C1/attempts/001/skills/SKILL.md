---
name: python-gis-air-quality-trends
description: Analyze and map temporal trends in air-quality observations and gridded data with Python GIS tools. Use for time-series quality control, spatial aggregation, trend estimation, mapping, and result verification.
---

# Python GIS Skill: Air-Quality Trend Analysis

## Purpose

Use this skill to produce defensible, reproducible analyses of how air pollution changes over time and across space. Treat trend analysis as a combination of:

1. **Measurement review:** determine what was measured, in which units, and with what coverage.
2. **Temporal analysis:** construct comparable time series and estimate trends.
3. **Spatial analysis:** relate observations or gridded estimates to locations and geographic units.
4. **Uncertainty and verification:** test assumptions, quantify uncertainty, and confirm that results are plausible.

A trend is an observed change over time, not necessarily evidence that a particular policy or event caused that change.

## Typical inputs and outputs

### Inputs

- Air-quality observations from monitoring stations, mobile sensors, or modeled products.
- Timestamps, pollutant identifiers, units, quality flags, and station metadata.
- Station locations, administrative boundaries, or a study-area polygon.
- Optional meteorology, emissions, population, elevation, land use, or other explanatory data.

### Outputs

- Documented, quality-controlled data.
- Comparable temporal summaries, such as hourly, daily, or monthly values.
- Trend estimates with units, uncertainty, and analysis period.
- Maps of observations, spatial summaries, or grid-cell trend estimates.
- A record of assumptions, exclusions, software versions, and validation checks.

---

## Core concepts

### Pollutant and measurement definition

Before analysis, identify the exact variable and measurement metric. For example:

- PM₂.₅ or PM₁₀ concentration, often reported in µg/m³.
- Ozone concentration, with the averaging interval and statistic specified.
- NO₂, SO₂, or CO, including whether values are reported as mass concentration or mixing ratio.
- A regulatory or health metric, such as an annual mean or maximum daily 8-hour ozone value.

Do not compare different pollutants, measurement methods, averaging periods, or regulatory metrics as if they were interchangeable. Preserve the original metric and state any transformations. Unit conversions require the relevant assumptions; converting mixing ratios to mass concentration, for example, depends on temperature and pressure.

### Trend, seasonality, and variability

- **Trend:** sustained change over a defined period.
- **Seasonality:** recurring changes within a year, often driven by weather, chemistry, emissions, or human activity.
- **Interannual variability:** changes from year to year that may obscure a long-term trend.
- **Weather normalization:** an effort to estimate changes independent of meteorological variability. This requires suitable meteorological data and a model appropriate to the pollutant and study question.

A trend can differ depending on the period, metric, temporal aggregation, and treatment of seasonality. Always report these choices.

### Spatial support and representativeness

A monitoring station measures conditions at a particular location and spatial scale. It may not represent an entire administrative area or population. A raster cell represents a modeled or interpolated area and is not equivalent to a direct observation.

Describe whether a result represents:

- A station location;
- An average of stations;
- A geographic area;
- A model grid cell; or
- A population-weighted exposure estimate.

Do not describe an area average as population exposure unless population weighting and exposure assumptions have been addressed.

---

## Recommended analysis workflow

### 1. Clarify the question

Establish:

- Pollutant and exact metric.
- Study area and spatial unit.
- Analysis period and time zone.
- Desired temporal scale (hourly, daily, monthly, annual).
- Whether the goal is descriptive trend, comparison between places, regulatory assessment, or weather-adjusted trend.
- Which data sources and quality flags are authoritative.
- How incomplete months or years should be handled.

If key choices are unspecified, make conservative choices, state them, and show how they affect results.

### 2. Inspect and document the data

Check:

- File formats, schemas, row counts, and date ranges.
- Pollutant names, units, and measurement intervals.
- Duplicate observations and duplicated station identifiers.
- Missing, malformed, or timezone-ambiguous timestamps.
- Quality flags, invalid-value codes, and detection limits.
- Station moves, instrument changes, or changes in measurement method.
- Coordinate reference system (CRS), coordinate order, and coordinate plausibility.
- Whether records are observations, summaries, or model estimates.

Never silently treat sentinel values, invalid readings, or below-detection-limit codes as real concentrations. Apply source-specific quality rules and preserve a record of exclusions.

### 3. Apply quality control and assess coverage

Use provider quality flags where available. Screen for implausible values only with documented, pollutant-specific rules. Investigate suspicious values rather than automatically clipping them.

Assess completeness at the analysis interval. A daily mean based on a few hours, for example, may not be comparable to a complete daily mean. Define a minimum coverage threshold before calculating summaries, report it, and test sensitivity to reasonable alternatives.

Do not interpolate missing observations by default. Interpolation can create artificial smoothness and affect estimated trends. If imputation is necessary, justify the method, retain an imputation indicator, and compare results with analyses that exclude imputed values.

### 4. Choose a temporal summary

Select a temporal metric suited to the question and data quality:

- **Hourly:** diurnal patterns and short-term variation; requires careful completeness and time-zone handling.
- **Daily:** daily exposure metrics and episodes; define the daily time convention and completeness threshold.
- **Monthly:** long-term trend analysis with seasonality controls; often a practical balance for routine monitoring.
- **Annual:** broad summaries; sensitive to partial years and hides within-year patterns.

Use consistent time boundaries, time zones, and aggregation rules. For regulatory metrics, follow the relevant official definition instead of substituting a generic mean.

### 5. Estimate trends

Use one or more methods appropriate to the data and assumptions. Report the estimated slope, uncertainty, period, units, and sample size or coverage.

### 6. Perform spatial analysis

Check CRS and spatial support before joining, aggregating, or mapping data. Use appropriate geographic units and avoid implying finer spatial precision than the data support.

### 7. Verify and communicate

Run the checks in **Verification checklist**. Present maps and statistics together with methods, coverage, limitations, and the exact meaning of each result.

---

## Trend methods: selection and use

### Linear regression with seasonal controls

A useful descriptive model for a monthly series is:

\[
y_t = \beta_0 + \beta_1 t + \text{month effects} + \epsilon_t
\]

Here, the trend coefficient \(\beta_1\) is the estimated change per unit of time, while month effects account for recurring seasonality.

**Use when:**

- The outcome is approximately continuous.
- A linear average trend is meaningful over the selected period.
- There are enough observations to estimate seasonal effects.
- You want an interpretable slope in the original concentration units.

**Considerations:**

- Residuals may be autocorrelated, heteroscedastic, or non-normal.
- A linear slope may conceal a breakpoint or nonlinear change.
- Use autocorrelation-robust uncertainty estimates where appropriate.
- A statistically significant slope can still be small in practical or regulatory terms.

### Mann–Kendall test and Sen’s slope

The Mann–Kendall (MK) test assesses monotonic trend without requiring normally distributed observations. Sen’s slope estimates a robust rate of change.

**Use when:**

- A monotonic trend is the relevant question.
- Data are skewed or affected by outliers.
- The time series is sufficiently long and observations are comparable.

**Considerations:**

- Serial correlation can inflate false-positive rates in ordinary MK tests.
- Seasonal MK methods can account for recurring seasonal structure, but require correct season assignment and adequate data.
- Missing observations and irregular sampling require careful handling.
- The test does not establish causation and does not identify a nonlinear trend.
- Report Sen’s slope with its units and period; do not report only a p-value.

Use a documented implementation, such as the `pymannkendall` package, and verify its assumptions and handling of missing data for the selected test.

### Generalized additive models and nonlinear trends

A generalized additive model (GAM) can represent a smooth time trend and seasonal patterns.

**Use when:**

- Exploratory plots or domain knowledge suggest nonlinear change.
- There are enough observations to support a flexible model.
- You can inspect the fitted smooth and avoid overfitting.

Specify the model, smoothing method, and uncertainty. A flexible fit should not be presented as a uniquely determined causal explanation.

### Breakpoint and intervention analysis

Interrupted time-series or change-point methods may be appropriate when a known intervention, instrument change, or abrupt event is under study.

**Use only when:**

- The timing and hypothesized effect are defined.
- There are enough observations before and after the event.
- Other coincident changes and measurement artifacts are assessed.
- The model addresses seasonality and temporal dependence.

A detected breakpoint is not automatically evidence of a policy effect.

### Comparing sites or groups

Do not treat all monthly observations from multiple stations as independent. Options include:

- Estimate trends by station and summarize their distribution.
- Use a panel or mixed-effects model with station-level structure.
- Use clustered or otherwise appropriate uncertainty estimates.
- Include station history and site type where relevant.

Clearly distinguish a trend at a typical site from a trend in the spatial average.

### Spatial trend maps

For gridded or area-based trend estimates:

- Estimate each cell’s trend using a consistent period, metric, and method.
- Screen out cells with inadequate temporal coverage.
- Record the number of observations or valid months per cell.
- Adjust for multiple testing when displaying significance across many cells, for example with a false-discovery-rate procedure.
- Account for spatial dependence when the inference requires it.

A map of unadjusted p-values can produce many apparent “significant” areas by chance. Show slope and coverage as well as significance; do not map significance alone.

---

## Python implementation guidance

### Common Python tools

- **pandas:** tabular cleaning, timestamps, aggregation, time-series construction.
- **GeoPandas:** vector data, CRS management, spatial joins.
- **Shapely:** geometry operations.
- **xarray:** labeled multidimensional gridded data.
- **rasterio / rioxarray:** raster I/O, reprojection, masking, and raster metadata.
- **SciPy / statsmodels:** statistical tests and regression.
- **pymannkendall:** Mann–Kendall family of tests and Sen’s slope.
- **Matplotlib / Seaborn / Cartopy:** plotting and map presentation.

Use a reproducible environment and record package versions. Avoid changing CRS, aggregation rules, or statistical methods implicitly within plotting code.

### Example: monthly aggregation and season-adjusted regression

This example assumes **hourly observations in UTC**, with columns `timestamp`, `site_id`, and `concentration`. Apply source-specific quality control and invalid-value screening before aggregation. The coverage threshold shown is illustrative and must be justified for the data and intended metric.

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

def monthly_site_series(
    df,
    timestamp_col="timestamp",
    site_col="site_id",
    value_col="concentration",
    min_coverage=0.75,
):
    """
    Aggregate quality-controlled hourly UTC observations to monthly means.

    Assumptions:
    - Timestamps are timezone-aware UTC or represent UTC consistently.
    - Observations are nominally hourly.
    - Duplicate timestamps have been resolved according to source rules.
    - `min_coverage` is an illustrative completeness threshold.
    """
    data = df[[timestamp_col, site_col, value_col]].copy()
    data[timestamp_col] = pd.to_datetime(data[timestamp_col], utc=True)
    data[value_col] = pd.to_numeric(data[value_col], errors="coerce")
    data = data.dropna(subset=[timestamp_col, site_col, value_col])

    data["month"] = data[timestamp_col].dt.to_period("M")

    grouped = (
        data.groupby([site_col, "month"], observed=True)[value_col]
        .agg(mean="mean", n="count")
        .reset_index()
    )

    grouped["expected_hours"] = (
        grouped["month"].dt.days_in_month * 24
    )
    grouped["coverage"] = grouped["n"] / grouped["expected_hours"]

    # Use month start as the representative timestamp.
    grouped["date"] = grouped["month"].dt.to_timestamp()

    # Preserve rejected months for coverage review; mark their mean missing.
    grouped.loc[grouped["coverage"] < min_coverage, "mean"] = np.nan

    return grouped


def seasonal_linear_trend(monthly_df):
    """
    Fit a linear trend with calendar-month effects and HAC standard errors.

    Returns the trend in concentration units per year.
    Requires an adequate, reasonably regular monthly series.
    """
    d = monthly_df.dropna(subset=["mean", "date"]).copy()
    if len(d) < 36:
        raise ValueError("Use a longer series or justify a shorter analysis.")

    d = d.sort_values("date")
    d["time_years"] = (
        (d["date"] - d["date"].min()).dt.days / 365.2425
    )
    d["calendar_month"] = d["date"].dt.month.astype("category")

    model = smf.ols(
        "mean ~ time_years + C(calendar_month)",
        data=d,
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": 12},
    )

    return {
        "slope_per_year": model.params["time_years"],
        "ci_95": tuple(model.conf_int().loc["time_years"]),
        "p_value": model.pvalues["time_years"],
        "n_months": int(model.nobs),
        "model": model,
    }
```

**Interpretation:** the slope is the estimated linear concentration change per year, adjusted for calendar-month effects. HAC standard errors allow some temporal dependence, but they do not correct a misspecified trend, poor coverage, station changes, or unsuitable lag choice. Inspect residuals and test sensitivity to the analysis period, coverage threshold, and lag assumptions.

This example does not handle daylight-saving local time, irregular sampling, multiple stations in a joint model, or regulatory-specific metrics. Adapt the aggregation and model to the data.

### Example: point-to-area spatial join

Use an appropriate CRS and inspect boundary conditions. A point on a shared boundary may match more than one polygon depending on the predicate and geometry.

```python
import geopandas as gpd

# stations: point GeoDataFrame with a documented source CRS
# regions: polygon GeoDataFrame with a documented source CRS
stations_projected = stations.to_crs(regions.crs)

joined = gpd.sjoin(
    stations_projected,
    regions,
    how="left",
    predicate="within",
)
```

Review unmatched points and points with multiple matches. Resolve them using a documented rule rather than silently dropping or duplicating observations. For distance, area, or buffering operations, use an appropriate projected CRS; do not calculate planar distances or areas directly in longitude/latitude coordinates.

### Raster and gridded data guidance

- Inspect CRS, transform, resolution, units, NoData value, and time coordinates.
- Align grids before cell-by-cell comparisons. Reprojection and resampling can alter values; choose nearest-neighbor for categorical data and a suitable continuous-data resampling method for continuous fields.
- Preserve the distinction between resampling, interpolation, and aggregation.
- Mask to the study boundary only after confirming alignment and understanding partial-cell treatment.
- For area summaries, consider cell area and projection. For population-weighted summaries, align population and pollutant grids and document the weighting assumptions.
- Never assume a raster’s displayed values are in the expected units; inspect metadata and source documentation.

### Optional Mann–Kendall analysis

For a monthly series, use a seasonal MK implementation only when the data are assigned to calendar seasons correctly and its missing-data behavior is understood. Do not simply drop missing months and then treat the remaining values as a complete regular sequence if this changes seasonal positions.

Before applying an MK or seasonal MK test:

1. Confirm that the series has adequate duration and coverage.
2. Plot the series and inspect seasonal structure.
3. Check for serial correlation and consider a method designed for it.
4. Report the test, slope estimator, assumptions, and uncertainty.
5. Treat multiple site or grid-cell tests as a multiple-comparison problem.

---

## Spatial analysis decisions

### Station summaries by administrative area

Use a spatial join to assign stations to regions, then decide what the regional statistic means:

- **Unweighted station average:** represents the average of selected monitors, not necessarily average regional air quality.
- **Area-weighted estimate:** requires a defensible spatial surface or sampling design.
- **Population-weighted estimate:** additionally requires suitable population data, aligned spatial support, and an explicit exposure interpretation.

Report the number of stations per region and inspect whether stations are clustered or concentrated in particular environments.

### Interpolation

Interpolation methods such as inverse-distance weighting or kriging can create continuous surfaces from station data. Use them only when their assumptions are reasonable and the observation network supports the intended spatial resolution.

- Compare predictions with withheld observations using spatially appropriate cross-validation.
- Avoid extrapolating beyond the monitoring network without clear caveats.
- Report prediction uncertainty where available.
- Do not imply that an interpolated surface is equivalent to a validated air-quality model.

For regional air quality, meteorology, terrain, emissions, and chemical processes may make simple distance-based interpolation unsuitable.

### Change in station network

A long-term spatial average can change because stations are added, removed, moved, or reclassified. Check network continuity. Possible strategies include:

- Analyze a stable subset of stations.
- Estimate site-specific trends and summarize them.
- Use a model that explicitly represents station effects and site history.
- Present sensitivity analyses with and without affected stations.

Do not let a changing network masquerade as a temporal change in pollution.

---

## Assumptions and limitations to state

For each analysis, document the relevant assumptions, including:

- Observations are comparable across the selected period.
- Units and averaging intervals are consistent or have been harmonized.
- Quality flags and completeness thresholds are correctly applied.
- Missingness does not create a major unaddressed bias.
- The trend form is appropriate for the period and question.
- Seasonal effects and temporal dependence are adequately handled for the chosen inference.
- Monitoring sites or grid cells represent the intended spatial target.
- CRS, spatial joins, and area calculations are appropriate.
- Changes in instruments, methods, boundaries, or network composition are understood.
- Any weather adjustment or spatial interpolation is validated and interpreted within its scope.

When these assumptions are uncertain, describe the result as conditional and use sensitivity analyses rather than overstating precision.

---

## Common errors and how to avoid them

| Error | Why it matters | Prevention |
|---|---|---|
| Mixing units, averaging periods, or pollutant metrics | Produces invalid comparisons and trends | Standardize and record metric definitions before analysis |
| Treating invalid codes or detection-limit markers as values | Biases summaries and slopes | Apply documented source-specific QA rules |
| Aggregating without a coverage threshold | Partial periods may not be comparable | Define and test a completeness rule |
| Ignoring timezone or daylight-saving behavior | Can shift observations across days or create duplicate/missing hours | Record time conventions; convert consistently; apply correct local-day rules when needed |
| Dropping missing months before seasonal testing | Can assign observations to the wrong season or time position | Preserve the calendar index and use a method that handles missingness |
| Treating serially correlated observations as independent | Understates uncertainty and inflates significance | Inspect residual dependence and use an appropriate model or test |
| Fitting one line across a change in instrument or station location | Confounds measurement changes with pollution changes | Review station histories and analyze stable periods or model changes |
| Pooling stations without accounting for site structure | Creates pseudoreplication or confounds spatial composition with time | Use site-specific or hierarchical/panel methods |
| Using a geographic CRS for area or distance calculations | Produces distorted measurements | Reproject to a suitable CRS for the operation |
| Interpolating sparse stations and presenting a precise surface | Overstates spatial information | Validate interpolation and communicate support and uncertainty |
| Mapping raw p-values from many cells | Produces false discoveries | Use multiple-testing control and show effect size and coverage |
| Interpreting an association as a policy effect | Confuses temporal coincidence with causation | Use a suitable causal design and discuss alternative explanations |
| Comparing a trend to a standard without matching its metric | May produce an invalid regulatory conclusion | Use the relevant official definition, statistic, and averaging period |

---

## Expected outcomes and interpretation

A completed analysis should provide:

- A clear definition of the pollutant, units, metric, place, and time period.
- A quality-controlled time series or spatial dataset with coverage information.
- A trend estimate, such as concentration units per year, or a clearly identified trend test.
- Uncertainty information and a statement of whether the analysis adjusts for seasonality or serial correlation.
- Maps or plots that show the data support, not just the estimated trend.
- A transparent explanation of exclusions, assumptions, sensitivity checks, and limitations.

Interpret the direction, magnitude, uncertainty, and practical meaning together. A positive trend indicates increasing values under the defined metric and model; it does not by itself identify a cause. A nonsignificant result does not prove that no change occurred.

---

## Verification checklist

Before delivering results, verify all of the following:

### Data and time

- [ ] Pollutant, metric, unit, and averaging interval are consistent and documented.
- [ ] Invalid readings, quality flags, duplicates, and timestamp issues were handled explicitly.
- [ ] Analysis start and end dates are correct; partial periods are identified.
- [ ] Coverage is calculated and summarized by site and period.
- [ ] The completeness threshold is documented and sensitivity-tested where consequential.
- [ ] Time zone and day/month boundaries match the intended metric.

### Statistics

- [ ] A time-series plot shows raw or aggregated values, missing periods, and fitted trend.
- [ ] Seasonality and major discontinuities have been inspected.
- [ ] Trend units agree with the time variable; e.g., a slope per year is reported as concentration units/year.
- [ ] Uncertainty estimates match the method and account for important temporal dependence.
- [ ] Results are tested for sensitivity to period, coverage, and influential observations.
- [ ] Multiple testing is considered for collections of site-level or grid-cell tests.
- [ ] Statistical significance is not presented as practical importance or causality.

### GIS and maps

- [ ] Input CRS values are known; reprojections are explicit.
- [ ] Spatial joins have been checked for unmatched and multiply matched points.
- [ ] Areas and distances are calculated in an appropriate projected CRS.
- [ ] Raster alignment, resolution, units, NoData values, and resampling are checked.
- [ ] Map extent, scale, legend units, and temporal period are clear.
- [ ] Mapped spatial detail does not exceed the support of the observations or model.

### Reproducibility and plausibility

- [ ] Code, analysis parameters, data sources, exclusions, and software versions are recorded.
- [ ] Summary values can be reproduced from the retained analysis data.
- [ ] Trends and seasonal patterns are plausible relative to the raw data and known station history.
- [ ] At least one independent check is performed, such as comparison with source summaries, a second trend method, or a stable-station subset.

If a check fails, investigate and document the resolution before drawing conclusions.