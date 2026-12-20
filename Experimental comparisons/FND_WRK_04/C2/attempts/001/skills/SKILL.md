# Python GIS agent: air-quality trend analysis

## Capability and scope

Use this guidance to design, implement, interpret and verify spatially explicit temporal trend analyses of pollutant concentrations or air-quality indicators, from monitoring stations or gridded products. The workflow must answer the question rather than enforce a single statistical recipe. No pollutant, jurisdiction, source schema, period, cadence or spatial scale is presupposed. Do not treat this as regulatory compliance or health-impact guidance; obtain current pollutant- and jurisdiction-specific definitions before computing regulated metrics. A trend, including a mapped trend, does not establish cause.

## Atmospheric process and observation design drive the trend

**A sequence of air-quality readings measures changing atmospheric conditions only within the sampling locations, pollutant definitions and averaging windows that generated those readings.** Start with the intended temporal and geographic claim: change in a fixed monitoring site, change across a stable network, change in estimated population exposure or change in a continuous modeled field. These are distinct scientific targets.

Determine pollutant chemistry and relevant temporal behavior (seasonality, daily cycles, episodic smoke, transport and meteorology), measurement medium, monitor siting, sensor calibration, dates, units and completeness. A trend across stations added over time is not automatically a trend at any constant geographic location. Differences in urban/roadside versus background stations, terrain, upwind sources and satellite or grid support can create apparent spatial change unrelated to a homogeneous regional trend.

Select temporal resolution, station aggregation and deseasonalization only after defining which physical variation the question seeks to retain. For meteorology-driven or episodic phenomena, a monotonic slope may conceal abrupt events and may need seasonal or piecewise interpretation. For spatial comparison, maintain a comparable station set or explicitly modeled stable geographic support, then map actual observations and credible model uncertainty rather than implying smooth exposure everywhere.

**Scientific decision record:** pollutant and measurement process, geographic/temporal support, station-network changes, seasonality and extreme-event meaning, trend estimator and assumptions, confounding alternatives, and what observed spatial changes can legitimately establish.

## Start with the estimand and data audit

Before coding, state in plain language:
- the quantity being trended (e.g., daily mean, annual mean, annual percentile, or a specified regulatory indicator), concentration units and whether the target is absolute or relative change;
- time window and aggregation interval; spatial target (fixed monitor, stable network, area average, grid cells, population-weighted exposure proxy); and how stations/cells are included or weighted;
- whether the purpose is descriptive estimation, a test of monotonic trend, comparison of sites, detection of a change point, or regulatory evaluation.

These are different estimands. Do not substitute a convenient annual mean for a required design value, or combine pollutants, averaging periods, units, or incompatible instruments. EPA's air-indicator methods note that the approach depends on the question and database [R1].

Inspect source metadata and raw records before aggregation: pollutant/parameter identifiers; units and conversions; timestamps, time zone and daylight-saving conventions; averaging duration; duplicate observations; flags and detection limits; missingness; station and instrument history; coordinates and stated CRS; and grid resolution, transform, nodata and version for rasters. Check data coverage by station and year/season, not only total row count. Report exclusions and any coverage rule with its source; no universal completeness threshold applies to every descriptive analysis. Regulatory metrics require their own current completeness and calculation rules.

A changing monitor network can masquerade as a regional trend. Decide whether to use a stable panel of sites, estimate site trends then summarize them, or estimate a regional statistic from each period's network. Each answers a different question. Show sensitivity to site turnover and missingness where material. Missing data are not zero; do not interpolate silently. Instrument changes, censoring, siting changes, wildfire episodes, and policy or emissions changes can affect interpretation and should be recorded, not automatically adjusted away.

## Choose the temporal method

Plot the observations and period summaries first. Check gaps, outliers, seasonality, change points, residual structure, autocorrelation and whether temporal sampling is regular. Trend magnitude and uncertainty are separate outputs.

