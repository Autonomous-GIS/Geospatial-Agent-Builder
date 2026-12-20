# Python GIS for air-quality evidence interpretation

## Purpose and boundaries

Use this skill to assess and analyze spatial air-quality evidence in Python: station observations, low-cost sensors, satellite/retrieval products, chemical-transport or statistical model grids, emissions inventories, and population/context layers. The objective is a defensible answer to the actual question—not a particular map or workflow. Tailor each analysis to pollutant, jurisdiction, period, intended use, and data support.

This is not a substitute for a regulator's attainment/design-value calculation, validated atmospheric modeling, source apportionment, causal analysis, or health advice. Ambient concentrations are not personal exposures. If the question depends on a jurisdictional standard or AQI, find its current official definitions and procedures; never silently import another jurisdiction's thresholds. Where facts are absent, proceed with clearly labeled descriptive/exploratory results when useful, and withhold claims that depend on the missing facts.

## Core concepts: identify what the numbers mean

Do not combine data until you know what each number represents. Distinguish:

- **Reference/FEM/FRM monitoring observations:** Measurements at particular sites and times; quality-controlled regulatory observations may support regulatory uses under applicable procedures. A point does not represent its surrounding polygon automatically.
- **Low-cost sensors:** Potentially useful for local trends or exploratory networks; accuracy and reliability vary with technology, components, environment, and operation. Check QA, collocation against an appropriate reference, correction method, and whether conditions at the collocation site transfer to deployment sites. Do not automatically discard sensor data, but do not treat an unvalidated sensor as a regulatory monitor.
- **Modeled/reanalysis grids:** Estimates over grid cells and time steps, conditional on model, inputs, resolution, and validation. They are not observations. Satellite products may represent a retrieval/column quantity rather than surface concentration; check product documentation before interpreting as breathing-level air.
- **Emissions:** Source releases or inventory estimates, not ambient concentrations. An emissions map alone does not establish where, when, or how much people inhale.
- **AQI / standards / guidelines:** Derived reporting index, legal standard, and health-based guideline are distinct things. AQI is not a concentration. A guideline is not necessarily a legal limit. A crude threshold count is not automatically a regulatory exceedance or design value.

For every variable record pollutant/species and size fraction (e.g. PM2.5 vs PM10), units, averaging window, timestamp/timezone, location or grid support, provenance/version, instrument/model type, quality flags, calibration/correction, missing-value convention, and any applicable standard/version. Preserve raw input and make processed fields traceable.

## Atmospheric evidence is conditioned on geographic process and observation

**An air-quality map or comparison must be interpreted in light of how air moves and where each measurement was taken.** A station sample, near-road sensor, satellite retrieval, emissions inventory and chemical transport model describe different geographic objects. Establish the pollutant and spatial/temporal claim before choosing which arrays or points to combine.

1. **Define the atmospheric question:** fixed-monitor pollution, upwind/downwind gradient, transport episode, regional modeled concentration, population-weighted ambient exposure or regulatory indicator each requires different measurements and temporal support.
2. **Assess source geography:** monitor placement, inlet height, local land use, emissions, meteorology, terrain and instrument quality shape representativeness. Sparse monitors do not imply clean conditions between sites, and a satellite pixel is not a point-level ground observation.
3. **Match geography and time:** distinguish averaging periods, local day versus UTC, seasons and meteorological episodes, spatial footprints and missing observations. A surface interpolated across a mountain or coastline may invent physically implausible gradients.
4. **Select the comparison/estimator:** use site measurements for site claims; use a validated field model for continuous regional inference; use population location/weights for an explicitly modeled population-ambient concentration, not personal exposure. Pollution concentrations, AQI and emissions are different constructs.
5. **Test geographic alternative explanations:** spatial disparities may reflect real sources, wind and terrain, monitor siting, source calibration, period selection or uneven observation footprints. Compare plausible explanations before assigning cause or regulatory status.

**Required decision record:** pollutant and atmospheric process, observation provenance/footprint/time, geographic context, selected metric and spatial operator, quality/coverage, model assumptions, uncertainty and bounded interpretation.

## Decision workflow

### 1. Match evidence to the question

Clarify whether the task asks for observed levels, temporal trends, spatial contrasts, regulatory status, an AQI, emissions context, or an exposure proxy. A dataset fit for trend exploration may not be fit for compliance assessment. Identify the population/geography, baseline and comparison period, and the metric before analysis. If these remain unspecified, state assumptions and keep results descriptive.

