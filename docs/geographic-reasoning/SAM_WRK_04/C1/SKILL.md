# Transportation–Land Use GIS Analysis with Python

## Purpose

Use this skill to prepare, analyze, and validate geospatial data for questions about how transportation and land use are associated. Typical tasks include:

- Measuring access to jobs, services, transit, or other destinations
- Comparing land-use patterns with transit service, roadway supply, or travel times
- Estimating associations between built-environment characteristics and travel outcomes
- Producing neighborhood, parcel, corridor, or network-level indicators
- Testing whether observed relationships are robust to spatial scale, data choices, and spatial dependence

Treat analyses as **descriptive or associational unless the study design supports causal inference**. Spatial overlap or statistical association alone does not show that transportation caused a land-use outcome, or vice versa.

---

## Core principles

1. **Define the analysis unit and question before processing data.** A parcel, census tract, grid cell, station area, road segment, and person-trip are different units and support different interpretations.
2. **Use appropriate distance and network measures.** Euclidean distance, network distance, travel time, and service frequency answer different questions.
3. **Use a suitable projected coordinate reference system (CRS) for metric operations.** Never assume longitude and latitude are measured in meters.
4. **Make temporal alignment explicit.** Land use, transit service, road networks, and travel outcomes should refer to compatible time periods.
5. **Account for spatial structure.** Nearby observations are often more similar than distant ones; ordinary regression assumptions may therefore fail.
6. **Document choices and uncertainty.** Results depend on study boundaries, spatial scale, data completeness, network assumptions, and indicator definitions.
7. **Validate every transformation.** Check counts, geometry, units, coverage, and representative cases before interpreting results.

---

## Key concepts

### Transportation and land use

Land use describes the location, type, intensity, and mix of activities, such as housing, employment, retail, industrial uses, parks, and civic uses. Transportation describes infrastructure and service that enable movement, including streets, paths, transit routes, stops, and travel times.

Their relationship is often reciprocal:

- Transportation affects the accessibility and desirability of locations.
- Land use determines the destinations people need to reach and can support transit or walking.
- Both may be shaped by income, zoning, historical investment, geography, and policy.

An observed association may reflect these factors rather than a direct effect between transportation and land use.

### Accessibility

Accessibility is the ease of reaching opportunities. It is not the same as proximity or mobility.

Useful measures include:

- **Proximity:** distance to the nearest stop, station, or destination.
- **Cumulative opportunities:** number of destinations reachable within a threshold.
- **Gravity-based accessibility:** opportunities weighted by a distance or time-decay function.
- **Transit accessibility:** opportunities reachable by transit, accounting where possible for walking, waiting, transfers, service frequency, and time of day.
- **Potential accessibility:** a broader measure of reachable opportunities, often combining several modes or destination types.

State the opportunities, travel mode, threshold or decay function, and time period for every accessibility measure.

### Spatial units and scale

Results depend on the units used to summarize data. This is the **modifiable areal unit problem (MAUP)**: changing zone boundaries or zone size can change measured values and estimated relationships.

The **ecological fallacy** occurs when area-level associations are interpreted as individual-level behavior. For example, an association between neighborhood transit access and neighborhood car ownership does not establish how individual residents travel.

Where feasible, test more than one defensible scale or spatial unit and describe the limits of area-level conclusions.

---

## Recommended workflow

### 1. Translate the request into an analysis plan

Record:

- Research question and intended interpretation
- Outcome variable and explanatory variables
- Analysis unit and study period
- Geographic study area and boundary treatment
- Mode(s), network assumptions, and travel-time period
- Planned indicators and statistical methods
- Data sources, versions, and known limitations

Clarify whether the request is descriptive, predictive, or causal. Do not use causal language for a cross-sectional association without a credible identification strategy.

### 2. Inventory and inspect the data

For each source, identify:

- Geometry type, CRS, spatial coverage, and coordinate units
- Date or reference period
- Key fields, units, missing-value codes, and classification scheme
- Whether features represent points, lines, polygons, or raster cells
- Whether records are unique and whether IDs are stable
- Known omissions, positional inaccuracies, and licensing or access limits

Typical sources include parcels, zoning, land-use inventories, population and employment counts, street networks, transit routes and stops, GTFS feeds, travel surveys, and administrative boundaries.

### 3. Standardize geometry and attributes

Use a projected CRS appropriate to the region for distances, buffers, areas, and network analysis. Select a local or regional CRS with suitable linear units; verify its units rather than relying on its name.

```python
import geopandas as gpd

zones = gpd.read_file("zones.gpkg")
stops = gpd.read_file("stops.gpkg")

if zones.crs is None or stops.crs is None:
    raise ValueError("Every spatial dataset must have a known CRS.")

metric_crs = zones.estimate_utm_crs()
zones_m = zones.to_crs(metric_crs)
stops_m = stops.to_crs(metric_crs)

assert zones_m.crs == stops_m.crs
```

