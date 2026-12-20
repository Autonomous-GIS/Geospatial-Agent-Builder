---
name: air-quality-evidence-gis
description: Interpret, quality-check, analyze, and communicate air-quality evidence with Python GIS. Use for monitor, sensor, satellite, emissions, population, and health-related spatial analyses; temporal aggregation; exposure mapping; and evidence review.
---

# Python GIS for Air-Quality Evidence Interpretation

## Purpose

Use this skill to produce reproducible, appropriately qualified interpretations of air-quality data in a spatial context. The goal is to describe what the evidence supports—not to turn a map, association, or modeled surface into a stronger claim than the data justify.

This skill applies to regulatory monitoring data, low-cost sensors, satellite products, emissions inventories, modeled concentrations, and geographic or population data. These sources measure or represent different things; do not treat them as interchangeable.

## Operating principles

1. **Define the question before choosing the method.** Specify pollutant, metric, period, geography, population, and intended inference.
2. **Preserve provenance and meaning.** Retain source identifiers, units, averaging periods, quality flags, and processing history.
3. **Harmonize before comparing.** Resolve units, time zones, temporal definitions, coordinate systems, and geographic boundaries.
4. **Separate measurement from estimate.** Label observations, interpolations, satellite-derived estimates, model outputs, and proxy indicators distinctly.
5. **Report uncertainty and limitations.** A spatially precise map does not necessarily imply precise exposure estimates.
6. **Avoid causal overstatement.** Descriptive patterns and ecological associations do not establish individual exposure or health effects.

## 1. Frame the analysis

Before processing data, record:

- **Decision or question:** What needs to be compared, mapped, or evaluated?
- **Pollutant:** For example, PM₂.₅, PM₁₀, NO₂, O₃, SO₂, or CO.
- **Metric:** Raw observation, hourly mean, daily mean, daily maximum 8-hour mean, annual mean, exceedance count, or another defined statistic.
- **Period:** Start and end dates, time zone, seasons, and whether the period is complete.
- **Spatial unit:** Monitor, grid cell, census area, administrative boundary, or study region.
- **Evidence type:** Observed concentration, modeled concentration, emissions, satellite proxy, or health outcome.
- **Intended inference:** Description, comparison, screening, exposure estimation, trend, or causal analysis.
- **Applicable standard:** Jurisdiction, pollutant-specific statistic, averaging period, version, and effective date.

Keep the analysis metric separate from any regulatory or health threshold. A threshold applies only when its jurisdiction, pollutant, averaging period, and statistic match the data being evaluated.

## 2. Understand the evidence

### Monitoring observations

Regulatory monitors are typically quality-controlled but may be sparse and deliberately located for particular monitoring objectives. They are point measurements, not direct measurements of every nearby home or neighborhood.

Low-cost sensors may improve spatial coverage but can be affected by calibration drift, humidity, temperature, siting, and sensor-to-sensor variability. Use documented calibration or collocation methods where available. Do not silently merge them with reference monitors.

### Satellite products

Satellite aerosol optical depth (AOD) is a column-integrated measure related to atmospheric particles; it is **not** a direct surface PM₂.₅ measurement. Surface estimates often depend on models, meteorology, and ground-monitor calibration. Check product version, retrieval flags, spatial resolution, overpass timing, cloud screening, and validation.

### Models and interpolated surfaces

A modeled concentration or interpolated surface is an estimate conditional on its inputs and assumptions. Record model version, resolution, covariates, time basis, and validation. Do not describe model grid cells as direct observations.

### Emissions inventories

Emissions describe estimated releases, not ambient concentrations or personal exposure. Their spatial patterns depend on source categories, temporal profiles, allocation methods, and inventory completeness. Do not use an emissions map as a substitute for concentration evidence.

### Health and population data

Health outcomes and population counts have their own spatial and temporal definitions, reporting limitations, and confounders. Area-level associations are not evidence that individuals in that area experienced a given exposure or outcome.

## 3. Inspect and quality-check inputs

For each dataset, inspect:

- Provenance, version, download date, license, and metadata.
- Column names, types, pollutant identifiers, site identifiers, units, and averaging period.
- Missing-value codes, invalid or provisional flags, duplicates, and instrument or method changes.
- Timestamp interpretation, daylight-saving handling, time zone, and sampling frequency.
- Coordinate reference system (CRS), coordinate order, spatial resolution, and spatial coverage.
- Geometry validity, boundary vintage, and whether spatial units changed over time.

