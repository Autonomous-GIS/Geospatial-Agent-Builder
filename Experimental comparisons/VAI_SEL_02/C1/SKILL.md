---
name: air-quality-evidence-gis
description: Reusable guidance for Python-based GIS analysis and interpretation of air-quality evidence, including monitoring data, emissions inventories, satellite products, models, exposure estimates, uncertainty, and validation.
---

# Air-Quality Evidence Interpretation with Python GIS

## Purpose

Use this skill to plan, implement, check, and communicate spatial analyses of air quality. The goal is not merely to make a map, but to determine what the evidence supports, what it does not support, and how uncertainty affects the conclusion.

Apply it when working with air-pollution measurements or estimates linked to locations, populations, time periods, or geographic boundaries.

## Core principles

1. **Identify the quantity before analyzing it.** Pollutant concentration, emissions, AQI, modeled exposure, and health outcomes are different quantities.
2. **Match the analysis to the evidence.** A monitor measures conditions at a site; it does not directly measure every location nearby.
3. **Align time, space, units, and definitions before combining datasets.**
4. **Treat uncertainty and representativeness as part of the result**, not as afterthoughts.
5. **Do not infer causation from spatial coincidence alone.**
6. **Make analysis reproducible:** record data sources, versions, filters, assumptions, parameters, and software environment.
7. **Validate intermediate steps as well as the final map or statistic.**

---

## 1. Identify the evidence and its intended use

Before writing code, answer these questions.

### What is the pollutant or indicator?

Common pollutants include:

- **PM₂.₅ and PM₁₀:** particle mass concentration, often reported in µg/m³.
- **Ozone (O₃):** typically reported in ppb or µg/m³; levels vary substantially by time of day and season.
- **Nitrogen dioxide (NO₂), sulfur dioxide (SO₂), carbon monoxide (CO):** often reported as mixing ratios or mass concentrations.
- **Black carbon, ultrafine particles, or speciated particles:** may have different measurement methods and comparability limits.
- **AQI or similar index:** a jurisdiction-specific index derived from pollutant observations or estimates. It is not a concentration and is not necessarily comparable across jurisdictions.

Check the dataset documentation for pollutant definition, measurement method, units, averaging period, detection limits, quality flags, and revision history.

### What kind of evidence is available?

| Evidence | What it can support | Important limitation |
|---|---|---|
| Regulatory or reference monitor | Concentration at a site and supported averaging periods | Sparse network; site may not represent an entire neighborhood |
| Low-cost sensor | Local or supplemental patterns, especially after calibration | Bias, drift, humidity and temperature effects, siting and QA limitations |
| Emissions inventory | Estimated source emissions over a defined period and area | Emissions are not ambient concentration or personal exposure |
| Satellite retrieval | Broad-area column or surface-related proxy, depending on product | Cloud, retrieval, vertical sensitivity, surface conversion, and resolution limitations |
| Chemical transport or statistical model | Spatially or temporally complete estimates under model assumptions | Model error, input dependence, resolution, and possible bias |
| Land-use regression or machine-learning surface | Predicted spatial variation within its training domain | Extrapolation and validation limitations |
| Health or population data | Outcomes or population distribution | Does not alone establish exposure or causation |

Record whether a layer is an observation, estimate, prediction, or administrative summary. Avoid presenting them as interchangeable.

### What decision is the analysis intended to inform?

Examples include describing a trend, identifying possible hotspots for follow-up, comparing population-weighted estimates, evaluating a policy period, or screening an area for additional monitoring. The intended decision affects the required time resolution, spatial resolution, validation, and acceptable uncertainty.

---

## 2. Define the estimand

State exactly what quantity the analysis is meant to estimate. Examples:

- “Annual arithmetic mean PM₂.₅ concentration at valid regulatory monitors.”
- “Population-weighted modeled annual PM₂.₅ for each census tract.”
- “Share of residents living in grid cells above a selected concentration threshold.”
- “Difference in monitor-based seasonal mean NO₂ before and after a specified date.”

