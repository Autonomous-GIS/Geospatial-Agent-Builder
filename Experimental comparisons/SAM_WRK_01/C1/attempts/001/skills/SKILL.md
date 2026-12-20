---
name: socioeconomic-landcover-gis
description: Analyze spatial associations between socioeconomic conditions and land cover using Python GIS. Use for joining census or other socioeconomic data to land-cover polygons or rasters, computing area- or population-weighted summaries, testing associations, and validating spatial results.
---

# Python GIS: Socioeconomic and Land-Cover Associations

## Purpose

Use this skill to design, implement, and verify analyses of how socioeconomic characteristics vary with land-cover composition or spatial context.

Typical questions include:

- Do areas with different income, poverty, population density, or housing characteristics have different land-cover composition?
- Are socioeconomic outcomes associated with proximity to forests, wetlands, parks, or impervious surfaces?
- How do land-cover patterns differ across neighborhoods, census units, or other reporting zones?
- Are observed associations robust to scale, weighting choices, spatial dependence, or data uncertainty?

Treat results as **associations**, not evidence of causation, unless the study design supports causal inference.

## Core principles

1. **Match geography, time, and definitions.** Socioeconomic and land-cover data should describe compatible periods, populations, and concepts.
2. **Choose a defensible spatial unit.** Census units, watersheds, administrative boundaries, grids, and buffers answer different questions.
3. **Use an appropriate weighting scheme.** Area-weighted and population-weighted summaries are not interchangeable.
4. **Respect the data type.** Land-cover classes are categorical; socioeconomic variables may be counts, rates, proportions, or continuous measurements.
5. **Account for spatial structure.** Nearby locations are often more similar than distant ones, violating ordinary independence assumptions.
6. **Check sensitivity and uncertainty.** Results can change with resolution, boundaries, classification, weights, or model specification.
7. **Do not infer individual behavior from area-level data.** This is the ecological fallacy.

## 1. Define the analytical question

Before coding, specify:

- **Outcome:** What socioeconomic measure is being explained or compared? Examples: median household income, poverty rate, population density, housing burden.
- **Exposure:** Which land-cover measure is relevant? Examples: percent tree cover, impervious-surface fraction, wetland area, distance to a park.
- **Unit of analysis:** Census tract, block group, parcel, grid cell, watershed, or another geography.
- **Population of interest:** All residents, households, children, workers, or another group.
- **Time period:** Reference year or date range for each dataset.
- **Interpretation:** Descriptive comparison, statistical association, prediction, or causal effect.
- **Potential confounders:** Factors such as urbanicity, region, elevation, zoning, housing stock, and accessibility.

Write down the intended estimand. For example:

> Difference in mean poverty rate between census tracts with high and low population-weighted tree cover, among tracts in the study region.

This helps determine how to calculate land-cover exposure and which statistical method is appropriate.

## 2. Prepare and inspect the data

### Common Python tools

- `geopandas`, `shapely`: vector data and geometry operations
- `rasterio`, `rioxarray`, `xarray`: raster data
- `rasterstats`: zonal raster summaries
- `pandas`, `numpy`: tabular processing
- `pyproj`: coordinate reference systems
- `scipy`, `statsmodels`: statistical analysis
- `libpysal`, `esda`, `spreg`: spatial weights, diagnostics, and spatial regression
- `matplotlib`, `seaborn`, `contextily`: visualization

Use a consistent environment and record package versions for reproducibility.

### Initial checks

For each dataset, record:

- Source, version, date, license, and download location
- Geographic coverage and spatial resolution
- CRS and units
- Attribute definitions, units, suppression codes, and missing-value conventions
- Land-cover classification scheme and class codes
- Geometry validity and any known limitations
- Whether data are counts, rates, estimates, or modeled values

Example:

```python
import geopandas as gpd
import pandas as pd

zones = gpd.read_file("zones.gpkg")
landcover = gpd.read_file("landcover.gpkg")
socio = pd.read_csv("socio.csv")

print(zones.crs, landcover.crs)
print(zones.shape, landcover.shape, socio.shape)
print(zones.is_valid.all(), landcover.is_valid.all())
print(zones.columns)
```

Inspect coordinate systems before measuring distances or areas. Longitude/latitude coordinates use angular units and should not be used directly for planar area or distance calculations.

### Geometry and join checks