Inspect data before mapping:

- Tabulate row counts, duplicate keys, missingness, valid/invalid quality flags, units, plausible ranges, sites, and time coverage.
- Parse timestamps explicitly; check daylight-saving/timezone and local-day vs UTC-day effects. Do not aggregate hourly values to a daily metric until the pollutant's defined averaging window and valid-data/completeness rules are known.
- Preserve missing values as missing, not zero. Investigate negative values rather than clipping automatically: small negatives can occur near zero due to measurement uncertainty; large/persistent negatives or sensor faults need flags and source-specific treatment.
- Compare a few records and metadata with the provider's definitions. Numeric precision is not evidence of accuracy.

If essential metadata are missing, state what can still be described (e.g. reported values and coverage) and what is blocked (e.g. regulatory exceedance or AQI interpretation).

### 2. Align temporal and spatial support before comparison

A valid comparison requires compatible pollutant definitions, units, averaging windows, time zones, coverage periods, and QA. Make conversions explicit and reversible. Do not compare a 1-hour maximum directly with a 24-hour average or mix annual means with daily thresholds.

**Vector data (GeoPandas):** inspect `.crs`, geometry validity and bounds. `set_crs()` assigns known CRS metadata; it does not transform coordinates. Use `.to_crs(target_crs)` when coordinates must be transformed. Choose a spatial predicate deliberately (`within`, `intersects`, etc.); boundary-touching points and overlapping polygons can yield zero, one, or multiple matches depending on predicate and geometry. Inspect unmatched/duplicated joins. Use a suitable projected CRS for distance/area calculations, not raw longitude/latitude degrees.

```python
# Illustrative pattern: confirm these columns and CRS from the input metadata.
points = points.to_crs(polygons.crs)
joined = points.sjoin(polygons[["area_id", "geometry"]],
                      how="left", predicate="within")
# Check join cardinality, unmatched points and boundary cases before aggregating.
```

A point-in-polygon join attaches a site to a polygon. It does not estimate concentration across the polygon. If points on boundaries matter, define a tie-breaking rule and test it.

**Raster data (Rasterio / rioxarray / xarray):** inspect CRS, transform, extent, resolution, dimensions, band/time coordinate, nodata and mask. Reproject polygon geometries to the raster CRS before masking or zonal extraction. Confirm that the result contains valid pixels; all-nodata output can indicate CRS/extent mismatch. Do not treat nodata as zero. When a grid change is needed, resampling recalculates values and every method interpolates in some way. Choose according to variable type and question (e.g. nearest for classes; a defensible continuous method for continuous concentration), preserve masks, and document changed resolution/grid. Resampling is not a remedy for different averaging periods or missing observations.

For administrative summaries, state whether pixels are selected by center or any-touch, how partial cells/area are handled, and whether weighting is by cell area. A simple cell mean is not necessarily an area-weighted mean, especially with geographic grids or unequal cell areas. Report valid-cell count/coverage with each statistic.

### 3. Choose the method that the evidence can support

- **Station trends / comparisons:** aggregate at the documented time basis and site, apply source QA flags and completeness rules, then compare equivalent seasons and coverage. Show monitor locations/counts and missing periods. Monitor siting may systematically undersample some environments.
- **Gridded concentration summaries:** use zonal statistics when the grid is the relevant modeled/retrieval estimate. Report grid resolution, period, valid pixels and method. Avoid claiming finer neighborhood variation than the product supports.
- **Spatial interpolation:** use only when a continuous surface is needed and assumptions (spatial process, station distribution, temporal stability, covariates) are defensible. Validate using held-out sites or periods, inspect residuals and compare against a non-interpolated display. A smooth surface is not validation and does not remove sparse/biased sampling.
- **Population-weighted ambient concentration:** only with compatible population and concentration support. A common descriptive estimate is `sum(C_i * P_i) / sum(P_i)` over valid cells, where `C_i` is cell concentration and `P_i` population. Match grid/area carefully, describe population year and missing coverage, and report unweighted alternatives where useful. This remains an ambient concentration proxy—not personal exposure—because indoor infiltration, mobility and time-activity are omitted.
- **Emissions/proximity overlays:** describe spatial coincidence or proximity only. Attribution requires source, meteorology, chemistry, transport and design evidence beyond an overlay.

Do not average a few monitor observations and label the result an area-wide mean without explaining site selection and weighting. Do not infer causation from mapped association.

