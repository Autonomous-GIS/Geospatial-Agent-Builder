# Python GIS for air-quality monitoring comparisons

## Capability and boundaries

Use this guide to compare monitor observations across stations, periods, or site classes, and to compare point observations with gridded/model estimates. The input schema, pollutant, jurisdiction, sensor type, CRS, time convention, and intended use are task-specific—not assumed here. First establish whether the task is descriptive, sensor evaluation, exposure mapping, or a formal regulatory comparison; these are not interchangeable. This is not regulatory QA certification or a substitute for pollutant- and jurisdiction-specific monitoring rules. Avoid causal claims from comparisons alone.

## GIScience-led monitoring comparison workflow

**An air-quality reading is a geographically situated sample of an atmospheric process, not an interchangeable number assigned to x/y.** Before comparing sites, time periods, or models, reason about how atmospheric transport, topography, urban form, emissions, meteorology and sensor placement might shape the observed pattern. Do not treat a successful table join or a strong correlation as sufficient scientific evidence.

1. **Formulate the geographic question.** Are we evaluating colocated instruments, local concentration differences, temporal trends, spatial representativeness, or model–observation agreement? Define pollutant species, sampling height, station type, spatial extent, period, and intended inference.
2. **Define observational support.** Check whether an instrument measures a roadside microenvironment, an urban-background site, a point sample within a larger air shed, or a regulatory network designed for a particular purpose. Distinguish point-monitor concentration from a grid-cell mean or an individual's exposure.
3. **Ask why locations might differ.** Consider emissions, prevailing wind and atmospheric transport, terrain, season, diurnal cycle, sensor siting, calibration, detection limits, and monitoring-network density. Identify at least one competing explanation when a result appears spatially surprising.
4. **Align geographic and temporal comparability.** Match pollutant, units, averaging interval, valid observation periods and actual source support before creating pairs. Decide whether a station is meaningfully comparable to another station or model cell; account for spatial/temporal mismatches in the interpretation.
5. **Plan analysis before Python operations.** Choose appropriate paired differences, bias/error/distribution summaries, coverage maps and site/season strata. Correlation alone may hide systematic bias; pooled results may mask geographic heterogeneity.
6. **Check geographic interpretation and uncertainty.** Examine maps of stations, missingness and residuals, not just overall metrics. A site gap can reflect network design; an urban-rural contrast need not be an instrument failure; a good global score can conceal problematic local regions.

For every analysis, leave a compact record of the estimated quantity, observation support, expected geographic mechanisms, alternative explanations, selection/completeness policy, and scope of the conclusions.

## Start with the estimand

State in plain language what each number/map will mean. Examples: “difference between paired hourly PM2.5 records at colocated sites,” “annual mean among valid monitor observations,” or “model grid-cell value at monitor locations.” Decide whether comparisons are paired (same site/time) or unpaired group summaries. Define population, pollutant, units, averaging interval, season/period, geography, and whether the target is concentration level, change, ranking, or agreement. If metadata are incomplete, provide only the descriptive result that remains supported and name what it cannot establish.

## 1. Understand observations before processing

Treat a measurement as more than `site, timestamp, value`. Inventory pollutant/parameter, method or sensor, units, sample/averaging duration, timestamp convention/time zone, monitor coordinates and site metadata, flags/qualifiers, detection-limit handling, calibration history, and expected cadence. Preserve the raw inputs and a source-to-cleaned record of filters and conversions.

- Do not combine unlike pollutant species, methods, units, averaging durations, or regulatory statistics just because their values share a column. Convert units only with a documented, dimensionally correct conversion; gaseous mass/volume conversions may depend on stated reference temperature and pressure.
- Interpret quality flags using the data provider’s current code definitions. Distinguish invalid, exceptional, suspect, and valid observations rather than silently treating all flags as equivalent. Do not remove inconvenient extremes without a documented QA rule; investigate rather than automatically discard them.
- Check duplicates at the measurement’s true time support (e.g. overlapping hourly windows), not merely identical text timestamps. Resolve with provider rules or retain/reject transparently.
- Calculate completeness against expected observation intervals and state the denominator and valid-data definition. Monitoring operational completeness and regulatory completeness are different quantities; a locally applicable regulatory procedure may use special schedules, forms, and exceptional-event rules.
- For low-cost/non-reference sensors, ask whether a collocation/calibration, drift, environmental effects, and reference-method comparison have been evaluated. A sensor’s performance can vary with humidity, temperature, concentration range, and time. Label supplemental/informational data as such unless its method and status justify more.