- **OLS or an explicit regression model:** Useful for a linear trend in a defined response, especially annual indicators, and allows covariates or seasonal terms. State the response scale and model, inspect residual shape/heteroscedasticity/autocorrelation, and use an error model or robust uncertainty appropriate to the dependence. A simple slope test is not robust just because it is readily available. For proportions, transformations/modeling must respect bounds and the indicator definition.
- **Mann–Kendall (MK) plus Theil–Sen slope:** A useful robust baseline for monotonic change in a single comparable series. MK tests rank association with time; Theil–Sen is the median pairwise slope, with units determined by the time coordinate. Ties and missing observations need explicit handling. Ordinary MK assumes independent observations and does not remove seasonality. Air-quality data often violate these assumptions, and serial correlation can alter test conclusions [R2]. A significant p-value is not a practical effect size; report slope and interval as well.
- **Seasonal MK / seasonal slope:** Prefer a season-stratified method when repeating seasonal structure is substantial and the target is a common long-term monotonic change across seasons. Define seasons (e.g., calendar month) based on the sampling and question, and verify the implementation's treatment of missing seasons, ties and slope units. It does not automatically fix within-season serial correlation, trend nonlinearity, site changes or confounding.
- **Serial dependence:** Diagnose it after handling the trend and seasonal structure; do not infer dependence from raw series alone. If dependence is consequential, choose a tested autocorrelation-aware variance correction, a suitable time-series model or a block-resampling procedure, and document why. Pre-whitening can alter the trend signal; it is not a default switch. Compare an appropriate alternative and report sensitivity. Package names such as “modified MK” do not guarantee a method is suitable for the series; pyMannKendall documents that original MK omits seasonality and serial correlation and offers distinct variants [R2].
- **Nonlinear trend, abrupt shifts, event influence, or short/irregular series:** Consider a segmented model, change-point analysis, flexible smooth, robust regression or a carefully designed resampling/model-based procedure. These answer different questions than a monotonic slope. Avoid declaring a long-term trend from too few effective independent periods; explain limited power and uncertainty.

Use actual elapsed time where sampling intervals vary. If estimating per-year slope from dates, express time in years (including leap years consistently) or rescale explicitly; do not assume a one-unit index equals one year when there are gaps. Resampling and aggregation must be explicit: define bin boundaries, statistic, minimum coverage rule and resulting missing bins before calling `resample`; bin means from sparse and dense periods may not have equal reliability. Never let a library default silently define the estimand.

## Spatial and mapping choices

For **stations**, calculate a time series and trend per station only if the record supports it, then summarize site estimates with a clearly stated strategy. A mean of site slopes, pooled regression, population-weighted estimate, and regional trend of annual network averages are not interchangeable. Account for unequal durations/precision and changing network composition. Summarize sample size, coverage and trend uncertainty alongside maps. If many locations are tested, address multiplicity (e.g., a prespecified family-wise or false-discovery procedure) and spatial dependence; raw per-site p-values are not evidence that an entire region has a trend. State whether inference is site-specific, regional or exploratory.

For **gridded products**, confirm grids share CRS, transform, dimensions, cell meaning, units and temporal support. Handle nodata as missing, not numeric zero. Estimate cell trends only where time coverage justifies them; map per-cell slope and uncertainty/coverage. Spatial autocorrelation and multiple cell tests require caution. A map of an interpolated station trend is a modelled surface, not observations; interpolation needs a defensible model, validation and uncertainty assessment.

Use GeoPandas `to_crs` to transform coordinates, not to relabel CRS. Choose a target projection appropriate to the study area and operation; geographic degrees are not linear distances or areas. For rasters, set source/destination CRS, transforms, nodata and resampling explicitly. Continuous concentrations and categorical masks have different resampling semantics. Reprojection cannot remedy incompatible spatial support or missing observations [R3, R4].

## Python implementation pattern

Typical tools: `pandas`/`numpy` for tabular preparation and explicit time aggregation; `scipy`, `statsmodels`, or a reviewed MK implementation for statistics; `geopandas`/`pyproj` for vector spatial data; `rasterio`/`xarray` for rasters; `matplotlib` for diagnostics. Pin and record versions, because defaults and signatures can change. Check installed documentation for the exact chosen API.

Example skeleton (deliberately not a complete quality-control or regulatory implementation):

```python
import pandas as pd

# Preserve raw data; normalize only after checking source time-zone semantics.
df["time"] = pd.to_datetime(df["time"], errors="raise", utc=True)
df["value"] = pd.to_numeric(df["value"], errors="raise")
# Perform unit conversion and source-flag filtering explicitly, with an audit log.
# Specify station/pollutant/unit before aggregation.
monthly = (
    df.set_index("time").groupby(["station_id", "pollutant", "unit"])
      .resample("MS")["value"].agg(["mean", "count"])
)
# Do not treat a mean as valid without a question-specific coverage rule.
```

A deliberately limited, dependency-free descriptive helper is included at [`trend_utils.py`](trend_utils.py). `theil_sen_slope(x, y)` returns only the median pairwise slope for unique numeric time coordinates; it skips None/nonfinite pairs, rejects malformed values, and raises `ValueError` when fewer than two usable points remain or time coordinates repeat. It provides no significance test, interval, seasonal adjustment, or autocorrelation correction. Use it for transparent spot checks or small series, not as a replacement for validated production inference on large records. Self-authored checks are in `cases.json`.