### 4. Interpret AQI and threshold metrics carefully

For AQI, identify the system, version, reporting area, pollutant-specific averaging rules, concentration units, breakpoint table and truncation/rounding steps. For U.S. AQI, use current EPA/AirNow guidance and breakpoints; pollutant subindices are calculated from their defined concentrations and the reported AQI is based on the highest applicable subindex. Report the critical pollutant and, where useful, the concentration and averaging time alongside AQI. The EPA technical document inspected for this skill is dated 2012: it supports the general calculation structure (truncate concentration, find its breakpoint interval, calculate subindex, round), not use of its old breakpoint values for current reporting.

For a standard or guideline comparison, first establish jurisdiction, effective version, averaging period, units, statistic/design-value formula, site eligibility and data completeness rules. A map of raw values above a threshold is exploratory screening, not a legal attainment determination. Do not apply a threshold to a different averaging time, or compare AQI categories as if they were equal concentration increments.

### 5. Communicate strength, uncertainty, and expected outcomes

A useful result should let another analyst reconstruct what was done. Include source/product/version, pollutant and units, time period and averaging, spatial support/resolution, CRS and boundary vintage, QA and exclusions, aggregation/resampling/interpolation/weighting choices, coverage/missingness, and uncertainty or sensitivity checks. Keep observations, modeled estimates, and interpretations visibly distinct.

Use claims proportional to evidence: “measured at these monitors during the sampled hours,” “estimated in this model grid,” or “population-weighted ambient concentration proxy.” Avoid “neighborhood exposure,” “caused by,” or “safe/unsafe” unless additional evidence specifically supports it. Maps must show units, time basis, legend, source, missing-data treatment and monitor/grid footprint; do not imply full coverage where none exists.

Expected outcomes: a validated, documented dataset; a reproducible summary/map matched to the evidence support; a statement of coverage and material uncertainty; and explicit boundaries on regulatory, exposure, causal, or health interpretation. If no defensible surface can be made, a point map or table of station/time results is still informative.

## Python implementation notes

Use the simplest installed tools; check versions and APIs rather than assuming an environment:

- `pandas` for timestamps, quality flags, grouped summaries and completeness tables.
- `geopandas` / `pyproj` for vector CRS, spatial joins, boundaries and station maps.
- `rasterio` or `rioxarray` / `xarray` for raster metadata, masks, reprojection, time dimensions and windowed processing.
- `numpy` for numerical operations while preserving masked/nodata values.

Keep each transformation in a named step; never silently overwrite raw concentration fields. Store parameter choices (CRS, time zone, predicate, resampling, nodata, threshold version) with outputs. Avoid assuming a shapefile or CSV has CRS metadata; establish it from authoritative source documentation, not guesswork. For large rasters, process windows or use lazy xarray/Dask workflows if available rather than loading everything into memory.

### Geographic plausibility and alternative-explanation checks

Review a roadside monitor and a regional-background monitor, an area with no instruments, a site exposed to prevailing winds/terrain barriers, and an apparent raster boundary hotspot where relevant. Compare the conclusion with observations actually available at the reported dates; determine whether a station mix, wind shift, source footprint or model assumptions explain the pattern. Where interpolation is involved, use an independent or spatially appropriate holdout where feasible. A clean geospatial join or high-resolution grid does not establish personal exposure, regulatory exceedance or spatially representative concentration.

## Verification and common failure checks

Before accepting results, independently check:

1. **Semantics:** sample records agree with metadata for pollutant, unit, time basis, provenance and flags; derived fields have documented formula/version.
2. **Time:** manually recompute a small group; verify local/UTC date boundaries, averages and completeness; distinguish absent data from zero.
3. **Geometry:** inspect source/target CRS and bounds; plot stations over the boundary; check unmatched and multiply matched stations and test a known point/polygon.
4. **Raster:** confirm transform, CRS, extent, nodata mask and valid output cells; inspect a few cells against source values; document any reprojection/resampling and boundary inclusion.
5. **Numerics:** compare a tiny hand-calculated group/zonal statistic and a derived indicator to an independent calculation or official example. Check units, rounding and threshold behavior at boundaries.
6. **Sensitivity:** test consequential alternatives (time coverage, aggregation, weighting, pixel inclusion, resolution, sensor correction); report whether the main finding changes.
7. **Communication:** ensure the map and text describe the same units, period, source, spatial support and uncertainty. A visually plausible map is not a correctness test.