Avoid vague estimands such as “air pollution in each neighborhood.” Specify:

- pollutant and metric;
- units and averaging period;
- time window and timezone;
- geographic unit or spatial support;
- population or area weighting, if any;
- exclusions and validity rules;
- whether the value is observed, estimated, or modeled.

Do not choose a threshold without naming its source, version, averaging period, and jurisdiction. A health guideline, regulatory standard, interim target, and AQI breakpoint are not interchangeable.

---

## 3. Recommended analysis workflow

### Step 1: Inventory inputs

For each dataset, document:

- source and download date;
- data version and license;
- geometry or spatial resolution;
- coordinate reference system (CRS);
- time zone and timestamp conventions;
- pollutant, units, and averaging period;
- QA flags and completeness rules;
- known limitations and intended use.

Inspect the data before analysis. Do not assume column names, coordinate systems, units, or field meanings.

### Step 2: Preserve raw data and create a processing log

Keep original files unchanged. Write transformations to new files or tables. Record filtering rules, unit conversions, time aggregation, spatial joins, model parameters, software versions, and random seeds where relevant.

### Step 3: Clean and qualify observations

Apply documented quality flags and completeness rules. Check for duplicate records, impossible values, instrument downtime, detection-limit codes, and anomalous timestamps. Do not silently remove outliers; investigate them and document any exclusion.

### Step 4: Align time

Convert timestamps explicitly to a consistent timezone before aggregation. Distinguish local time from UTC, especially around daylight-saving transitions. Decide whether the target is hourly, daily, seasonal, or annual, and use the relevant official or study-specific completeness criteria.

### Step 5: Align space

Check CRS, geometry validity, spatial resolution, and boundaries. Reproject before planar distance or area calculations. Choose a projected CRS suitable for the study region when measuring distances or areas; do not assume longitude/latitude coordinates are planar.

### Step 6: Analyze using a method appropriate to the evidence

Choose among monitor summaries, spatial joins, interpolation, model-surface summaries, population weighting, or spatial comparisons based on the estimand and data support. Do not use a more complex method just because it is available.

### Step 7: Quantify uncertainty and limitations

Separate measurement uncertainty, sampling uncertainty, model uncertainty, spatial-support mismatch, and uncertainty in population or boundary data where possible. If uncertainty cannot be quantified, describe it explicitly.

### Step 8: Validate and communicate

Check results against source data, known ranges, independent evidence, and alternative reasonable choices. Present the method, caveats, and evidence strength alongside maps and statistics.

---

## 4. Spatial and temporal foundations

### Coordinate reference systems

- Inspect CRS metadata for every spatial input. A missing or incorrect CRS must be resolved from authoritative metadata, not guessed from coordinates alone.
- Use `to_crs()` to transform coordinates; `set_crs()` assigns CRS metadata without transforming coordinates.
- Use a suitable projected CRS for area, distance, buffers, and area-weighted summaries.
- Use an equal-area projection when area comparison is important.
- Keep the original coordinates and document any transformations.

Common error: assigning a projected CRS to longitude/latitude coordinates with `set_crs()` and then treating the values as meters. This changes the interpretation, not the coordinates.

### Spatial support and scale

A point monitor, a satellite pixel, a model grid cell, a census tract, and a person’s daily activity pattern represent different spatial supports. Resampling or aggregating does not remove that mismatch.

Account for:

- grid-cell size and alignment;
- boundary definition and vintage;
- geographic unit size;
- monitor siting and representativeness;
- residential versus daytime population;
- spatial autocorrelation;
- the modifiable areal unit problem (MAUP).

A tract mean does not imply that every resident has that exposure. A monitor inside a tract does not establish the tract-wide mean.

### Time support

An hourly observation, daily maximum, 24-hour average, and annual mean answer different questions. Do not compare values with different averaging periods as though they were equivalent. For cross-source comparison, align time windows and aggregation definitions as closely as possible.

