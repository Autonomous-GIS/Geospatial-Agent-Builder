# Python GIS air-quality evidence interpretation

## Purpose and boundaries

Use this skill when inspecting, summarizing, mapping, comparing, or communicating pollutant evidence with Python GIS. Inputs may be monitoring tables/points, gridded observations or model products, satellite retrievals, emissions inventories, administrative boundaries, or mixed datasets. Treat provenance and scale as part of the measurement: a monitor reading, model estimate, satellite-derived column/product, and emissions rate are different kinds of evidence, not interchangeable concentrations.

Assume only that Python tools such as pandas, GeoPandas, xarray/rasterio may be available; inspect installed versions and data schemas. The task's pollutant, jurisdiction, time period, health/regulatory purpose and governing benchmark are unspecified. Do not fill these gaps by guessing. This skill supports descriptive and screening interpretation, not formal compliance determinations, exposure/health diagnosis, causal attribution, or jurisdiction-specific legal advice.

## Geographic process before air-quality interpretation

**Air quality varies through atmospheric processes; a monitoring dataset is an incomplete spatial and temporal sample of those processes.** Select analysis methods by pollutant behavior, terrain, emission sources, meteorology, monitor placement and coverage before computing averages or coloring a surface.

Distinguish ambient ground concentration, point monitor readings, emissions, satellite columns, modeled grid fields and personal exposure. Record each source's physical property, observation geometry/height, averaging interval, method and uncertainty. A monitoring site in a roadside microenvironment and a coarse grid-cell estimate do not describe identical spatial support.

For an unexpected high value, consider true source/plume conditions, time of day, wind, valley topography, siting/recording bias, calibration and data flags before rejecting or smoothing it. An empty/low-record region may be under-monitored rather than clean. Interpret geographic boundaries with attention to monitoring-network coverage, sensor changes and model extrapolation. A spatial join assigns a monitor to a zone, but does not measure every resident's exposure.

Use observed sites for observed site conditions; require a justified physical/statistical model and geographically relevant validation to infer a surface. Regulatory/health claims require the exact pollutant-specific standard, governing time window and valid observational design. **Interpretation record:** pollutant and support, source coverage and method, geography/process alternatives, aggregation model, uncertainty map and limits on exposure or causal conclusions.

## The core decisions

### 1. Establish what a record means before calculating

Create a small data contract before filtering or aggregating: pollutant/parameter and species, concentration versus emissions or other quantity, reported and standardized units, measurement method and provenance, observation versus modeled status, averaging/sample duration, timestamp convention/time zone, monitor/site or grid-cell support, and quality/null/exceptional-event flags. Resolve codes using the source's own current data dictionary; preserve original values and metadata. Never use a field name, numeric range, or map appearance as a substitute for metadata.

For EPA AQS raw data specifically:
- `Sample Duration` encodes the atmospheric averaging period; `Sample Value` is in the parameter's standard units, and date/time fields are local standard time at the monitor. Confirm the exact file schema/version and parameter/method codes.
- The observation time is the start of the represented interval; the atmosphere is sampled over start time plus duration. Do not casually shift timestamps to UTC or bin a sample into a different local day.
- Null-reason codes, informational qualifiers, QA qualifiers, and request-exclusion qualifiers have different meanings. A qualifier is not a universal invalid-data flag. Retain it, decode it, and follow the governing method for the intended analysis. A request to exclude is not proof that exclusion has been approved.

A minimal inspection pattern (adapt names only after confirming the schema):

```python
import pandas as pd

# Read codes as strings until decoded; keep raw source fields intact.
df = pd.read_csv(path, dtype={"parameter_code": "string", "duration_code": "string"})
print(df.shape, df.dtypes)
print(df[["parameter_code", "duration_code", "unit", "qualifier"]].nunique(dropna=False))
print(df["sample_value"].isna().value_counts(dropna=False))
```

Do not coerce unknown numeric codes, sentinel values, censoring substitutions, or missingness to zero. Check duplicates against the actual record key (often includes site/monitor, parameter, method, duration and timestamp), not timestamp alone. Convert units only with a documented, dimensionally correct conversion and preserve the source unit/value.

### 2. Match temporal and spatial summaries to support

A monitor is a point observation for a specific instrument/site, time interval, method and pollutant. A raster is a product at its grid's resolution/extent and time composite. A polygon is an administrative reporting unit. Spatially joining a monitor to a polygon attributes that point to a zone; it does not estimate an area-wide concentration or population exposure.