**Expected outcome:** a clean-but-auditable table with explicit units/time support, inclusion criteria, and a per-site/time coverage summary—not a black-box “clean” dataset.

## 2. Align time and space for the question

### Time

Parse timestamps explicitly; do not let pandas guess ambiguous local dates or silently mix naive and timezone-aware values. Establish whether source timestamps mark interval start, interval end, or an instantaneous observation. Convert to a common time zone before joins; account for daylight-saving transitions and possible repeated/missing local hours. Aggregate only after confirming the underlying cadence and applying an appropriate valid-sample/completeness rule. A daily mean based on 3 hours is not equivalent to one based on 24 hours. Regulatory averaging/rounding/completeness procedures are pollutant-specific—use the current governing method for a compliance claim, not a generic `resample().mean()`.

### Space

Validate coordinate order, units, plausible bounds, and site identity; inspect a map before analysis. Require a known CRS. `set_crs` assigns metadata; `to_crs` transforms coordinates. Do not perform distance or area calculations in longitude/latitude degrees. Use a suitable projected CRS or geodesic method appropriate to the region and measurement. GeoPandas spatial operations are planar.

Choose the operation from the target:

- **Monitor-to-monitor:** use stable station identifiers and compare each site’s documented coordinates/history; a nearby station is not interchangeable by default.
- **Monitor to administrative zone:** point-in-polygon join. Check points on borders, overlapping polygons, invalid geometries, and join cardinality; decide the tie rule rather than duplicating or arbitrarily assigning a station.
- **Monitor to raster/model:** extract by a documented cell rule (containing cell, cell center, nearest cell, or area-weighted neighborhood where appropriate). Record grid resolution/projection, nodata handling, cell-selection distance, and model time/units. A point monitor and a coarse cell represent different spatial support.

For every join, report unmatched and multiple matches, and validate a few known locations. `sjoin` commonly returns matches based on a selected spatial predicate; a successful call does not demonstrate that the chosen relationship is scientifically appropriate.

### Python pattern (adapt schema, do not paste blindly)

```python
import pandas as pd
import geopandas as gpd

# Read timestamps according to the provider's stated timezone/interval semantics.
df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
assert df["site_id"].notna().all()
# Example uniqueness check; key must represent the actual measurement support.
key = ["site_id", "parameter", "duration", "time"]
duplicates = df.duplicated(key, keep=False)

sites = gpd.GeoDataFrame(
    metadata,
    geometry=gpd.points_from_xy(metadata["longitude"], metadata["latitude"]),
    crs="EPSG:4326",  # only if metadata truly use lon/lat WGS84
)
areas = gpd.read_file("areas.gpkg")
assert sites.crs is not None and areas.crs is not None
sites_projected = sites.to_crs(areas.estimate_utm_crs())  # choose CRS appropriate to domain
areas_projected = areas.to_crs(sites_projected.crs)
joined = gpd.sjoin(sites_projected, areas_projected, how="left", predicate="within")
# Inspect zero/multiple area matches before merging the join back to observations.
```

`estimate_utm_crs()` is a convenience, not a universal projection choice (large/multi-zone domains may require another CRS). Confirm the installed GeoPandas version and predicate support.

### Geographic diagnosis before statistics

Plot or tabulate residuals and paired differences by site, environment, season and relevant geographic context before accepting an overall average. An unexpected residual concentration near highways, terrain transitions, coastal boundaries or sensor-network gaps may indicate real spatial heterogeneity, inappropriate spatial support matching, wind-dependent variability, or differing observation practices. Diagnose plausible mechanisms and coverage first; adjust methods only with an explicit scientific rationale.

A point sensor sampled at a model-grid location does not observe the same support as a cell mean. If mismatches vary with grid resolution, terrain, urbanity or time of day, state the representativeness limitation and compare defensible alternatives rather than forcing one unqualified overall accuracy score. Explicitly distinguish measured concentration, modeled concentration and population exposure.

## 3. Choose the comparison and report interpretable outputs

For a paired monitor/reference or monitor/model comparison, match only compatible observations by site/cell and time support, with an explicit tolerance if exact timestamps are unavailable. Do not let an implicit many-to-many merge multiply records. Report number of paired values and unmatched/missing fraction. Use a clear difference sign, e.g. `estimate - reference`.

Useful complementary summaries:

- Mean signed error/bias: direction and average offset.
- MAE: typical absolute error, in pollutant units.
- RMSE: emphasizes larger errors, in pollutant units.
- Correlation or regression: co-variation/linear relation, not absolute agreement. A high correlation can coexist with substantial systematic bias.
- Slope/intercept, scatterplot with 1:1 line, and residuals versus time/concentration: diagnose scaling, offset, drift, and conditional errors.