---

## 5. Python implementation guidance

Typical libraries:

- `pandas`, `numpy`: tabular processing and numerical operations.
- `geopandas`, `shapely`, `pyproj`: vector GIS.
- `rasterio`, `rioxarray`, `xarray`: raster and gridded data.
- `scipy`, `scikit-learn`, `statsmodels`: interpolation, modeling, and statistical analysis.
- `matplotlib`, `seaborn`, `contextily`: visualization, with care about basemap interpretation.

Pin versions for reproducible work. Inspect documentation for methods that depend on library versions.

### 5.1 Inspect tabular observations

```python
import pandas as pd

df = pd.read_csv("observations.csv")

print(df.head())
print(df.dtypes)
print(df.isna().sum())
print(df.describe(include="all"))
```

Check that the data dictionary agrees with the actual values. Review unique site identifiers, pollutant names, units, flags, and time formats before filtering.

### 5.2 Parse timestamps and create a documented time aggregation

```python
import pandas as pd

df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
df = df.dropna(subset=["timestamp", "site_id", "concentration"])

# Example: UTC daily mean. Apply dataset-specific QA and completeness rules
# before treating this as a valid daily statistic.
df["date_utc"] = df["timestamp"].dt.floor("D")

daily = (
    df.groupby(["site_id", "date_utc"], as_index=False)
      .agg(
          mean_concentration=("concentration", "mean"),
          n_observations=("concentration", "count"),
      )
)
```

This example does not define a valid daily value. The required number or proportion of observations must come from the measurement program, study protocol, or applicable standard. For local-day statistics, convert to the appropriate local timezone before deriving dates.

### 5.3 Load and reproject monitoring locations

```python
import geopandas as gpd

sites = gpd.read_file("monitor_sites.gpkg")

if sites.crs is None:
    raise ValueError("Site CRS is missing; resolve it from authoritative metadata.")

analysis_crs = sites.estimate_utm_crs()
if analysis_crs is None:
    raise ValueError("Could not estimate a local projected CRS.")

sites_projected = sites.to_crs(analysis_crs)
```

For large or multi-zone study regions, choose a suitable regional CRS deliberately rather than relying on an estimated UTM zone.

### 5.4 Spatially join points to areas

```python
import geopandas as gpd

areas = gpd.read_file("study_areas.gpkg")

if sites.crs is None or areas.crs is None:
    raise ValueError("Both inputs require known CRS metadata.")

areas = areas.to_crs(sites.crs)

joined = gpd.sjoin(
    sites,
    areas[["area_id", "geometry"]],
    how="left",
    predicate="within",
)
```

Inspect unmatched sites, overlapping polygons, and points on boundaries. `within` may omit points exactly on polygon boundaries. Choose the predicate (`within`, `intersects`, or another appropriate rule) intentionally and document it. Resolve duplicate matches when polygons overlap.

### 5.5 Summarize a raster or gridded surface over polygons

For a raster, confirm the variable, units, NoData code, CRS, transform, resolution, and whether values are cell averages, maxima, or another statistic. Use zonal statistics or explicit cell-area weighting as appropriate.

A simple mean of cells intersecting a polygon can be biased when boundary cells are included in full. For accurate area-weighted summaries, account for fractional cell overlap or use a method designed for that purpose. If the raster is geographic, cell areas vary with latitude; do not assume equal-area cells.

### 5.6 Convert units only with explicit definitions

For gases, conversion between mixing ratio (for example, ppb) and mass concentration depends on molecular weight, temperature, pressure, and the conversion convention. Do not apply a universal conversion constant without documenting assumptions. Preserve original values and units alongside converted values.

---

## 6. Selecting spatial methods

### A. Monitor-based summaries

**Use when:** the question concerns observed concentrations at monitoring sites, site trends, or comparisons among sites with adequate temporal coverage.