`estimate_utm_crs()` is useful for many local studies, but may be unsuitable for large, multi-zone, polar, or otherwise unusual study areas. Choose and document a suitable CRS in those cases.

Check and, where justified, repair invalid geometries. Preserve the original data and record repairs. Do not silently discard features that fail geometry operations.

```python
invalid = ~zones_m.geometry.is_valid
print("Invalid geometries:", int(invalid.sum()))

# Shapely 2.x: use only after inspecting the invalid features.
zones_m.loc[invalid, "geometry"] = zones_m.loc[invalid, "geometry"].make_valid()
```

A geometry repair can split or alter features. Compare feature counts and geometry types before and after repair.

### 4. Build indicators with explicit definitions

Create one row per analysis unit with clear variable names, units, and provenance. Keep raw measures separate from normalized or transformed versions.

Examples:

- Population density: people per square kilometer of land area
- Employment density: jobs per square kilometer
- Land-use mix: diversity of land-use shares
- Transit stop access: stops within a stated network distance or walk time
- Service level: scheduled trips per hour during a defined period
- Destination access: reachable jobs or services within a stated travel time

Avoid comparing raw counts across zones of very different size or population unless that comparison is intended. Consider rates, densities, per-capita measures, or model offsets when appropriate.

---

## Spatial methods and when to use them

### Point-in-polygon joins and counts

Use point-in-polygon joins to assign stops, businesses, or other point features to zones. Decide how to handle points on zone boundaries. A strict `within` predicate assigns interior points only; a boundary point may not be assigned. `intersects` may assign a boundary point to more than one polygon.

```python
# Assign interior stop points to zones.
joined = gpd.sjoin(
    stops_m[["stop_id", "geometry"]],
    zones_m[["zone_id", "geometry"]],
    how="left",
    predicate="within",
)

stop_counts = (
    joined.dropna(subset=["zone_id"])
    .groupby("zone_id")
    .size()
    .rename("stop_count")
)

zones_m = zones_m.join(stop_counts, on="zone_id")
zones_m["stop_count"] = zones_m["stop_count"].fillna(0).astype(int)
```

For boundary-sensitive applications, define a deterministic assignment rule, such as assigning to the polygon whose interior is nearest, or using a point-on-surface strategy. Check for unmatched and multiply matched points.

### Buffers and proximity

Use Euclidean buffers for straight-line proximity or preliminary screening. Use network buffers or travel-time isochrones when the question concerns actual walking, cycling, driving, or transit access.

A 400-meter circular buffer is not equivalent to a 400-meter walk: barriers, street connectivity, crossings, and network topology matter. Explain the buffer type, distance, and interpretation.

### Network access and travel time

Use a routable network when access depends on paths or travel time. Specify:

- Mode and permitted facility types
- Directionality and turn restrictions, if relevant
- Walking speed or travel-time assumptions
- Network source and date
- Treatment of barriers, missing links, and disconnected components
- Whether origins and destinations are snapped to the network, and the maximum snap distance

For transit, a stop count is not a service-quality measure. Where data permit, use scheduled frequency or a time-dependent public-transport routing method that accounts for walking, waiting, transfers, and service hours. GTFS service calendars, exceptions, time zones, and daylight-saving transitions can affect results.

For large network analyses, use spatial indexes and efficient routing or accessibility tools rather than computing every origin–destination pair unnecessarily.

### Land-use mix

A common diversity measure is Shannon entropy:

\[
H_i = -\sum_{k=1}^{K} p_{ik}\ln(p_{ik})
\]

where \(p_{ik}\) is the share of land use \(k\) in unit \(i\). Normalize by \(\ln(K)\) when a 0–1 range is useful:

\[
H_i^{*} = H_i / \ln(K)
\]

A value near 0 indicates dominance by one category; a value nearer 1 indicates a more even distribution across the included categories. The result depends on the classification, treatment of vacant or unknown land, and denominator. State these choices. Do not treat entropy as a direct measure of walkability or destination quality.

### Aggregation and areal interpolation

When source data and analysis zones differ, prefer data collected at the finer spatial unit if available. If allocating counts from one set of polygons to another, simple area-weighted interpolation assumes the count is uniformly distributed within each source polygon. This assumption may be poor for population or employment.

Use dasymetric or ancillary-data-based allocation where justified, and report the method. Preserve totals where the method is intended to do so and verify them after allocation.

### Spatial summaries and overlays

Use polygon overlays to quantify land-use area, parcel totals, or infrastructure coverage within zones. Inspect whether input polygons overlap, contain gaps, or use incompatible boundaries; otherwise area totals may be double-counted or incomplete. Use a projected CRS for area measurements.

---

## Statistical analysis of associations

### Start with descriptive analysis