- Confirm the geographic identifier has the same type and formatting in all tables.
- Preserve leading zeros in codes; read identifiers as strings.
- Check whether joins are one-to-one, one-to-many, or many-to-many.
- Compare feature counts before and after joins.
- Check for duplicate identifiers and unmatched records.
- Repair invalid geometries only when appropriate; record how repairs were done.

```python
zones["zone_id"] = zones["zone_id"].astype("string").str.strip()
socio["zone_id"] = socio["zone_id"].astype("string").str.strip()

assert not socio["zone_id"].duplicated().any()

analysis = zones.merge(socio, on="zone_id", how="left", validate="one_to_one")
print("Unmatched socioeconomic records:", analysis["poverty_rate"].isna().sum())
```

Do not silently discard unmatched records. Determine whether they reflect identifier formatting, different geographic vintages, missing estimates, or coverage differences.

## 3. Harmonize spatial units and time

### Choose a common geography

When socioeconomic data are provided for zones and land cover is provided as polygons or rasters, derive land-cover measures for the socioeconomic zones or another explicitly selected unit.

If boundaries changed over time, use a documented crosswalk or reaggregate to a stable geography. A crosswalk may introduce uncertainty, especially when counts are allocated using area alone.

### Match reference periods

Land-cover and socioeconomic data may refer to different years. Check for:

- Census year versus survey estimate period
- Land-cover classification year versus imagery acquisition period
- Boundary vintage
- Major events or land-use changes between reference dates

If time periods differ, disclose the mismatch and consider sensitivity analyses. Do not describe a cross-year comparison as contemporaneous unless it is.

### Common spatial pitfalls

- Census tracts and administrative units may not align with environmental processes.
- Results can depend on the scale and boundaries used. This is the **modifiable areal unit problem (MAUP)**.
- Administrative units can mix very different neighborhoods or land-cover settings.
- Buffers may cross barriers or ignore network accessibility.
- A polygon centroid may not represent where residents live, especially for large or irregular units.

## 4. Derive land-cover measures

### A. Land-cover polygons intersecting zones

For mutually exclusive land-cover polygons, intersect the land cover with zones and sum area by class. Use a suitable projected CRS with linear units appropriate to the study region. For large or continental studies, use geodesic area calculations or an appropriate equal-area projection.

```python
import geopandas as gpd
import pandas as pd

# Select a locally appropriate projected or equal-area CRS.
metric_crs = "EPSG:XXXX"

zones_m = zones.to_crs(metric_crs)
lc_m = landcover.to_crs(metric_crs)

pieces = gpd.overlay(
    zones_m[["zone_id", "geometry"]],
    lc_m[["class_code", "geometry"]],
    how="intersection",
    keep_geom_type=True,
)

pieces["area_m2"] = pieces.geometry.area
class_area = (
    pieces.groupby(["zone_id", "class_code"], as_index=False)["area_m2"]
    .sum()
)

class_area["zone_area_m2"] = class_area.groupby("zone_id")["area_m2"].transform("sum")
class_area["class_share"] = class_area["area_m2"] / class_area["zone_area_m2"]
```

Important: The denominator should usually be the full zone area, not merely the total area of intersected land-cover polygons. Calculate full zone area separately and inspect coverage gaps.

```python
zone_area = zones_m.set_index("zone_id").geometry.area.rename("zone_area_m2")
class_area = class_area.drop(columns=["zone_area_m2"]).merge(
    zone_area, on="zone_id", how="left"
)
class_area["class_share"] = class_area["area_m2"] / class_area["zone_area_m2"]
```

If land-cover polygons overlap, summing their areas may double-count land. Check whether the source is a mutually exclusive classification or a set of overlapping thematic layers.

### B. Categorical land-cover raster

For each zone, calculate counts or area by class. Use the raster’s CRS, transform, nodata value, and pixel dimensions correctly. Reprojecting a categorical raster requires a nearest-neighbor method; bilinear or cubic interpolation creates invalid fractional class codes.

Example using `rasterstats`:

```python
from rasterstats import zonal_stats

stats = zonal_stats(
    zones.to_crs("RASTER_CRS"),
    "landcover.tif",
    categorical=True,
    all_touched=False,
)
```

The result contains class counts. Convert counts to area using pixel area when pixels have uniform area in a projected CRS. For geographic rasters, pixel area varies with latitude; use geodesic pixel-area calculations or reproject appropriately before calculating area.