**Method:** apply documented QA and completeness rules, calculate the required statistic at each site, and report the number of valid observations and temporal coverage.

**Assumptions and limitations:**

- sites and instruments are sufficiently comparable;
- missingness and downtime do not distort the summary;
- the monitoring network represents the target area if area-wide conclusions are made.

**Expected output:** site-level statistics with coverage information, not an automatic continuous surface.

**Common error:** treating the mean of available monitors as a population-weighted or area-wide mean without justification.

### B. Spatial joins and area summaries

**Use when:** assigning sites, events, or grid-cell summaries to administrative or study areas.

**Method:** verify CRS and geometry validity; define boundary behavior; inspect unassigned and multiply assigned records.

**Assumptions:** the chosen spatial unit is meaningful for the question; polygon boundaries and input locations are sufficiently accurate.

**Expected output:** traceable records or summaries linked to named areas.

**Common error:** interpreting an area-level average as an individual exposure or assuming a monitor located in an area represents the whole area.

### C. Interpolation of monitor measurements

Methods include inverse-distance weighting (IDW), ordinary or universal kriging, and other spatial models.

**Use when:** a continuous estimate is needed and monitor coverage, environmental processes, and validation data support the chosen approach.

**Do not interpolate by default.** First consider whether a validated model surface or a simpler monitor summary is more appropriate.

**Key assumptions and checks:**

- observations are temporally aligned;
- the spatial relationship is plausibly represented by the method;
- monitor density supports the chosen resolution;
- predictions outside the observed network are treated cautiously;
- covariates, variograms, and model parameters are justified;
- validation avoids overly optimistic results from spatially clustered train/test splits.

Use spatially blocked or otherwise geographically meaningful cross-validation when evaluating spatial predictions. Report error metrics and prediction uncertainty, not just a visually smooth map. A fine raster output does not mean fine-scale accuracy.

**Expected output:** predictions, a clearly specified prediction grid, validation statistics, and uncertainty information.

**Common errors:** using IDW as if it were evidence of physical dispersion; choosing a high-resolution grid unsupported by monitor density; reporting interpolated values as measurements; validating with random splits that place neighboring sites in both training and test sets.

### D. Satellite products

**Use when:** examining broad spatial or temporal patterns, augmenting sparse monitoring, or using a product specifically validated for the intended pollutant and region.

**Check:** product level, variable definition, units, retrieval version, pixel size, overpass time, cloud and quality filters, vertical sensitivity, surface conversion method, and validation results.

Satellite aerosol optical depth, for example, is not equivalent to ground-level PM₂.₅. A conversion or model may be needed, and its uncertainty must be retained.

**Expected output:** a qualified satellite-derived indicator or estimate with product-specific limitations.

**Common error:** labeling a satellite column measurement as a direct surface concentration.

### E. Model and fused surfaces

**Use when:** a validated model or data-fusion product provides a consistent spatial-temporal estimate suited to the question.

**Check:** training and validation domains, input monitors, model resolution, target statistic, prediction interval or uncertainty fields, and whether the product is independent of the observations used to evaluate it.

If the same monitor data were used to create the surface, comparing that surface against those monitors is not an independent validation.

### F. Population-weighted exposure estimates

A common area- or grid-based estimate is:

\[
\bar{C}_{pop} = \frac{\sum_i P_i C_i}{\sum_i P_i}
\]

where \(C_i\) is the estimated concentration for spatial unit \(i\) and \(P_i\) is the population assigned to that unit.

**Use when:** summarizing modeled or measured concentrations in relation to a specified population distribution.

**Assumptions:** the population data represent the relevant people and time; concentration estimates are spatially appropriate; the allocation of population to cells or areas is defensible.

**Limitations:** this is generally a population-weighted ambient concentration proxy, not personal exposure or inhaled dose. It may not capture commuting, indoor environments, time-activity, age-specific patterns, or indoor infiltration.