Before fitting a model:

- Map each important variable.
- Summarize distributions, missingness, outliers, and units.
- Plot the outcome against candidate explanatory variables.
- Check correlation and collinearity among predictors.
- Compare patterns across plausible spatial scales or alternative indicator definitions.

Maps are diagnostic tools, not proof of statistical significance or causation.

### Select a model appropriate to the outcome

Examples:

- Continuous outcome: linear regression, possibly with a suitable transformation.
- Counts: Poisson or negative binomial regression; account for exposure or population with an offset when appropriate.
- Binary outcome: logistic regression.
- Repeated observations over time: panel or longitudinal methods that account for time and unit structure.
- Spatially clustered observations: methods that address spatial dependence, such as spatial error/lag models or spatially robust inference, depending on the research question and assumptions.

Choose the model based on the data-generating process and diagnostic evidence, not solely on convenience.

An ordinary least squares model can be a useful baseline:

```python
import statsmodels.formula.api as smf

model = smf.ols(
    "outcome ~ transit_access + population_density + land_use_mix + income",
    data=analysis_df,
).fit(cov_type="HC3")

print(model.summary())
```

Heteroskedasticity-robust standard errors do **not** correct spatial autocorrelation, confounding, measurement error, or model misspecification.

### Spatial autocorrelation

Spatial autocorrelation means values or model residuals are spatially patterned. Use a defensible spatial-weights definition, such as contiguity or distance-based neighbors, and document it. Results can change with the weights matrix.

Moran’s I is commonly used to diagnose global spatial autocorrelation; local statistics can identify clusters but require care with multiple testing and interpretation. Test model residuals, not only the raw outcome, when assessing whether a fitted model leaves spatial structure unexplained.

If spatial dependence remains, consider an appropriate spatial model or spatially robust inference. Do not automatically add a spatial lag: it changes the model’s interpretation and may be inappropriate for the substantive question.

### Confounding, reverse causality, and causal claims

Common confounders include income, density, age structure, housing costs, zoning, topography, parking supply, and historical development patterns. Transportation investment may be directed toward areas already growing or changing, creating reverse causality or selection bias.

For a causal claim, require a design that addresses the relevant counterfactual, such as a defensible natural experiment, difference-in-differences with credible assumptions, instrumental-variable design, or randomized intervention. Explain assumptions and diagnostics. A regression with many controls is not, by itself, proof of causality.

### Robustness and sensitivity checks

Where relevant, repeat the analysis with:

- Alternative zone sizes or spatial units
- Alternative buffer thresholds or travel-time cutoffs
- Euclidean versus network distance
- Alternative land-use groupings
- Different time periods or peak/off-peak service
- Alternative model specifications and standard-error choices
- Exclusion or treatment of outliers and incomplete areas

Report whether the substantive conclusion changes. Do not select only the specification that gives the preferred result.

---

## Implementation guidance

### Organize data and analysis

Keep source files unchanged. Use separate directories or layers for raw, processed, and output data. Record software versions, CRS, filters, joins, assumptions, and processing steps. Use stable IDs and assert expected uniqueness before merging.

```python
assert zones_m["zone_id"].notna().all()
assert zones_m["zone_id"].is_unique
```

When joining tabular results, check unmatched records and row counts:

```python
merged = zones_m.merge(
    indicators_df,
    on="zone_id",
    how="left",
    validate="one_to_one",
    indicator=True,
)

print(merged["_merge"].value_counts())
```

Avoid relying on row order to match spatial and tabular records.

### Use efficient spatial operations

- Use GeoPandas and Shapely for vector data.
- Use PyProj or GeoPandas CRS operations for reprojection.
- Use spatial indexes and vectorized operations for large datasets.
- Use NetworkX or a transport-specific routing tool for graph analysis.
- Use Rasterio and appropriate zonal-statistics tools for raster data.
- Use statsmodels, SciPy, scikit-learn, and PySAL components for statistical work as appropriate.

Confirm installed library versions before relying on version-specific APIs. Avoid unnecessary conversion between coordinate systems or geometry representations.

### Handle data quality explicitly

- Normalize category labels and units before aggregation.
- Distinguish true zeros from missing or suppressed values.
- Do not replace missing data with zero unless zero is semantically correct.
- Check duplicate stops, parcels, trips, and IDs.
- Detect geometry outside the expected study area.
- Review impossible values, such as negative counts or implausible speeds.
- Preserve flags for imputed, repaired, or estimated records.

---

## Common errors and how to prevent them