Use a tested statistical library rather than a hand-written p-value calculation for production inference. For Theil–Sen, check whether the API's `x` is actual elapsed time, how it handles missing/tied data, and whether the returned interval matches the chosen inferential assumptions. The `scipy.stats.theilslopes` API estimates a median slope and interval, but it is not by itself a seasonality- or serial-correlation correction. For MK variants, record function name, package/version, settings, season period, lag policy and output interpretation. Keep estimator, test and confidence interval choices consistent—or explain why not.

Save reproducible intermediate tables: raw input identifiers and hashes/version, cleaned records and exclusions, period/site coverage summaries, aggregated series, model/test diagnostics and final estimates. Preserve enough metadata in GeoPackage/Parquet/NetCDF/GeoTIFF outputs to interpret time units, concentration units, CRS, nodata, trend method, uncertainty and coverage. Use a fixed random seed for stochastic resampling and report it.

## Interpretation and expected output

A defensible result typically provides the estimand, study period, spatial target, record/coverage context, method and assumptions, slope with units and uncertainty, test result if inferential claims are requested, diagnostics/sensitivity, and a map that distinguishes station observations from predicted surfaces. State trend direction in plain language: positive concentration slope means increasing concentration, not necessarily worsening exposure or a causal effect. Explain whether a result is statistically distinguishable from zero, its practical magnitude and the limitations of network representation. Avoid binary “significant/no trend” summaries that hide effect size, uncertainty, low power or multiplicity.

### Geographic and temporal falsification of a trend

For a striking positive or negative regional slope, inspect station additions/removals, siting changes, calibration/quality flags, pollutant units, meteorological/seasonal conditions and extreme smoke or emission episodes. Compare a constant-station subset or other defensible stable geographic support when available, and disclose if the trend changes with network composition. Investigate whether apparent pollution hotspots occur near roads, industrial sources or data-coverage edges; a smooth map or significant slope is not proof of uniform regional change or its cause.

## Verification checklist (must be analytical, not cosmetic)

1. **Input invariants:** dates parse and are ordered; values are finite or explicitly missing; units and pollutant labels are consistent; duplicate key handling is intentional; records fall in stated period. Report counts before/after every filter.
2. **Aggregation:** compare a few bins to manual calculations; inspect timestamp boundaries and coverage; verify missing bins remain missing; confirm the aggregation statistic and units.
3. **Statistical sanity:** create a small monotone synthetic series with a known slope and confirm direction and slope units; test a flat/tied series, missing periods and a seasonal series; check output when too few valid observations exist. A second implementation or manual pairwise calculation is useful for selected sites. Verify confidence interval/test assumptions rather than expecting p-values from synthetic monotone data to prove validity.
4. **Diagnostics and sensitivity:** inspect time series/seasonal plots, coverage, residuals or dependence as appropriate; compare plausible aggregation, stable-site selection, seasonal/dependence-aware inference and removal/retention of suspect influential records. Explain changes rather than selecting the specification that yields significance.
5. **GIS correctness:** verify CRS values (not merely metadata labels), coordinates against known locations, raster dimensions/transforms/alignment/nodata and a few known cells; visually inspect overlays. Check no accidental shift, axis swap or invalid-area operation occurred.
6. **Output integrity:** independently recompute a subset, check slope signs/ranges and units, preserve provenance, and reopen outputs with the intended GIS software. A visually plausible map is not statistical validation.

## Evidence and boundaries

[R1] US EPA, *Statistical methods for testing for trends and year-to-year changes in air quality measures* (2010 memorandum), an example of annual indicators; it explicitly says method depends on question and database. https://epa.gov/system/files/documents/2022-10/statcomparisonsairindicators-110510.pdf

[R2] Hussain & Mahmud (2019), *pyMannKendall: a python package for non parametric Mann Kendall family of trend tests*, JOSS. Supports the described MK independence, seasonality and serial-correlation caveat and identifies distinct package variants. https://doi.org/10.21105/joss.01556

[R3] GeoPandas `GeoDataFrame.to_crs` API documentation; version-specific API, check installed version. https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoDataFrame.to_crs.html

[R4] Rasterio warp/reproject API documentation; acquired material was a documentation mirror, so confirm against upstream documentation for the installed version. https://rasterio.readthedocs.io/en/stable/api/rasterio.warp.html

A dated EPA appendix also describes pairwise Theil/Kendall direction and a significance calculation for an indicator example; it is methodological context, not current regulatory direction. Do not extrapolate its thresholds or examples as universal requirements.

## Decision rules and supporting evidence