`all_touched=False` typically includes pixels based on their center; `all_touched=True` includes every pixel touched by the polygon. These choices can materially affect small zones and narrow features. Select and document the rule, and test sensitivity where relevant.

### C. Area-weighted and population-weighted exposure

**Area-weighted land-cover share** answers: “What fraction of the zone’s area is this class?”

For class \(k\) in zone \(i\):

\[
S_{ik} = \frac{\text{area of class } k \text{ in zone } i}
{\text{total area of zone } i}
\]

This is appropriate for land use, habitat, or surface composition.

**Population-weighted exposure** answers: “What land-cover condition is experienced near where people live?” It requires a population surface or another defensible spatial allocation of people.

For raster cells \(j\) in zone \(i\):

\[
E_{ik} = \frac{\sum_j p_{ij} x_{jk}}{\sum_j p_{ij}}
\]

where \(p_{ij}\) is population in cell \(j\), and \(x_{jk}\) indicates the presence or fraction of class \(k\).

Do not call an area-weighted measure “population exposure.” When population data are unavailable, state that the measure describes zone area rather than residents’ locations.

For broad environmental exposure, a population-weighted buffer or distance-based measure may be more relevant than a zone-wide percentage. Choose the measure based on the question, not convenience.

### D. Derived land-cover indicators

Possible indicators include:

- Percent of zone in each class
- Percent impervious surface
- Tree-canopy or vegetation fraction
- Edge density, patch density, or fragmentation metrics
- Distance to the nearest park, forest, or water body
- Land-cover diversity or evenness
- Land-cover within buffers around residential locations

Document definitions and units. Distance requires a projected CRS or geodesic method. A distance to the nearest feature is not equivalent to accessibility; network distance or travel time may be more appropriate for access questions.

### Compositional data warning

Land-cover proportions sum to one (or 100%). Including all class proportions plus an intercept in a regression creates perfect multicollinearity. Options include:

- Omit a reference class and interpret other coefficients relative to it.
- Use a pre-specified aggregate, such as natural versus developed land.
- Use a compositional-data transformation, such as centered log-ratios, with care around zero values.
- Fit a model designed for compositions when composition itself is the outcome.

Do not add arbitrary pseudocounts without documenting and testing their effect.

## 5. Prepare socioeconomic variables

### Counts, rates, and denominators

Use rates or proportions when comparing populations of different sizes, but verify that the denominator matches the numerator.

For example:

\[
\text{poverty rate} =
\frac{\text{people below poverty threshold}}
{\text{population for whom poverty status is determined}}
\]

Do not divide by total population if the official measure uses a different eligible population.

For small-area estimates, inspect standard errors, confidence intervals, suppression, and reliability flags. A rate with a small denominator may be unstable. Consider weighting or uncertainty-aware methods rather than treating all estimates as equally precise.

### Transformations and diagnostics

- Counts often have skewed distributions; count models may be more appropriate than linear regression.
- Rates near zero or one may need binomial or other bounded-outcome models.
- Positive continuous variables may be log-transformed when substantively defensible.
- Median income can be skewed and affected by top-coding or survey uncertainty.
- Standardize predictors for comparison of effect scales only when interpretation remains clear.
- Avoid replacing missing values with zero unless zero is the true value.

Keep original units available for interpretation. Record every derived variable, denominator, filter, and transformation.

## 6. Explore before modeling

Produce maps and descriptive summaries before formal inference.

Useful checks:

- Map the outcome and major land-cover measures.
- Plot outcome distributions and scatterplots.
- Summarize missingness and data coverage by geography.
- Compare weighted and unweighted summaries.
- Inspect outliers and influential observations.
- Check whether apparent relationships are driven by one region or a small number of units.

Use consistent map scales when comparing maps. Avoid classifications that make differences look larger or smaller than they are. Include units, dates, source, and geographic unit in map titles or captions.

### Correlation and group comparisons

Pearson correlation is appropriate for approximately linear relationships between continuous variables without severe outlier problems. Spearman correlation assesses monotonic association and is less sensitive to distributional assumptions. Neither accounts for spatial dependence by itself.

For comparisons between high- and low-land-cover groups:

- Define thresholds in advance or justify their selection.
- Report group sizes and uncertainty.
- Avoid arbitrary categorization of continuous measures when a continuous model is suitable.
- Consider confounding before interpreting group differences.

## 7. Model associations

### Start with a baseline model