For temporal work, make the estimand explicit (e.g., observed hourly values at each monitor, daily maximum under a specified rule, or a monitor-year summary). Inspect expected sampling frequency, duplicates, missing intervals, duration, time zone and interval boundaries. Report counts and valid-data coverage alongside means, percentiles or maxima. Do not treat an incomplete period as comparable to a complete period without a justified completeness method. Regulatory completeness and averaging rules are pollutant-specific; there is no universal percentage or resampling convention.

For spatial joins, align CRS before predicates; choose `within`, `intersects`, or another predicate according to the boundary question. Points on borders can match multiple polygons under `intersects`, while a strict within predicate can leave boundary points unmatched. Count unmatched and multiply matched features, decide how to resolve them, and report that decision. Example, after verifying the CRS and predicate:

```python
points = points.to_crs(polygons.crs)  # transforms coordinates; do not merely relabel CRS
joined = points.sjoin(polygons[["zone_id", "geometry"]], how="left", predicate="within")
```

For rasters, inspect CRS, affine transform, bounds, resolution, NoData/masks, units, variable definition and time support before sampling or summarizing. Keep masks distinct from zero. Resampling changes the representation; select a method appropriate to the data type and purpose, and do not imply finer source resolution or greater accuracy. A monitor-to-raster comparison is a validation only when time, pollutant definition, units, spatial support and measurement/model uncertainty are aligned.

### 3. Decide if a benchmark comparison is warranted

Before comparing with any health guideline or regulatory standard, identify its authority and jurisdiction, effective date, pollutant, unit, averaging period, statistical form, eligible methods/data, completeness and spatial decision unit. Like must be compared with like. If a simple descriptive comparison is all the data allow, label it a screening comparison and identify the metric; do not say the site or area is in violation, compliant, safe, or unsafe on that basis.

For U.S. NAAQS, design-value calculations are pollutant-specific legal/statistical procedures, not a threshold applied to raw samples or a generic annual mean. Use the current governing CFR appendix and current official EPA data/design values. The PM2.5 appendix, for example, specifies eligible FRM/FEM measurements and prescribed annual and 24-hour metric computations. If data eligibility, prescribed completeness, event treatment, rounding, or calculation cannot be established, give a descriptive summary and state what prevents a regulatory conclusion. Do not generalize PM2.5 rules to other pollutants.

A health guideline comparison is not individual clinical advice or proof of causation. An observed concentration alone does not determine an individual's dose or risk. Communicate units, period, location/support, product type, benchmark version, coverage, and uncertainty next to any headline result.

### 4. Select spatial methods by evidence, not visual appeal

Use direct observations for what monitors measured at named sites. Use model, satellite or fused products to describe that product's estimates, with its documentation and uncertainty; do not relabel them as observed ground measurements. Use polygon overlays for assignment and aggregation only when the estimand and weighting are clear. A simple average of monitor points is a mean of those monitors, not necessarily a population- or area-weighted mean.

First ask whether the pollutant's geographic variability, meteorological/terrain context, station design and observation density can support an area-wide estimate at the requested scale. Interpolate only if these conditions, temporal alignment, spatial dependence and intended use support it; otherwise retain the original site observations or source grid as the more defensible geographic account. State model, projection, domain, predictors/assumptions and grid resolution; validate using held-out data and diagnostics appropriate to spatial dependence, map residuals and uncertainty, and show distance/coverage relative to monitors. Spatial interpolation cannot create new observations or capture unobserved fine-scale variation; uncertainty generally grows in poorly supported areas. If validation is absent, show the monitors or source grid without inventing a smooth high-resolution surface. Avoid extrapolation beyond supported locations. Do not infer causation or exposure from a concentration surface without a suitable exposure design.

## Python GIS implementation and quality checks