Calculate all paired metrics on the same explicitly selected rows, state units and sample size, and consider medians/robust summaries where outliers are important. Stratify by season, concentration range, site type, or meteorology only when relevant and report strata counts. Repeated hourly values are autocorrelated; ordinary independent-sample confidence intervals/tests can be overconfident. Use time/block-aware inference or keep the result descriptive unless inference is central and its assumptions are checked.

For comparing station groups (not paired records), summarize each site first when the target is site-level comparison; otherwise sites with more complete records receive disproportionate weight. State the weighting/aggregation. Report station counts and coverage because network composition and missingness can change the apparent group mean.

**Avoid:** correlation-only claims of agreement; comparing an annual regulatory design statistic with a simple arithmetic mean; pooling heterogeneous instruments/sites without checking method and support; interpreting a difference as a causal effect.

### Optional tested paired-metric helper

The package includes `aq_compare.py` with `paired_metrics(reference, estimate)`. It computes paired bias (estimate minus reference), MAE, RMSE, and Pearson r; omits pairwise `None` and non-finite values and returns null metrics when no pairs remain. It expects equal-length lists already aligned positionally. It does **not** join timestamps, harmonize units, quality-filter data, weight samples, or handle serial dependence. Use only after those decisions are made. Four self-authored arithmetic/edge-case checks were run; this is not independent scientific validation.

## 4. Map observations without overstating coverage

Default to mapping measured station values as points, with station locations and data coverage visible. Polygon summaries should state whether they average monitors equally, weight by observations/population/area, or represent something else; these choices answer different questions. A polygon mean from one monitor is not an area-wide measurement.

Interpolate only if the task needs a continuous surface and sampling design, spatial process, covariates, and domain support make that defensible. IDW, splines, kriging, and regression-based surfaces have different assumptions and uncertainty behavior. Select a method based on the data and purpose, not visual smoothness. Avoid extrapolating beyond supported areas; inspect clustering, barriers, gradients, and monitor representativeness. Validate predictions against held-out locations, preferably with spatially meaningful holdout when predicting to areas separated from training monitors; ordinary random splits may reward nearby spatial dependence. Compare the surface with a point-only map and show prediction uncertainty or clearly label it unavailable. Interpolation does not create observations.

For raster and choropleth maps, use meaningful fixed scales across periods being compared; include units, time window, valid monitor count/coverage, projection, and source. Avoid color breaks that imply thresholds unless they are relevant standards and correctly defined.

## 5. Air-sensor caveat

EPA’s PM2.5 sensor protocol gives performance metrics such as precision, bias, linearity and error for non-regulatory supplemental/informational use; its target values are tied to that protocol and purpose, not universal acceptance criteria. It states that testing results are not EPA certification or endorsement. Use an applicable reference-method comparison/collocation design and appropriate pollutant-specific validation. Do not use those PM2.5 targets as NAAQS thresholds or transfer them to another pollutant/device without justification.

### Geographic falsification checks

Before presenting the comparison, ask whether high/low sites and missing stations make geographic sense under the collection design and whether a reported difference could come from sampling support rather than a change in air quality. Compare maps of station locations, available periods, and error/bias where feasible. Investigate spatial clustering of missing or failed observations, geographic bias in site types, shifts in monitor coordinates, and interpolation/matching near grid or jurisdiction boundaries.

When results are sensitive to temporal support, site category, grid matching or completeness thresholds, report the sensitivity instead of selecting only the favorable setting. **Do not interpret spatial correlation as transport, exposure, health impact or causality without a corresponding model and evidence.** Add a short geographic interpretation that explicitly names what the monitoring design can and cannot represent.

## 6. Verify before interpreting

A compact QA gate:

1. **Metadata:** pollutant/method/unit/duration/timezone/CRS and flags documented; conversions and assumptions logged.
2. **Records:** counts by site, time, and flag before/after each filter; duplicates, impossible coordinates, invalid geometries, and null values investigated. Coverage denominators match expected schedules.
3. **Temporal aggregation:** inspect cadence and time-series plots; confirm interval boundaries, daylight-saving handling, expected number of inputs per aggregate, valid-data completeness, and no accidental partial periods.
4. **Spatial operations:** verify CRS and coordinate bounds; inspect map; check known site-to-polygon/cell assignments, boundary ties, unmatched rows, duplicate output keys, and plausible distances. Assert joins preserve expected row counts/cardinality.
5. **Statistics:** confirm one-to-one paired keys; report N and coverage; verify difference direction, units, and metric implementation with a hand-worked toy example. Compare tabular metrics to scatter/time residual plots; investigate surprising bias, range, seasonal, or site-specific patterns.
6. **Robustness:** re-run under reasonable alternative time tolerance, cell/polygon rule, or inclusion choice where ambiguous. If conclusions change, present the sensitivity and avoid a single overconfident result.
7. **Communication:** distinguish observations from estimates and regulatory metrics; state uncertainties, missingness, spatial/temporal support, and claims not justified by the available data.