| Error | Consequence | Prevention |
|---|---|---|
| Measuring distances or areas in a geographic CRS | Incorrect buffers, lengths, or areas | Reproject to an appropriate metric CRS first |
| Mixing datasets in different CRSs | Misaligned overlays and joins | Reproject explicitly and verify CRS equality |
| Treating Euclidean buffers as walking access | Overstates access across barriers | Use a pedestrian network or label the result as straight-line proximity |
| Counting stops without considering service | Equates infrequent and frequent service | Include schedules or frequency where possible |
| Joining boundary points with an unspecified rule | Duplicate or missing assignments | Define a boundary policy and audit unmatched/multiple matches |
| Comparing raw counts across unequal zones | Confounds size with intensity | Use densities, rates, or an appropriate count model |
| Using nonmatching time periods | Misstates the relationship | Align reference periods or disclose the mismatch |
| Ignoring incomplete network or land-use coverage | Biased accessibility or density estimates | Check spatial coverage and report omissions |
| Treating zones as individuals | Ecological fallacy | Keep conclusions at the area level |
| Interpreting association as causation | Unsupported policy claims | State the design’s limits and use causal methods only when justified |
| Ignoring spatial autocorrelation | Overconfident inference or misspecified model | Diagnose residual spatial structure and use suitable methods |
| Repairing or dropping geometries silently | Untraceable changes and biased coverage | Record changes and compare before/after counts and geometry types |
| Assuming areal interpolation is exact | Misallocated counts | State the uniformity assumption or use finer/ancillary data |
| Treating output maps as validation | Errors may remain undetected | Combine visual review with numerical, geometric, and statistical checks |

---

## Validation and quality assurance

Before delivering results, verify the following.

### Geometry and CRS

- All inputs have a known CRS.
- Metric operations use an appropriate projected CRS.
- Geometries are valid or documented as repaired.
- Study-area coverage is plausible; features outside the study boundary are understood.
- Extents, geometry types, and coordinate ranges are sensible.

### Joins and aggregation

- Unique keys are unique where expected.
- Input and output row counts are explained.
- Counts in the result reconcile with source counts, allowing for documented exclusions.
- Boundary, unmatched, and multiply matched features are audited.
- Aggregated totals are checked against source totals where conservation is expected.

### Measures and units

- Every indicator has a definition, unit, denominator, threshold, and time period.
- Density calculations use the intended land or total area.
- Rates distinguish zero from missing data.
- Network measures use the intended mode and travel conditions.
- Distance and time thresholds are applied in the correct units.

### Statistical results

- Missing data, outliers, and distributions are examined.
- Model assumptions and residuals are checked.
- Collinearity and influential observations are considered.
- Spatial autocorrelation in residuals is tested where relevant.
- Sensitivity analyses are reported for consequential choices.
- Uncertainty is communicated; do not report only point estimates or p-values.

### Visual and case-based checks

- Map inputs and outputs at a readable scale.
- Inspect representative locations, including boundaries, disconnected areas, and unusual high or low values.
- Compare a few calculated network distances or travel times with manual or trusted reference routes.
- Confirm maps use appropriate legends, units, dates, and source notes.

---

## Expected outputs

A well-documented analysis should produce:

1. A cleaned, reproducible analysis dataset with stable unit IDs.
2. A data dictionary describing variables, units, sources, periods, and missing-value handling.
3. Maps and summary tables showing the spatial distribution of relevant transportation and land-use indicators.
4. Statistical results with an explicit model specification, uncertainty estimates, and limitations.
5. Validation notes covering CRS, geometry, joins, totals, network assumptions, and sensitivity checks.
6. A concise interpretation that distinguishes measured association from causal effect.

For each result, report the analysis unit, study area, period, indicator definition, CRS where relevant, and major assumptions. State whether the measure is straight-line, network-based, or time-dependent.

---

## Interpretation template

Use language appropriate to the evidence:

> “Across the analyzed zones in [study area] during [period], [indicator A] was associated with [indicator B], after accounting for [listed covariates]. The analysis is observational and uses [spatial unit and measure definitions], so it does not establish that changes in [A] cause changes in [B]. Results may be sensitive to [important scale, network, timing, or data limitation].”

Avoid statements such as “transit increased density” when the analysis only shows a cross-sectional correlation. Prefer “higher transit access was associated with higher density” unless a credible causal design supports stronger wording.

---

## Agent checklist

Before finalizing a transportation–land use GIS task:

- [ ] Restate the question, analysis unit, period, and intended interpretation.
- [ ] Inventory sources, CRS, coverage, and temporal compatibility.
- [ ] Choose measures that match the question: proximity, network distance, travel time, service, density, or mix.
- [ ] Define joins, boundaries, denominators, and missing-data handling.
- [ ] Validate geometries, IDs, row counts, and aggregate totals.
- [ ] Map and summarize data before modeling.
- [ ] Choose a statistical method appropriate to the outcome and spatial structure.
- [ ] Check residuals, uncertainty, and spatial dependence where relevant.
- [ ] Run sensitivity checks for consequential spatial and measurement choices.
- [ ] Report assumptions, limitations, and associational versus causal interpretation.