**Common errors:** weighting all areas equally when the stated target is population-weighted; combining populations and concentration grids with mismatched resolution or boundaries; interpreting the result as a personal exposure measurement.

### G. Before-and-after or spatial comparisons

A change in concentration after an intervention is not automatically an intervention effect.

**Use when:** comparison groups, time windows, meteorology, seasonality, long-term trends, monitor changes, and relevant co-occurring events can be addressed.

Consider difference-in-differences, interrupted time-series, or other designs only when their assumptions are plausible and checked. Report the study design and residual limitations. Spatial overlap between a source and high concentrations is evidence of association or a reason for investigation, not proof of source attribution.

---

## 7. Air-quality metrics and interpretation

### Concentration and emissions

- **Emissions** quantify releases from sources over time.
- **Ambient concentration** reflects emissions, transport, chemistry, weather, terrain, and other sources.
- **Exposure** depends on where people are and how they encounter pollution.
- **Dose** also depends on factors such as breathing rate and duration.

Do not substitute one for another. An emissions inventory can support source characterization but does not alone establish neighborhood concentration.

### AQI and regulatory comparisons

AQI calculations and categories depend on jurisdiction, pollutant, averaging period, breakpoint table, and applicable rules. Use the official algorithm and breakpoint table for the relevant authority and version. Do not calculate AQI by applying a generic linear conversion to concentration, and do not compare AQI values across jurisdictions without checking comparability.

When comparing concentrations to a standard or guideline:

- identify the pollutant and averaging period;
- identify the jurisdiction and version;
- apply the relevant completeness and form rules;
- distinguish a screening comparison from a formal regulatory determination.

### Trends and exceedances

A trend analysis should address seasonality, autocorrelation, missingness, changing monitors or instruments, changes in measurement methods, and unusual events. An observed exceedance at a monitor applies to the monitor and metric defined by the applicable method; it does not automatically prove the same value throughout a surrounding area.

---

## 8. Uncertainty, bias, and interpretation

Discuss uncertainties that materially affect the conclusion:

- **Measurement:** instrument precision, calibration, drift, detection limits.
- **Sampling:** sparse sites, uneven coverage, missing data, siting.
- **Temporal:** time-zone errors, averaging-period mismatch, seasonal coverage.
- **Spatial:** resolution, interpolation, boundary choice, CRS, geolocation.
- **Model:** specification, input data, validation, extrapolation.
- **Population:** census vintage, residential allocation, daytime movement.
- **Definition:** pollutant fraction, units, AQI version, metric or standard.
- **Causal:** confounding, temporal trends, weather, co-emissions, selection.

Distinguish a lack of evidence from evidence of no effect or no difference. A map may make small differences look important through color scaling; report numerical effect sizes and uncertainty where available.

### Equity and demographic comparisons

Use demographic data only with suitable spatial and temporal alignment. Describe the chosen demographic measure, denominator, boundary vintage, and comparison method. Avoid ecological fallacy: area-level associations do not establish an individual’s exposure or health status. Avoid ranking communities without considering data quality, uncertainty, population size, and the purpose of the comparison.

---

## 9. Common failure modes