Convert known missing-value codes to nulls before calculations. Preserve raw values and flags in the source copy. Flag suspicious values for investigation rather than automatically deleting them. Confirm whether a value is physically plausible for that pollutant and unit, but use source-specific QA rules when available.

### Minimal tabular checks

```python
import pandas as pd

df = pd.read_csv("observations.csv")

print(df.shape)
print(df.dtypes)
print(df.isna().sum())
print(df["pollutant"].value_counts(dropna=False))
print(df["unit"].value_counts(dropna=False))

# Check duplicate records using the fields that define a unique observation.
key = ["site_id", "timestamp", "pollutant"]
duplicates = df[df.duplicated(key, keep=False)]
```

A duplicate is not necessarily an error: multiple instruments, methods, or averaging periods can produce records at the same site and time. Investigate the defining keys before removing anything.

## 4. Harmonize units and time

### Units and metrics

- Convert units only when the conversion is valid and documented.
- Preserve the original value, unit, and averaging period alongside any standardized value.
- Do not compare a daily mean to an hourly standard or an annual mean to a short-term threshold.
- Do not treat an AQI value as a concentration. AQI scales and breakpoints are jurisdiction- and version-dependent.
- Some gas conversions between mass concentration and mixing ratio depend on temperature and pressure. Record the assumptions and conditions used.

### Time

Determine whether timestamps are local time, UTC, or another convention. Regulatory daily metrics commonly use local time, but the applicable dataset documentation governs. Daylight-saving transitions can produce days with different numbers of hourly observations. Use a consistent, documented time basis and expected sampling schedule.

When local timestamps are naïve, localize them using the documented source time zone before converting them. Do not assume that `pd.to_datetime(..., utc=True)` correctly interprets naïve local timestamps; it treats them as UTC.

### Aggregation and completeness

Aggregate only after confirming the input frequency and the required definition of the metric. Record:

- Expected and observed sample counts.
- Completeness threshold and its source.
- Whether invalid observations were excluded.
- How partial periods and daylight-saving days were handled.
- Whether the resulting statistic is suitable for comparison with the chosen standard.

Example for a dataset with one valid observation per hour and timestamps already correctly interpreted:

```python
import pandas as pd

df["timestamp"] = pd.to_datetime(df["timestamp"])
df["value"] = pd.to_numeric(df["value"], errors="coerce")

# Keep only records that pass the source's documented QA rules.
valid = df.loc[df["qa_valid"].eq(True)].copy()
valid = valid.dropna(subset=["value"])

valid["date"] = valid["timestamp"].dt.date

daily = (
    valid.groupby(["site_id", "date"], as_index=False)
         .agg(value=("value", "mean"),
              valid_hours=("value", "count"))
)

# This example assumes 24 expected hourly observations per day.
# Define expected counts correctly for the data's time zone and schedule.
daily["completeness"] = daily["valid_hours"] / 24
daily.loc[daily["completeness"] < 0.75, "value"] = float("nan")
```

The example threshold is illustrative, not a universal regulatory rule. Use the governing data protocol or standard. For sub-hourly data, irregular sampling, or time zones with daylight-saving transitions, calculate expected samples from the documented schedule rather than assuming 24 observations.

## 5. Prepare spatial data safely

Use an appropriate projected CRS for distance, area, buffering, and local interpolation. Geographic coordinates in degrees are generally not suitable for planar distance or area calculations. For regional or national work, select a projection appropriate to the area and method; use geodesic calculations if projection distortion is unacceptable.

```python
import geopandas as gpd

sites = gpd.read_file("sites.gpkg")
areas = gpd.read_file("areas.gpkg")

print(sites.crs, areas.crs)

if sites.crs is None or areas.crs is None:
    raise ValueError("A missing CRS must be resolved from authoritative metadata.")

# Reproject one layer to the other's CRS for spatial overlay.
areas = areas.to_crs(sites.crs)

# For distance work, choose a suitable local projected CRS instead.
# Replace the example EPSG code with a documented CRS appropriate to the study area.
sites_metric = sites.to_crs("EPSG:YOUR_LOCAL_METRIC_CRS")
```

Do not assign a CRS to coordinates merely to make a workflow run. `set_crs` declares what existing coordinates mean; `to_crs` transforms coordinates between known CRSs. Use `set_crs` only when the source CRS is known and missing from the file.

Check for invalid geometries, empty features, duplicate site locations, and unmatched spatial joins. Record the boundary vintage and any changes to geographic definitions.

## 6. Choose a spatial method that matches the question

### Monitor-to-area assignment