A successful script exit is not validation. Assertions, visual inspection, counts, hand checks, and documented sensitivity analysis are evidence that the result matches the intended estimand.

## Geographic interpretation acceptance criteria

When comparing air-quality observations, establish whether the stations, time intervals and model cells observe the same pollutant and a sufficiently comparable atmospheric environment. Check the role of instrument siting, emissions, wind and terrain, source-specific quality flags, observation completeness and geographic coverage. Examine residuals and missingness by place and season; do not let one pooled error statistic conceal systematic local disagreement. Explicitly separate point-monitor measurements, regional model estimates and personal exposure. A valid join or reproducible numerical result does not establish spatial representativeness, regulatory compliance or cause without the corresponding sampling design and independent evidence.

## Evidence notes

The reusable decisions above are grounded in the associated recorded rules and source references packaged with this skill. Particularly relevant: EPA AQS data-handling material illustrates how parameter/method/unit/duration and completeness semantics matter (US AQS-specific, dated); GeoPandas API documents spatial-join semantics and planar operations; EPA PM2.5 sensor testing protocols are specifically non-regulatory; Solazzo et al. (2017) describe complementary bias, error-magnitude, association, and time/space breakdown in air-quality model evaluation. Confirm current local documentation and standards for the task at hand.

## What has been checked

The recommendations were researched against the cited source materials. No jurisdiction-specific standard, project schema, installed package version, sample dataset, independent validation task, or execution-based workflow test was available during this build. The code is an adaptable pattern, not a tested end-to-end pipeline. Do not treat this guide or its inclusion of references as a guarantee of regulatory correctness.

## Decision rules and supporting evidence

### reconcile-monitor-record-meaning

When: Before pooling or aggregating records across sites, instruments, pollutants, or averaging windows.

Action: Treat the observation as a measurement identified by pollutant/parameter, method or sensor, unit, duration/averaging period, timestamp convention, site, and quality/exception status. Inspect duplicate windows, permitted/invalid flags, completeness, and valid range; retain raw records and report exclusions. Harmonize only where a documented conversion or aggregation makes the supports comparable. Do not apply any one country's completeness or regulatory calculation as universal.

Limits: The AQS slide is a 2014 US EPA system-specific presentation and its exact flags, range rules and regulatory procedures are not general requirements. Apply jurisdiction- and pollutant-specific official standards for compliance claims.

Check: Create a per-site/pollutant/time-period audit: units and methods, timestamp timezone and cadence, duplicate keys, quality flag counts, invalid/out-of-range counts, expected versus observed intervals and coverage. Recompute after filtering and verify no duplicate measurement intervals remain.