Common errors are: treating a model or sensor as reference data; using emissions as concentrations; interpreting AQI as concentration; mixing averaging periods/time zones; using `set_crs` instead of reprojection; performing distance/area calculations in geographic degrees; ignoring nodata or empty geometries; assuming spatial joins are one-to-one; interpolating sparse points without validation; treating monitor values as area-wide values; silently changing grids or clipping negatives; interpreting a guideline as law; and presenting ambient concentration as personal exposure or causal health risk.

## Evidence and limitations

The guidance above draws on EPA's Enhanced Air Sensor Guidebook (2022) for sensor performance and collocation; EPA's AQI technical assistance document (2012) for the general AQI calculation sequence (not current breakpoints); GeoPandas spatial-join API documentation; and Rasterio resampling documentation. GIS API details can vary by installed versions—check the local environment. No user-specific dataset was supplied. No executable helper or independent answer-set evaluation is part of this skill build; the verification procedures are guidance, not evidence of tested package-level correctness.

## Decision rules and supporting evidence

### classify-source-before-analysis

When: When input includes air measurements or an air-quality layer and its semantics are not immediately certain.

Action: Classify each field/data product as a reference/FEM/FRM observation, low-cost sensor, satellite/retrieval, modeled/reanalysis concentration, emissions inventory, AQI, or health/population layer. Record pollutant species/size fraction, units, temporal averaging, location/support, quality flags, provenance/version, and nodata before combining sources; preserve raw data and label derived/calibrated values.

Limits: A monitoring label or high numeric precision does not establish representativeness or regulatory status. Do not treat emissions as ambient concentrations, AQI as concentration, or a model grid as observations. Sensor usability depends on the question and documented QA; reject neither automatically nor endorse unvalidated values.

Check: Read source metadata/data dictionary and a sample record; compare measurement units, pollutant, time basis, coordinates, and flag meanings to provider documentation. Summarize duplicate/missing/invalid records and document any sensor collocation or correction method.