Use a spatial join, containment rule, or nearest-monitor assignment when the question is explicitly about assigning a monitor to a geographic unit or finding a nearby monitor. Nearest-monitor assignment is a convenience or screening method, not an estimate of the area’s actual concentration. Set and report a defensible maximum distance.

```python
# Both layers should be in a suitable projected CRS for distance-based joins.
areas_m = areas.to_crs("EPSG:YOUR_LOCAL_METRIC_CRS")
sites_m = sites_metric

nearest = gpd.sjoin_nearest(
    areas_m,
    sites_m[["site_id", "geometry"]],
    how="left",
    max_distance=10_000,  # metres; choose and justify for the study
    distance_col="distance_m",
)
```

Check unmatched areas and the distribution of assigned distances. A large or uneven distance can make comparisons misleading.

### Buffers and proximity

Use buffers to answer a proximity question, such as how many people live within a specified distance of a source or monitor. A buffer is not a plume, exposure zone, or concentration surface. Explain why the distance was chosen and consider sensitivity to alternative distances.

### Point-in-polygon and areal summaries

Use point-in-polygon joins to assign observations to areas when the point location and area definitions support that interpretation. Check points on boundaries and overlapping polygons. Do not assume an area mean represents every resident or location within the area.

### Raster sampling and zonal statistics

Use raster sampling to extract modeled or remotely sensed values at locations, and zonal statistics to summarize raster cells within polygons. Verify raster CRS, resolution, cell alignment, nodata handling, scale factors, units, and whether cells represent area averages or point estimates. Report the summary statistic and weighting method. Be cautious when a polygon is smaller than the raster cell size.

### Interpolation

Consider IDW, kriging, or another interpolation only when monitor coverage, spatial structure, and the intended use justify it. Interpolation assumes a spatial process that can be estimated from the observed locations; it does not create new measurements.

- Examine monitor density, spatial clustering, and barriers or gradients.
- Avoid extrapolating far beyond the monitoring network without explicit justification.
- Use spatially blocked cross-validation where feasible; random folds can overstate performance when nearby sites occur in both training and test sets.
- Report prediction error and uncertainty, not just a colored surface.
- Compare against a simple baseline and assess sensitivity to method and parameters.

Use land-use regression or other covariate-based models only with suitable training data, defensible predictors, and validation. A visually plausible surface is not evidence of predictive accuracy.

### Satellite-to-surface estimates

Use a validated, documented product or model when estimating near-surface concentrations from satellite data. Account for temporal sampling, missing retrievals, cloud and quality masks, vertical mixing, meteorology, and ground validation. State clearly whether the result is a satellite proxy or a surface-concentration estimate.

## 7. Analyze trends and comparisons carefully

### Descriptive summaries

For each reported summary, state pollutant, metric, time period, unit, completeness rule, spatial unit, and number of contributing sites or observations. Distinguish between:

- Averages across observations.
- Averages across sites.
- Population-weighted averages.
- Area-weighted averages.
- Counts or percentages of exceedances.

These quantities answer different questions and can produce different rankings.

### Trends

For temporal trends, verify consistent data coverage and monitoring methods over time. Changes in sites, instruments, calibration, completeness, and missingness can mimic trends. Consider seasonality, autocorrelation, meteorology, and changing spatial coverage. Use a trend method appropriate to the data and explain its assumptions. Do not interpret a trend test’s statistical significance as evidence of a large or practically important change.

### Comparisons with standards

Before counting exceedances or classifying areas, confirm that the standard’s:

- Jurisdiction and version are correct.
- Pollutant and unit match.
- Averaging period and statistic match.
- Completeness and exceptional-event rules are handled appropriately.

If any of these are unknown, present the comparison as provisional or avoid making a compliance claim.

### Health or inequity interpretation

If relating air quality to health or demographic data:

- Align geographic boundaries and time periods.
- Distinguish concentration from personal exposure.
- Identify ecological inference, confounding, exposure misclassification, and population mobility as limitations.
- Use appropriate population denominators and avoid interpreting raw case counts as risk.
- Do not claim causation from a cross-sectional spatial overlay or correlation.

## 8. Implementation and reproducibility

Use explicit, documented transformations. Keep raw inputs immutable and write derived outputs to separate files. Store key parameters—time zone, metric definition, completeness rule, CRS, interpolation settings, and thresholds—in code or a configuration file.

A reproducible workflow should retain:

- Input filenames, versions, access dates, and checksums when practical.
- Processing code and software/library versions.
- Source QA flags and records excluded at each step.
- CRS and unit transformations.
- Aggregation and completeness rules.
- Model parameters, validation procedure, and uncertainty outputs.
- Output metadata, limitations, and intended interpretation.

Use descriptive field names that distinguish values such as `observed_pm25`, `modeled_pm25`, `daily_mean`, and `annual_mean`. Avoid naming an estimate simply `concentration` when its origin is unclear.

## 9. Common errors to prevent

| Error | Why it matters | Prevention |
|---|---|---|
| Comparing unlike averaging periods or units | The comparison is not meaningful | Match pollutant, unit, metric, and period before analysis |
| Treating AQI as concentration | AQI is a scaled index, not a physical concentration | Preserve the AQI definition and do not substitute it for concentration |
| Treating monitors as representative of whole areas | Point measurements may not characterize spatial variation | Describe monitor locations and representativeness limits |
| Calling nearest-monitor assignment “exposure” | Proximity does not establish concentration or personal exposure | Label it as assignment or screening and report distances |
| Interpolating sparse or clustered sites without validation | The surface may be misleading, especially away from monitors | Assess coverage, use spatial validation, and map uncertainty |
| Treating AOD as surface PM₂.₅ | AOD measures a column property and requires additional inference | Describe the product and the estimation steps |
| Calculating distances or areas in degrees | Results have unsuitable or misleading units | Reproject to an appropriate CRS or use geodesic methods |
| Misreading naïve timestamps as UTC | Dates and daily metrics may shift | Resolve the source time zone before converting or aggregating |
| Ignoring completeness and QA flags | Summaries may be biased or non-comparable | Apply documented validity rules and report coverage |
| Deleting outliers automatically | Valid episodes or extremes may be removed | Investigate flags, instruments, context, and source documentation |
| Using area averages as individual exposure | This creates ecological and exposure misclassification errors | State the geographic scale and avoid individual-level claims |
| Claiming causality from spatial overlap or correlation | Confounding and alternative explanations remain | Use cautious language and appropriate causal study designs |
| Treating map appearance as validation | Cartographic smoothness does not prove accuracy | Validate numerically and inspect independent evidence |

## 10. Verification and quality assurance

Before accepting results, verify the following.

### Data and transformations

- Input and output row counts are plausible, and exclusions are documented.
- Unique keys are understood; duplicates and missing values are reviewed.
- Units and averaging periods are consistent across comparisons.
- Time zone, date boundaries, expected sampling, and completeness calculations are checked.
- CRS is known, transformations are appropriate, and distance or area units are correct.
- Spatial joins have expected matches; unmatched features and boundary cases are inspected.
- Raster nodata, scale, resolution, and alignment are handled correctly.

### Analytical results

- Recompute a small sample manually or with an independent method.
- Compare summaries with an authoritative source or published benchmark where available.
- Check that trends or spatial patterns are not driven solely by missingness, a site change, or one extreme value.
- For models, use appropriate validation data and report bias and error measures.
- For interpolation, inspect prediction errors by location and avoid unsupported extrapolation.
- Run sensitivity checks for consequential choices such as period, completeness threshold, buffer distance, spatial unit, or model settings.

### Maps and communication

- Legends include units, metric, period, and whether values are observed or estimated.
- No-data areas are distinguishable from zero or low concentration.
- Class breaks do not imply thresholds that were not applied.
- Spatial resolution and monitor locations are visible or described where relevant.
- Captions state key limitations and avoid implying precision or causality beyond the evidence.

## 11. Expected outputs

A sound analysis generally produces:

1. A clear question and documented metric definition.
2. A cleaned, harmonized dataset with provenance and QA status retained.
3. A spatial output whose values are explicitly labeled as observations, estimates, or proxies.
4. Summary statistics or maps with units, time period, completeness, and method stated.
5. Validation or sensitivity results proportional to the analytical complexity.
6. A short interpretation that separates supported findings from limitations and unresolved uncertainty.

## 12. Reporting language

Prefer:

- “The available monitors recorded higher annual mean concentrations in…”
- “The modeled surface estimates…; validation error was…”
- “Areas within the selected buffer are closer to the source, but this does not establish individual exposure.”
- “The area-level pattern is consistent with an association; this analysis does not establish causality.”
- “Satellite-derived AOD is used here as an input to a surface-concentration model, not as a direct surface measurement.”

Avoid unsupported claims such as “residents were exposed to,” “the source caused,” or “this area is safe” when the analysis only shows monitor values, proximity, a modeled surface, or an aggregate association.