- Use pandas for explicit parsing and grouping; GeoPandas for point/polygon operations; rasterio/xarray for rasters/grids. Check package and file versions and function signatures instead of assuming current APIs.
- Separate a cleaned analysis table from immutable raw input; retain a reproducible transformation log, filter reasons, code dictionaries, data source/retrieval date and CRS.
- Make units, timezone, interval convention, geometry CRS, and no-data policy explicit. For longitude/latitude coordinates, assign the correct source CRS only if known; use `to_crs` to transform. Never assign a projected CRS by changing metadata alone.
- Validate joins: CRS equality, geometry validity, predicate support, unmatched/multiple matches and before/after row counts. Validate summaries by comparing group totals/counts to contributing rows and by hand-checking a few records.
- Validate rasters with metadata and masks, not just plotted colors. Plot observations and boundaries together; verify alignment, extent, legend units, class breaks, NoData rendering and a few sampled values. A visually plausible map is not evidence of a valid calculation.
- Check time windows across midnight/year boundaries, daylight-saving transitions where relevant, missing samples, repeated timestamps and interval duration. EPA AQS local standard time has source-specific semantics; do not silently substitute local civil time or UTC.
- Preserve enough intermediate outputs to reproduce results: counts per site/time/polygon, exclusions and reasons, coverage metrics, spatial support and uncertainty/validation diagnostics.

### Geographic interpretation checks before model approval

For apparent hotspots, smooth gradients, monitoring gaps and sudden temporal changes, inspect raw measurements and site environments alongside emission sources, terrain, meteorology and data provenance when available. Ask whether differences track site changes, observation completeness, acquisition boundaries or spatial extrapolation. For models intended to generalize to new geography, use geographically independent holdouts or an appropriately designed spatial validation; random nearby monitor holdouts can be overoptimistic. Describe plausible explanations that cannot be separated from available evidence instead of asserting a plume, population exposure or cause from a visually compelling map.

### A useful verification sequence

1. **Input contract:** inspect metadata, units, code lists, method/provenance, CRS/grid, timestamp/timezone, duration, flags, nulls and spatial support.
2. **Transformation invariants:** ensure unit conversions preserve expected dimensions; date/interval calculations do not create impossible durations; reprojection leaves intended locations aligned; joins do not silently multiply or lose observations.
3. **Completeness and aggregation:** compare observed to expected cadence; report valid counts and coverage; reproduce a few group statistics manually; ensure denominators are explicit and no-data is not treated as zero.
4. **Spatial validation:** map points with boundaries/grid, inspect edge and unmatched cases, test a known coordinate or pixel, and reconcile summaries with included records.
5. **Interpretation:** check the benchmark's exact current source and method; use official design values or reproduce the full specified calculation. Distinguish descriptive pattern, screening comparison, and formal determination.
6. **Communication:** state what was measured/estimated, where/when, source/method, units and averaging period; report sample/coverage and uncertainty. State key assumptions and known gaps; do not overclaim representativeness, causal effect, or regulatory meaning.

Expected outcome: a traceable analysis whose summary/map retains the distinction between measured and modeled evidence, includes applicable coverage and uncertainty, and makes a bounded claim supported by metadata and an explicit method. If key metadata are missing, still report what can be safely described (e.g., observed values by source-record label) while marking unsupported interpretations as unresolved.

## Evidence notes and source currency