Sources: [Microsoft PowerPoint - AQS_Data_Handling.pptx](https://epa.gov/sites/default/files/2015-09/documents/aqs_data_handling.pdf), [Microsoft PowerPoint - AQS_Data_Handling.pptx](https://epa.gov/sites/default/files/2015-09/documents/aqs_data_handling.pdf)

### align-observations-explicitly

When: When assigning points to polygons, comparing sites, or extracting gridded/model values for monitors.

Action: Choose spatial matching according to the estimand: exact station identity/coordinates for monitor comparisons; point-in-polygon for area assignment, explicitly resolving points on shared boundaries or overlapping polygons; grid-cell extraction using documented cell-center/containment/nearest rule and reporting footprint, units and distance. Reproject to a suitable common CRS before metric distance/area operations; never relabel CRS as a substitute for transforming coordinates. Align time zones and averaging intervals before joining; make temporal pairing and unmatched-record rules explicit.

Limits: A point assigned to a polygon or nearest model cell is not proof of representativeness; gridded pixels and point monitors have different spatial support. GeoPandas operations are planar and do not handle height/vertical information. Don't use nearest-neighbor or arbitrary tolerance without an objective basis and sensitivity check.

Check: Assert input CRS is known and geometries valid; inspect bounds against expected domain; test one known point/polygon and boundary point; check counts for unmatched and multiply matched records; report match distances/cell size and test conclusions under a defensible alternative pairing rule.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### compare-paired-values-not-correlation-alone

When: When quantifying agreement between monitoring sites, a sensor and reference instrument, or model/satellite output and observations.

Action: First construct a paired dataset at compatible pollutant, unit, temporal average and spatial support, then disclose coverage and N. Report signed bias (model/sensor minus reference convention stated), MAE and RMSE to capture magnitude, plus association (e.g. Pearson r) if useful; inspect scatter/residual and time-series plots and stratify by season, concentration range or conditions when scientifically motivated. Correlation describes co-variation, not absolute agreement; it cannot replace error metrics. For inference, avoid treating autocorrelated repeated hours as independent; use block/time-aware methods or descriptive language. Do not apply performance thresholds from a sensor report except to its intended protocol/use.

Limits: Metrics are sensitive to sample composition, missingness, temporal aggregation, outliers, concentration range and reference uncertainty. Metrics alone do not establish causation or regulatory equivalence. EPA PM2.5 targets cited are explicitly for non-regulatory supplemental/informational sensor applications.

Check: Assert one-to-one pairing keys and compatible units; calculate metrics from the same non-null paired rows and verify with hand-calculated toy values; report paired N and missing-pair fraction; compare against a plot of reference versus estimate with 1:1 line and inspect time-indexed residuals. Check bias sign convention and units.

Sources: [Evaluation and error apportionment of an ensemble of atmospheric chemistry transport modeling systems: multivariable temporal and spatial breakdown](https://doi.org/10.5194/acp-17-3001-2017), [https://cfpub.epa.gov/si/si_public_file_download.cfm?p_download_id=544837&Lab=CEMM](https://cfpub.epa.gov/si/si_public_file_download.cfm?p_download_id=544837&Lab=CEMM)

### map-what-data-support

When: When visualizing station data or proposing area-wide summaries or continuous pollution surfaces.

Action: Prefer station points/coverage maps and clearly scoped polygon summaries when monitor support is sparse, clustered, or nonrepresentative. If a continuous surface is needed and defensible, state the model assumptions and support domain, validate at held-out locations with a spatially meaningful split where possible, examine residual/error patterns and uncertainty, and show monitor coverage alongside the estimates. Avoid unsupported extrapolation and distinguish prediction from measurement.

Limits: No universal minimum monitor count or interpolation method can be prescribed without the pollutant, domain, sampling design, and purpose. Cross-validation assesses predictive performance under the selected split and is not proof of unbiased coverage or exposure validity.

Check: Compare predictions against held-out observed monitor values; report the split, spatial separation and sample size; inspect residual maps and prediction uncertainty; contrast with a map showing actual monitors and avoid prediction outside supported domain.

Sources: [Evaluation and error apportionment of an ensemble of atmospheric chemistry transport modeling systems: multivariable temporal and spatial breakdown](https://doi.org/10.5194/acp-17-3001-2017), [Evaluation and error apportionment of an ensemble of atmospheric chemistry transport modeling systems: multivariable temporal and spatial breakdown](https://doi.org/10.5194/acp-17-3001-2017)

### make-gis-pipeline-auditable

When: When implementing the comparison in Python using tabular, geospatial, and time-series operations.

Action: Record the input schema, package versions, CRS, timestamp semantics, filters, aggregation and join keys. Use explicit `to_crs` transformations and explicit spatial predicates/join type. Assert expected uniqueness, cardinality, units, geometry/coordinates, row counts, coverage and no accidental many-to-many expansion. Keep intermediate audit counts and test boundary, missing, duplicate and invalid-data cases. Check the installed library signatures/docs rather than assuming latest APIs.

Limits: Examples are patterns only and depend on package versions and input semantics. Assertions can validate implementation properties but cannot prove measurement accuracy, representativeness, or regulatory validity.

Check: Run small synthetic examples with known CRS, polygon interior/boundary/outside points, duplicate keys, nulls, and mismatched CRS; check exact matches, row counts, no duplicate output keys, and expected numerical outputs. Review the actual map and summary table.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Self-authored unit checks cover only the bundled paired-metric helper's arithmetic and selected missing/constant cases; no independent reference suite or unseen-task evaluation was available.
- The SKILL.md examples are adaptable patterns, not an end-to-end tested data pipeline; package versions, data schema, CRS, pollutant, sensor methodology, jurisdiction, averaging conventions, and regulatory procedures are task-specific.
- EPA AQS and PM2.5 sensor material are US- and purpose-specific; neither should be treated as universal regulatory requirements or certification.
- Interpolation and spatial holdout recommendations are general methodological guidance; no particular study area's sampling design or predictive surface was validated.