Sources: [Enhanced Air Sensor Guidebook (2022)](https://cfpub.epa.gov/si/si_public_file_download.cfm?Lab=CEMM&p_download_id=545843), [Enhanced Air Sensor Guidebook (2022)](https://cfpub.epa.gov/si/si_public_file_download.cfm?Lab=CEMM&p_download_id=545843)

### align-time-and-space

When: When comparing sources or aggregating observations/grids across dates, stations, polygons, or resolutions.

Action: First align pollutant definition, unit, averaging window, timezone/date convention, and period coverage. For vector joins, verify and transform to a common CRS with to_crs (never merely relabel via set_crs); choose an explicit predicate such as within/intersects and inspect boundary matches and duplicates. For rasters, compare CRS, affine transform, resolution, extent, band, mask/nodata and time slice; warp only when needed, selecting resampling by data type and analytical objective. Summarize observation counts and spatial/temporal coverage alongside the statistic.

Limits: Resampling changes values and cannot harmonize different averaging periods or create observations. Point-monitor values joined to polygons remain site observations, not polygon-wide exposure. Raster-cell area/weighting and boundary-pixel inclusion can affect zonal statistics. State aggregation support and boundary vintage.

Check: Assert non-null CRS, inspect bounds/geometry validity, check point counts before and after joins and unmatched points, inspect representative boundary cases, and verify raster grids/masks. Recompute one hand-checkable time group or polygon from raw values; record the resampling and zonal-inclusion settings.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [https://rasterio.readthedocs.io/en/stable/topics/resampling.html](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

### derive-indicators-correctly

When: When asked to interpret or calculate an AQI, guideline comparison, threshold exceedance, annual statistic, or other derived air-quality indicator.

Action: Use the official method for the pollutant, jurisdiction, version and time basis. For U.S. AQI, obtain current pollutant-specific breakpoints and averaging rules from EPA/AirNow; follow concentration truncation/rounding and breakpoint calculation precisely, calculate pollutant subindices and report the maximum with its critical pollutant. Keep the underlying concentration and unit visible. Treat standards, health guidelines, AQI categories and descriptive thresholds as distinct concepts; a simple threshold count is not automatically a regulatory exceedance or design value.

Limits: The EPA AQI source acquired here is dated 2012 and is evidence for the calculation structure only, not contemporary breakpoint values. Regulatory attainment requires jurisdictional design-value formulas, completeness, site eligibility and exceptional-event rules, not a quick GIS comparison. Do not equate a health guideline with law or infer a health outcome from a category label.

Check: Independently calculate a test concentration spanning a known pair of official breakpoints and compare with authoritative EPA/AirNow output; verify rounding, pollutant-specific averaging, truncation, units and selected maximum. For standards, use the controlling jurisdiction's current regulation and completeness method.

Sources: [Technical Assistance Document](https://nepis.epa.gov/Exe/ZyPDF.cgi/P100FD3G.PDF?Dockey=P100FD3G.PDF), [Technical Assistance Document](https://nepis.epa.gov/Exe/ZyPDF.cgi/P100FD3G.PDF?Dockey=P100FD3G.PDF), [Technical Assistance Document](https://nepis.epa.gov/Exe/ZyPDF.cgi/P100FD3G.PDF?Dockey=P100FD3G.PDF)

### choose-spatial-support

When: When converting point or gridded air-quality evidence into mapped surfaces, neighborhood or administrative summaries, or proximity comparisons.

Action: First determine whether the scientific claim is about actual monitoring sites, physically transported pollutant fields, emissions context or a population-weighted estimate, and evaluate meteorology, siting and measurement support. Then choose the simplest scientifically valid operation: map observed stations as points; summarize monitor values over compatible times/sites while showing coverage; use raster zonal summaries only for suitable gridded fields; interpolate only with an explicit validated model and cross-validation; use emissions overlays only as emissions context. Label pixel size, site count, boundary method, and whether aggregation is area-, cell-, monitor-, or population-weighted. For population-weighted concentration, state the formula and population year/geography; do not call it personal exposure.

Limits: A monitor-to-polygon join locates a monitor, it does not estimate concentration throughout the polygon. IDW/kriging or smoothing does not overcome sparse or biased siting. Population weighting is an ambient proxy and omits indoor, mobility, and time-activity factors. Do not infer source attribution or causal effect from spatial coincidence alone.

Check: Plot actual station positions over boundaries and/or raster footprint; report valid pixels or monitor counts per area and missing coverage. If estimating a surface, validate against held-out sites/periods and compare residuals; perform a sensitivity check for resolution, edge inclusion, weighting and interpolation method.

Sources: [Enhanced Air Sensor Guidebook (2022)](https://cfpub.epa.gov/si/si_public_file_download.cfm?Lab=CEMM&p_download_id=545843), [https://rasterio.readthedocs.io/en/stable/topics/resampling.html](https://rasterio.readthedocs.io/en/stable/topics/resampling.html)

### calibrate-claims-to-evidence

When: When reporting mapped patterns, sensor or modeled results, exposure proxies, or comparisons with standards/health thresholds.

Action: Separate observation from estimate and interpretation. State source, pollutant/unit, period, coverage, support/resolution, transformations, QA, uncertainty and key limitations. Prefer qualified language such as 'observed at these monitors' or 'modeled grid estimate' rather than 'neighborhood exposure'. Report missingness and sensitivity of results to important choices; do not imply causality or individual health risk from a spatial association. Treat sensor results as fit-for-purpose only when QA and collocation/correction support the intended use.

Limits: No amount of cartographic polish compensates for missing provenance or poor coverage. A concentration map alone does not identify a source, characterize personal exposure, or establish a health effect. Incomplete metadata need not prevent clearly labeled exploratory description, but must block stronger claims that depend on those missing facts.

Check: For every conclusion, trace its basis through raw observation/model and processing to output. Check map legend/units/time and spatial extent; disclose monitor count or raster resolution, missingness and QA. Repeat analysis under plausible alternate aggregation/threshold choices and report whether conclusions change.

Sources: [Enhanced Air Sensor Guidebook (2022)](https://cfpub.epa.gov/si/si_public_file_download.cfm?Lab=CEMM&p_download_id=545843), [Enhanced Air Sensor Guidebook (2022)](https://cfpub.epa.gov/si/si_public_file_download.cfm?Lab=CEMM&p_download_id=545843)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance only: no executable helper or code-dependent checks were supplied or run, and no independently provided reference suite or unseen-task comparison was available.
- AQI and regulatory rules are jurisdiction- and date-specific. The EPA AQI technical document inspected is from 2012 and supports only the general calculation sequence; users must obtain current official breakpoints and formal regulatory completeness/design-value methods.
- No user dataset was supplied; coverage, metadata and validity checks are procedural recommendations rather than checks applied to specific data.
- The published guidance is not regulatory certification, exposure assessment, causal analysis, health advice, or independent scientific validation.