These references ground the source-specific examples and core cautions; consult the version applicable to the actual data and jurisdiction:
- US EPA, [AQS Format](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html) and [AQS Code List](https://www.epa.gov/aqs/aqs-code-list): AQS fields, standard units, sample duration, local-standard-time date, null values and qualifier codes.
- US EPA, [AQS Raw Data Introduction](https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Raw%20Data%20Intro.html): interval start convention and distinctions among informational, request-exclusion and QA qualifiers.
- GeoPandas, [Spatial Joins](https://docs.geopandas.org/en/latest/gallery/spatial_joins.html): joins use geometric predicates and the example aligns projection references.
- Kelly et al., *JAMA Network Open* (2024), [Racial and Ethnic Disparities in Regulatory Air Quality Monitor Locations in the US](https://pmc.ncbi.nlm.nih.gov/articles/PMC11618472/): monitor point support, potential representativeness gaps and growing uncertainty with interpolation distance; this is general caution, not validation of an arbitrary pollutant surface.
- 40 CFR Appendix N to Part 50, [PM2.5 NAAQS interpretation](https://www.law.cornell.edu/cfr/text/40/appendix-N_to_part_50): accessed through Cornell LII as a text copy; confirm current official eCFR before regulatory work. This is a pollutant-specific illustration only.

This build checked source text for the quoted semantics above. No pollutant-specific benchmark suite, dataset-specific QA, GIS helper execution, independent test set, or comparative skill evaluation has been performed.

## Decision rules and supporting evidence

### aq-data-contract

When: Before interpreting measurements, thresholding, or aggregating air-quality records, especially AQS downloads or unfamiliar datasets.

Action: Build a data contract for pollutant/parameter, units, method/provenance (monitor observation, model, satellite, emissions inventory), duration/averaging period, time basis and interval convention, location/spatial support, and data-quality/null flags. Decode code fields from the source version's metadata. Keep qualifiers and null-reason fields; do not drop all flagged records automatically. Distinguish informational/QA flags from regulatory exclusion determinations. Treat reported units and duration as semantic inputs, not incidental columns.

Limits: AQS field semantics are AQS-specific; other portals may encode duration, units, timestamps and flags differently. Flags alone do not establish legal validity or invalidity. Missing metadata means qualify or defer claims rather than infer.

Check: Compare values against authoritative data dictionary and method metadata; inspect representative rows and units, distinct parameter/duration codes, timestamp range/time convention, null reasons and qualifier categories. Check duplicate keys and plausible ranges with method-specific context. Confirm any conversion by dimensional analysis and preserve original values.

Sources: [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [Raw Data Introduction — Transaction Format Guide](https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Raw%20Data%20Intro.html), [Raw Data Introduction — Transaction Format Guide](https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Raw%20Data%20Intro.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html)

### support-first-summary

When: When aggregating measurements across time or assigning point/raster observations to polygons or comparing geographic units.

Action: Make temporal intervals and spatial support explicit first. For monitors, report site/monitor identity, coverage and valid observation counts; do not average sites into a polygon without an explicit estimand/weighting rationale. For time summaries, align local/UTC conventions and interval start/end; check expected versus observed cadence and valid-data completeness before calculating means, percentiles, or daily metrics. For polygons, transform CRS deliberately, choose predicate according to boundary meaning, inspect unmatched and multiply matched points, and state that a monitor's polygon assignment does not make it representative of all residents/area. For rasters, inspect CRS, transform, pixel size, extent, NoData, variable units and temporal composite; sampling/area summaries preserve product support, not ground truth.

Limits: No universally correct aggregation or polygon weighting exists. A polygon summary based on a few monitors is not equivalent to spatially averaged exposure; counts by monitor are not area-weighted. Temporal completeness rules vary by pollutant, product, purpose, and governing standard.

Check: Before/after row counts; group record counts, valid counts, and temporal coverage; inspect timezone and interval edges; check CRS equality before joins or raster sampling; count points intersecting 0, 1, or multiple polygons and resolve boundary duplicates; map several records over boundaries and raster pixels; reconcile polygon/raster summaries to contributing records.

Sources: [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [Raw Data Introduction — Transaction Format Guide](https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Raw%20Data%20Intro.html), [Spatial Joins — GeoPandas 1.2.1.dev7+g099b0e876.d20261029 documentation](https://docs.geopandas.org/en/latest/gallery/spatial_joins.html), [Spatial Joins — GeoPandas 1.2.1.dev7+g099b0e876.d20261029 documentation](https://docs.geopandas.org/en/latest/gallery/spatial_joins.html)

### benchmark-not-naive-threshold

When: When the user asks whether measurements exceed a standard/guideline or asks for regulatory, health, or public-facing risk interpretation.

Action: First establish benchmark authority, jurisdiction, pollutant, units, averaging period, statistical form, effective date, eligible measurement methods, data completeness/validity and spatial decision unit. If doing a screening comparison, label it clearly and compare only like-for-like metrics; show the benchmark source/date and method. Never equate raw-hourly threshold hits, a product's pixel value, or a simple annual mean with a regulatory attainment/compliance result. For U.S. NAAQS, obtain current governing CFR appendices and approved design values/data; calculate only if the precise pollutant-specific method and suitable records are available. Otherwise report descriptive evidence and what remains unknown.

Limits: Regulatory benchmarks are jurisdiction- and time-specific. Health guideline comparisons are not individualized clinical advice or proof of causal harm. A single exceedance observation does not establish regulatory nonattainment; legal determinations may involve formal eligibility, completeness, exceptional-event treatment, and prescribed design-value computations.

Check: Verify exact current regulatory/guideline text and effective date at governing official source; match pollutant, units and averaging form; independently recalculate from eligible records using prescribed completeness/rounding/statistical rules, or use official design values. Clearly report metric and decision unit, data completeness, treatment of qualifiers/events, and caveat if only descriptive screening.

Sources: [40 CFR Appendix N to Part 50 - Interpretation of the National Ambient Air Quality Standards for PM2.5](https://law.cornell.edu/cfr/text/40/appendix-N_to_part_50), [40 CFR Appendix N to Part 50 - Interpretation of the National Ambient Air Quality Standards for PM2.5](https://law.cornell.edu/cfr/text/40/appendix-N_to_part_50), [Raw Data Introduction — Transaction Format Guide](https://aqs.epa.gov/aqsweb/documents/codingmanual/html/fromdatabase/Raw%20Data%20Intro.html)

### method-fit-and-uncertainty

When: When choosing among monitor summaries, polygon overlays, raster sampling, interpolation, model/satellite products, or when mapping air-quality values between observation locations.

Action: Match method to evidence and question. Use direct monitors to describe measured values at named sites; use gridded model/satellite data to describe that product's estimates/support, not as observed site measurements. Use polygon joins for geographic attribution, not inference of spatial coverage. Interpolate only when the pollutant/process, station network, spatial autocorrelation, and use case support the model; justify projection, parameters, barriers, and domain; use cross-validation or external validation, map residuals/uncertainty and distances to monitors, flag extrapolation/out-of-domain areas, and compare against a non-interpolated view. If uncertainty/validation is unavailable, provide observations or source grid without presenting smooth high-resolution precision.

Limits: Interpolation methods do not create observations or recover unmeasured small-scale variation. Validity differs by pollutant, terrain, meteorology, time window, sensor network, and purpose. An observational map is not an exposure or causal health map. Do not assert a general uncertainty law or apply one model without local diagnostics.

Check: Record source/method/CRS, interpolation domain, assumptions, output grid and support; perform spatially blocked or otherwise justified validation to avoid overly optimistic random-neighbor validation, inspect residual bias and error by location/time and monitor density, compare with held-out data or a baseline, quantify uncertainty, and visually flag areas far from observations. Verify map legends and never label modeled/interpolated fields as direct observations.

Sources: [Racial and Ethnic Disparities in Regulatory Air Quality Monitor Locations in the US](https://pmc.ncbi.nlm.nih.gov/articles/PMC11618472), [Racial and Ethnic Disparities in Regulatory Air Quality Monitor Locations in the US](https://pmc.ncbi.nlm.nih.gov/articles/PMC11618472), [Spatial Joins — GeoPandas 1.2.1.dev7+g099b0e876.d20261029 documentation](https://docs.geopandas.org/en/latest/gallery/spatial_joins.html)

### implementation-audit

When: Before reporting any Python-generated air-quality statistic, overlay, raster sample, or map as a result.

Action: Use explicit schema and data types; preserve raw records and metadata; decode codes; validate units, intervals, duplicate keys, missingness and flags; transform—not relabel—known CRSs; explicitly choose join predicate and audit match cardinality; respect raster masks/NoData and metadata; expose aggregation denominators and coverage. Test a small hand-calculable subset, inspect intermediate counts, reconcile output to inputs, and visually check spatial alignment/legend. Include provenance and method details sufficient for another analyst to reproduce.

Limits: Implementation examples and API behaviors depend on library/data versions. A passing computational check establishes code behavior, not scientific validity, representativeness, regulatory acceptability, or causality.

Check: Run hand-calculable tests for time-bin boundaries, unit conversions, missing/no-data behavior, duplicates and spatial joins (including edge/unmatched points); compare actual outputs and row counts to expected results. Inspect CRS, mask, grid extent and map overlays. Reconcile summary counts and values back to source records; preserve test inputs, software versions and output provenance.

Sources: [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [Spatial Joins — GeoPandas 1.2.1.dev7+g099b0e876.d20261029 documentation](https://docs.geopandas.org/en/latest/gallery/spatial_joins.html), [Spatial Joins — GeoPandas 1.2.1.dev7+g099b0e876.d20261029 documentation](https://docs.geopandas.org/en/latest/gallery/spatial_joins.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance; no executable helper code or current run_checks test cases were supplied or run.
- No independently supplied reference tests or comparative evaluation were available; structural review and source-text inspection do not establish semantic correctness or improved performance.
- Air-quality benchmarks and legal methods depend on pollutant, jurisdiction, effective date and official data; the build did not validate any current standard implementation. The cited Cornell-hosted CFR text is secondary and directs the future agent to verify official eCFR.
- No specific input schema, dataset, pollutant, or GIS library version was stipulated; code examples are illustrative and need adaptation and testing in the target environment.