| Failure | Why it matters | Prevention |
|---|---|---|
| Mixing ppm, ppb, µg/m³, or different particle fractions | Values become incomparable | Preserve units and document every conversion |
| Treating emissions as ambient concentration | Misstates what the evidence measures | Label each variable by quantity and unit |
| Treating satellite or modeled values as direct observations | Overstates certainty and measurement status | Label products as retrievals, estimates, or predictions |
| Aggregating different averaging periods | Produces invalid comparisons | Align metrics and time windows |
| Ignoring QA flags or completeness | Can bias summaries | Follow source-specific rules and report valid coverage |
| Misinterpreting CRS or using degrees for distance/area | Produces incorrect geometry calculations | Verify CRS and reproject appropriately |
| Using `set_crs()` instead of `to_crs()` | Misplaces features | Use `set_crs()` only to assign known metadata |
| Buffering a monitor and calling the buffer representative | Implies unsupported spatial coverage | Treat buffers as a display or screening choice unless justified |
| Interpolating sparse monitors into a detailed surface | Creates false precision | Validate, show uncertainty, and match grid scale to evidence |
| Ignoring boundary effects in raster summaries | Biases polygon statistics | Use suitable area or fractional-cell weighting |
| Using a spatial join without checking duplicates or unmatched points | Misassigns or double-counts records | Inspect join results and boundary cases |
| Comparing before/after values without controls | Confuses intervention effects with other changes | Use an appropriate study design and test assumptions |
| Mapping with a misleading color scale | Exaggerates or hides variation | Show units, range, breaks, and uncertainty |
| Treating nulls as zero | Distorts means and maps | Preserve missing values and investigate their cause |

---

## 10. Verification and quality assurance

Verify at multiple levels.

### Input checks

- Confirm source, version, units, time zone, pollutant definition, CRS, geometry, and field meanings.
- Check row counts, unique identifiers, missingness, duplicates, and plausible ranges.
- Review QA flags and metadata.

### Processing checks

- Compare pre- and post-filter record counts.
- Confirm time-window boundaries, timezone handling, and aggregation counts.
- Confirm coordinate transformations using known locations or bounds.
- Check geometry validity and spatial-join match rates.
- Verify unit conversions independently with a known example.

### Analytical checks

- Recompute a small sample manually or with an independent method.
- Compare summary statistics with source documentation or published official summaries when definitions match.
- Test sensitivity to plausible choices: completeness thresholds, boundary vintages, weighting method, time window, interpolation parameters, or covariate set.
- Inspect residuals and geographically meaningful validation results for models.
- Check that population totals and area totals reconcile within expected tolerances.

### Output checks

- Confirm map units, date range, pollutant, averaging period, method, and data status are explicit.
- Check that legends and color scales match the values and do not conceal missing data.
- Ensure uncertainty or limitations are visible and not contradicted by overly precise language.
- Confirm output files preserve CRS and metadata.

A result is not verified solely because the code ran without errors or because the map looks plausible.

---

## 11. Reporting template

For each analysis, report:

1. **Question and estimand:** exactly what is being estimated or compared.
2. **Data:** source, version, dates, pollutant, units, spatial and temporal resolution.
3. **Processing:** QA filters, completeness rules, time zone, aggregation, CRS, spatial assignment.
4. **Method:** summary, spatial model, weighting, statistical design, and parameters.
5. **Results:** numerical estimates, sample sizes, coverage, uncertainty, and spatial patterns.
6. **Validation:** checks, comparison data, model validation, and sensitivity tests.
7. **Limitations:** representativeness, scale, measurement, model, and causal limits.
8. **Interpretation:** what the findings support and what they do not support.
9. **Reproducibility:** code, package versions, inputs, output locations, and run date.

Use careful language:

- Prefer “the monitor recorded,” “the model estimated,” or “the analysis found an association.”
- Avoid “the neighborhood was exposed to” unless the exposure method supports that statement.
- Avoid “caused” unless the study design and evidence support causal inference.
- Distinguish “higher estimated concentration” from “greater health risk”; risk depends on additional evidence and assumptions.

---

## 12. Expected outcomes of a sound analysis

A well-executed analysis should produce:

- a clearly defined air-quality metric and estimand;
- spatial and temporal data that are demonstrably aligned;
- documented, reproducible processing;
- estimates that do not imply more precision than the evidence supports;
- validation and sensitivity checks proportionate to the method;
- explicit uncertainty and limitations;
- conclusions that distinguish observation, estimation, association, exposure, and causation.

When data quality, spatial coverage, or method assumptions are inadequate, the correct outcome may be a qualified descriptive result or a recommendation for additional monitoring—not a definitive map or causal claim.