### theil-mk

When: For one reasonably comparable series and a monotonic-trend question, consider rank-based Mann–Kendall inference with Theil–Sen slope. If seasonal patterns or serial dependence are present, use a method that addresses them; ordinary MK is not universally valid.

Action: Report slope per stated time unit, uncertainty, direction, test and assumptions; separate effect magnitude from evidence against a null.

Limits: The EPA example is dated and indicator-specific. MK assumptions remain important, and package variants need to be matched to the sampling design and validated.

Check: Check pairwise median slope on a small known series, state ties/missing-data/time-unit handling, inspect seasonality and dependence, and compare an appropriate alternative where needed.

Sources: [APPd.QXD](https://19january2021snapshot.epa.gov/sites/static/files/2015-05/documents/appd.pdf), [pyMannKendall: a python package for non parametric Mann Kendall family of trend tests.](https://doi.org/10.21105/joss.01556)

### estimand

When: Before calculating any trend, the research question or output must specify what summary is being trended, for which spatial population, and over what time basis; use annual indicator methods only when the target is genuinely annual summary statistics.

Action: Define the atmospheric/pollution phenomenon and whether the claim concerns a fixed site, stable regional monitoring network, gridded field or population-weighted exposure. Inspect monitor types/siting, source vintages, seasonality, meteorology, dates, units and changing geographic coverage. Choose daily/seasonal/annual aggregation only after identifying which real temporal process must be preserved; document the estimand and comparability limits.

Limits: Do not impose a universal completeness rule or assume a station network is stable. Regulatory metrics and eligibility criteria must come from current jurisdiction-specific specifications.

Check: Review metadata and raw-to-summary audit tables for unit changes, timestamps, coverage by year/station, site histories and spatial support. Ensure the chosen aggregation corresponds to the stated question.

Sources: [Memorandum Re: Statistical methods for testing for trends and year-to-year changes in air quality measures](https://epa.gov/system/files/documents/2022-10/statcomparisonsairindicators-110510.pdf), [Memorandum Re: Statistical methods for testing for trends and year-to-year changes in air quality measures](https://epa.gov/system/files/documents/2022-10/statcomparisonsairindicators-110510.pdf)

### spatial-support

When: When combining vector layers or raster dates, assess CRS, coordinate units, grid transform/shape, nodata and spatial support before overlay, extraction, aggregation or pixelwise trend.

Action: Transform vector coordinates with a deliberate target CRS; align rasters to a documented common grid with explicit nodata and resampling suited to the variable, retaining provenance. Map station estimates as station estimates; interpolate only under a separately justified spatial model.

Limits: Reprojection does not make observations comparable; interpolated surfaces are model outputs with uncertainty, not observed values. Nearest/bilinear choice depends on data semantics; avoid resampling categorical values as continuous or vice versa.

Check: Check CRS labels and expected coordinate magnitudes, raster CRS/transform/shape and nodata masks, and a few known vector locations or raster cells after transformation; verify mapped features spatially align with basemap/boundaries.

Sources: [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoDataFrame.to_crs.html), [rasterio documentation](https://rasterio-spestana.readthedocs.io/en/stable/api/rasterio.warp.html)

### implementation-validation

When: When preprocessing time series or combining geospatial inputs, make aggregation, CRS/grid and nodata decisions explicit rather than relying on defaults; check installed-version semantics before invoking APIs.

Action: Keep transformations auditable; test known synthetic trends and manual aggregates; verify coordinate transformations, raster alignment/nodata, units and metadata, and reopen outputs.

Limits: Acquired GIS docs include a latest/dev GeoPandas version and Rasterio mirror, so confirm exact behavior against installed official versions. No helper code in this package performs complete trend estimation automatically.

Check: Use synthetic known-slope, flat/tied, missing-period and seasonal cases; manually check selected aggregate bins and units; inspect software versions, CRS, grid transform/nodata, overlays and reopened outputs.

Sources: [pyMannKendall: a python package for non parametric Mann Kendall family of trend tests.](https://doi.org/10.21105/joss.01556), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoDataFrame.to_crs.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- General-purpose rather than pollutant- or jurisdiction-specific; regulatory metric definitions and completeness rules must be supplied from current governing guidance.
- The included Theil–Sen helper estimates only a median pairwise slope; it does not compute inference, confidence intervals, seasonal adjustment, serial-correlation correction, or spatial models.
- The executable checks are self-authored arithmetic and edge-case checks only. No independently supplied suite, external expert review, or unseen-task evaluation was available.
- Some cited GIS API references are latest/development or mirror docs; verify installed-version API behavior before production use.