A simple linear regression can be useful for continuous outcomes:

\[
Y_i = \beta_0 + \beta_1 X_i + \boldsymbol{\beta}^{T}\mathbf{Z}_i + \epsilon_i
\]

where \(Y_i\) is a socioeconomic outcome, \(X_i\) is a land-cover exposure, and \(\mathbf{Z}_i\) contains justified covariates.

Choose a model appropriate to the outcome:

- Continuous outcome: linear regression, potentially with robust standard errors
- Binary outcome: logistic regression
- Count outcome: Poisson or negative binomial model, with an offset for population when modeling rates
- Proportion outcome: binomial, beta, or other bounded-outcome model, depending on how the data were generated
- Repeated observations: panel or multilevel methods that represent time and grouping structure

Do not choose a model solely by fit statistics. Check whether its assumptions and estimand match the research question.

### Covariates and confounding

Select covariates based on a causal or substantive rationale, not only on automated significance tests. Avoid adjusting for variables that may be mediators if the goal is a total association. Check multicollinearity, especially among related socioeconomic and land-cover variables.

A model with many predictors relative to the number of spatial units may be unstable. Consider simpler, pre-specified models and report sensitivity analyses.

### Spatial dependence

Spatial autocorrelation in model residuals can make conventional standard errors and tests unreliable. Nearby units often share environmental and socioeconomic conditions.

Recommended sequence:

1. Fit a substantively justified baseline model.
2. Map residuals.
3. Test residual spatial autocorrelation, commonly with Moran’s \(I\), using a documented spatial-weights matrix.
4. If dependence is present, determine whether it reflects omitted structure, spatially correlated errors, spatial spillovers, or an inappropriate unit of analysis.
5. Use a model or inference method that addresses the diagnosed issue.
6. Recheck residual diagnostics.

Spatial weights may be based on contiguity, distance, or nearest neighbors. State the rule and handle islands or disconnected units. Results can depend on this choice.

Possible approaches include:

- Heteroskedasticity-robust standard errors for heteroskedasticity, **not** as a substitute for spatial-dependence correction.
- Clustered or spatially robust standard errors where their assumptions and implementation are suitable.
- Spatial error models when dependence is primarily in unobserved errors.
- Spatial lag models when outcomes are substantively modeled as interacting across neighboring units.
- Spatial Durbin models when neighboring covariates may also matter.
- Multilevel or regional models when the data have meaningful nested structure.
- Blocked spatial cross-validation for prediction to reduce overly optimistic evaluation from nearby train/test observations.

Do not select a spatial model solely because a diagnostic is significant. Choose it based on the scientific process and report the weights matrix and model specification.

### Multiple testing and interpretation

When testing many land-cover classes, outcomes, or subgroups:

- Pre-specify primary hypotheses where possible.
- Report the number of tests.
- Consider false-discovery-rate or family-wise error corrections.
- Distinguish exploratory results from confirmatory results.
- Report effect sizes and uncertainty, not only p-values.

Describe coefficients in meaningful units, such as the expected change in the outcome associated with a 10-percentage-point increase in tree cover. Do not imply causation from a cross-sectional association.

## 8. Common errors and how to avoid them

| Error | Why it matters | Prevention or correction |
|---|---|---|
| Measuring area in longitude/latitude | Area values are not in consistent linear units | Reproject to an appropriate equal-area or regional projected CRS, or use geodesic area |
| Joining incompatible geography vintages | Records may be misassigned or dropped | Check boundary vintage and use a documented crosswalk or common geography |
| Treating class codes as continuous values | Numeric codes are labels, not measurements | Treat land-cover classes as categorical variables |
| Using all class shares in a regression with an intercept | Shares sum to one, causing perfect collinearity | Omit a reference class, transform composition, or use selected aggregates |
| Confusing area with population exposure | Large unpopulated areas may dominate area summaries | Use population-weighted exposure or label the metric as area-weighted |
| Using the wrong denominator for a rate | Creates biased or incomparable rates | Follow the source definition and verify numerator/denominator populations |
| Ignoring raster nodata or resolution | Missing pixels may be counted as land cover or coverage may be incomplete | Inspect metadata, nodata values, transform, resolution, and valid-data fraction |
| Bilinear-resampling categorical rasters | Produces invalid class values | Use nearest-neighbor resampling for categorical data |
| Double-counting overlapping polygons | Inflates areas and class shares | Verify polygon exclusivity or resolve overlaps before summarizing |
| Assuming polygon centroids represent residents | Centroids can lie outside populated areas | Use population grids, residential locations, or carefully justified interior points |
| Treating neighboring zones as independent | Understates uncertainty or distorts tests | Diagnose residual spatial autocorrelation and use appropriate spatial methods |
| Inferring individual effects from area-level data | Area-level patterns need not hold for individuals | State the ecological scale and avoid individual-level claims |
| Overlooking survey uncertainty or suppression | Estimates may be noisy or systematically missing | Inspect source flags, standard errors, and suppression rules |
| Interpreting correlation as causation | Confounding, reverse causality, and selection may explain the association | Use cautious language and a design that supports causal claims if needed |
| Reporting only significant results | Encourages selective interpretation | Report planned analyses, effect sizes, uncertainty, and sensitivity results |

## 9. Verify correctness

Verification should cover data, geometry, calculations, models, and interpretation.

### Data and geometry validation

- Confirm CRS and coordinate units for all layers.
- Check geometry validity, empty geometries, duplicates, and feature counts.
- Confirm the study area and expected number of zones.
- Report unmatched joins and missing values.
- Verify that raster extent and resolution cover the intended area.
- Check that categorical values match the source codebook.

### Calculation validation

For zone-level land-cover shares:

- Shares should be between 0 and 1, subject to documented rounding.
- Shares should sum to approximately 1 only when the classes are exhaustive and coverage is complete.
- Investigate low coverage, overlaps, gaps, or nodata before normalizing.
- Compare calculated zone areas against independently computed or source areas.
- Manually inspect a few small, large, coastal, and irregular zones.
- Compare polygon and raster estimates for a subset if both sources are available.

Example checks:

```python
shares = class_area.pivot(
    index="zone_id", columns="class_code", values="class_share"
).fillna(0)

print(shares.min().min(), shares.max().max())
print(shares.sum(axis=1).describe())
```

A sum below one may indicate unclassified area, raster nodata, or incomplete coverage. A sum above one may indicate overlaps, an incorrect denominator, or duplicated intersections. Do not automatically renormalize until the cause is understood.

### Statistical validation

- Examine outcome and predictor distributions, outliers, and missingness.
- Check model specification and residual patterns.
- Assess collinearity and influential observations.
- Test residual spatial autocorrelation where relevant.
- Compare primary results with reasonable alternative weights, thresholds, resolutions, or geographic scales.
- Consider uncertainty in both socioeconomic estimates and land-cover classification.
- Use spatially blocked validation for spatial prediction.
- Confirm that reported coefficient units and signs match the model inputs.

### Reproducibility

Save:

- Input data versions and provenance
- CRS choices and spatial transformations
- Processing parameters, including raster inclusion rules
- Code, environment or package versions, and random seeds
- Intermediate and final outputs with meaningful names
- A concise data dictionary for derived measures
- Logs of row counts, unmatched joins, missingness, and validation checks

A result is more credible when another analyst can reproduce the same tables and figures from the recorded inputs and code.

## 10. Expected outputs

A well-executed analysis should produce:

1. A documented, harmonized analysis dataset with one row per declared unit of analysis.
2. Clearly defined socioeconomic outcomes and land-cover exposure measures.
3. Descriptive maps and summaries that reveal coverage and spatial patterns.
4. Association estimates with uncertainty and interpretable units.
5. Diagnostics addressing missingness, model assumptions, and spatial dependence.
6. Sensitivity analyses where key choices could change conclusions.
7. A concise interpretation that distinguishes association from causation and states the spatial scale and time period.

## 11. Recommended reporting template

Report, at minimum:

- Research question and estimand
- Study area, unit of analysis, and dates
- Data sources, definitions, and geographic vintages
- CRS, area method, raster resolution, and pixel inclusion rule
- Land-cover classes and exposure calculation
- Socioeconomic numerator, denominator, and uncertainty information
- Missing-data and unmatched-record handling
- Statistical model, covariates, and spatial weights if used
- Diagnostic results and sensitivity analyses
- Effect sizes with uncertainty and substantive interpretation
- Limitations, including ecological inference, MAUP, temporal mismatch, and data quality

Use precise language such as “areas with a higher share of impervious cover had higher estimated poverty rates after adjustment for the listed covariates.” Avoid language such as “impervious cover caused poverty” unless a credible causal design supports that conclusion.