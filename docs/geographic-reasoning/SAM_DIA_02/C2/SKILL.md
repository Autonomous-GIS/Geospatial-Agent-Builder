# Python GIS for air-quality monitoring comparisons

## Purpose and scope

Use this skill to build defensible comparisons of air-quality observations across monitors, places, or time with Python tabular and geospatial tools. Typical tools are pandas, GeoPandas, pyproj/Shapely and, when justified, rasterio/xarray or statistical packages. Adapt field names and method to the actual source and question. The examples assume point monitors and tabular observations; they are illustrative, not a universal input schema.

Separate **descriptive comparisons** (what these monitor records show) from **regulatory determinations** and **causal claims**. This skill does not supply legal thresholds, universal completeness rules, or a general exposure model. Regulatory calculations depend on pollutant-specific and current jurisdictional rules. Do not equate ambient station readings with personal exposure.

## Atmospheric geography and monitoring design determine comparison

**Two air-monitor readings are not interchangeable observations simply because they contain the same pollutant and numeric unit.** Define which atmospheric phenomenon and spatial comparison the study asks about: temporal change at fixed sites, near-road versus background gradients, regional pollutant episodes, cross-jurisdiction contrasts or differences in modeled population exposure.

1. **Define source geography:** Monitor siting, inlet height, sampling medium, local emissions, atmospheric mixing, wind, terrain and near-road context affect which air mass a station represents. The station's administrative county is a reporting label, not necessarily the footprint of the measured concentration.
2. **Establish temporal equivalence:** Match local time conventions, averaging intervals, season, pollution episodes, station uptime and QA status. A difference between one monitor's morning peak and another's afternoon readings does not necessarily describe a spatial gradient.
3. **Respect network composition:** Comparisons across years should distinguish changes measured at continuing monitors from changed station coverage, relocations, instrument upgrades or shifted urban/rural mix.
4. **Select the comparison from the phenomenon:** Paired-hour site differences can address contemporaneous local contrasts; fixed-site seasonal trends address change under monitored conditions; a regional mean needs a geographically defensible weighting/sampling design. Do not average records indiscriminately across monitoring density.
5. **Diagnose geographic discrepancies:** Apparent hot spots may follow atmospheric sources, prevailing wind, elevation, roadside placement, incomplete station data or method changes. Model spatial interpolation only with support and suitable validation.

**Decision contract:** pollutant/chemistry, sampled locations and environments, temporal alignment, sampling/coverage frame, selected estimator, appropriate geographic inference and alternative process explanations.

## 1. Define the comparison before coding

State the question and estimand: e.g., difference in hourly ozone at two specified sites during common hours; trend in valid daily PM2.5 means; or descriptive contrast between selected station groups. Identify the target population and period. A comparison of annual averages, matched-hour differences, and spatial predictions are different questions.

Make a source inventory: data provider/version/download date, site and monitor identifiers, pollutant/parameter code, method, unit, averaging/sample duration, timestamp meaning/time zone, QA/qualifier fields, coordinates and their CRS, intended sampling frequency, missing-value codes, and station operating/siting history if available. For AQS, parameter, POC (instrument), duration, unit, method, local-standard-time date/start time, value and qualifiers are distinct record fields—not optional decoration. See [AQS Format](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html).

Keep immutable raw data. Normalize column names and types in a derived table; preserve source keys and values, and log each filter, conversion, and exclusion reason. Do not overwrite raw data or treat missing values, flagged observations, and zero as equivalent.

## 2. Establish measurement comparability

Before combining, subtracting, or aggregating records, verify that they measure the same pollutant definition and compatible units, averaging duration, measurement method, and time basis. Retain site and monitor/instrument identifiers. Similar pollutant labels do not guarantee identical definitions. Convert units only where the conversion is valid for the reported quantity and documented; distinguish mass and molar/volume conventions where relevant. Do not combine different averaging intervals by simply joining their dates.

Inspect qualifiers and QA/validation status against the source agency’s definitions and the study purpose. A qualifier is information, not an automatic universal deletion instruction. Report how many records each rule retains or excludes and why. If status is uncertain, preserve data and provide a sensitivity comparison rather than silently making a quality decision.

Do not confuse observed coverage with regulatory completeness. EPA AQS material distinguishes monitoring completeness during operation from annual regulatory completeness, and pollutant-specific handling rules may apply. A generic percentage of non-null records is a descriptive coverage statistic, not proof that official completeness or data-quality requirements were met.

## 3. Validate coordinates and spatial context

1. Confirm coordinate provenance, order (x/y versus latitude/longitude), units, and geographic plausibility. Check duplicates, null/invalid coordinates, and relocations against monitor metadata. Plot points against known boundaries or a trusted basemap and inspect outliers.
2. A CRS describes how coordinates relate to Earth. Assign a source CRS only when known; `set_crs` labels coordinates, it does **not** transform them. Transform with `to_crs` after source CRS is correct.
3. For distances, buffers, area, or metric grids, choose an appropriate projected CRS and know its units and area of use. Do not measure Euclidean distances in longitude/latitude degrees. A local UTM estimate can help for compact regions but may be inappropriate for a broad or multi-zone study.
4. Preserve original coordinates and CRS, and check transformed bounds and map placement. CRS metadata can be syntactically valid while coordinates are wrong.

Illustrative GeoPandas pattern (assumes known WGS84 longitude/latitude columns; change only if source metadata supports it):

```python
import geopandas as gpd

sites = gpd.GeoDataFrame(
    site_table.copy(),
    geometry=gpd.points_from_xy(site_table["longitude"], site_table["latitude"]),
    crs="EPSG:4326",
)
# Select a projection appropriate to the study region and distance/area question.
metric_crs = sites.estimate_utm_crs()  # only a candidate for a compact region
sites_metric = sites.to_crs(metric_crs)
```

Never use the above CRS declaration merely because fields are named `longitude`/`latitude`; validate metadata and ranges first. For cross-zone/global analyses, choose an appropriate regional/equal-area/geodesic method rather than blindly using estimated UTM.

## 4. Align observations to the question

For a paired monitor comparison, define a common interval/time key from the documented sampling start/end and time basis. Align only compatible duration/method/unit records; deduplicate using documented source keys, not an arbitrary `drop_duplicates`. Report duplicates and unmatched records. An equal date alone does not prove equal sampling windows. Some products use local standard time or begin-time timestamps; daylight-saving conversion can create ambiguous or shifted hours. Do not reinterpret naive timestamps as UTC without evidence.

Example for already-normalized records where `interval` genuinely identifies the same sampling interval and each monitor has at most one record per interval:

```python
keys = ["interval"]
assert not a.duplicated(keys).any()
assert not b.duplicated(keys).any()
paired = a[keys + ["value"]].merge(
    b[keys + ["value"]], on=keys, how="inner", validate="one_to_one",
    suffixes=("_a", "_b"),
)
paired["difference"] = paired["value_a"] - paired["value_b"]
```

Make the subtraction direction explicit. An inner join changes the estimand to common observed intervals; report the unmatched counts and the resulting coverage. For a small schema-agnostic check on already-normalized list-of-dict records, see [`paired_compare.py`](paired_compare.py); pass explicit semantic `match_fields`. It checks unique keys and reports unmatched records, but cannot validate your metadata interpretation or timestamp construction. For non-paired site or period summaries, do not label differences as paired. Report each site's observation counts, operating dates and time coverage; differences may reflect missingness or seasonal imbalance rather than a site effect.

Spatial choices likewise follow the exposure/comparison question. A nearest-monitor join is a geometric operation, not proof of representativeness. If used, choose and justify a maximum distance, report unmatched features and multiple candidates, and inspect site setting/siting purpose. Buffer or administrative-area aggregation answers an area-based descriptive question, not necessarily local exposure. Avoid silently assigning every location to its nearest station.

## 5. Choose a method proportional to evidence

- **Descriptive summaries:** Show distributions and coverage as well as mean/median, quantiles, and relevant time-series plots. State exact aggregation window, timezone, minimum-data rule (if any), missingness handling and number of contributing observations. Avoid treating repeated hourly readings as independent replicates.
- **Matched comparisons:** Summarize paired differences over genuinely common intervals; show the distribution and its temporal coverage. If estimating uncertainty, account for serial dependence (e.g., block/time-aware resampling or an appropriate time-series model) rather than relying automatically on independent-observation standard errors. A p-value does not fix biased site selection or missing data.
- **Trends or group contrasts:** Check seasonal structure, monitor operation/relocation, autocorrelation, unequal coverage, and confounding before interpreting a trend or group difference. Explain whether the estimate is descriptive or inferential.
- **Spatial prediction/interpolation:** Use only when the question calls for predictions over space and sampling support is adequate. Monitor networks may be sparse, purposefully sited, and not spatially representative. An interpolated raster is a model prediction, not a measurement. Map where predictions are supported and uncertainty is large; validate with spatially or temporally separated holdouts appropriate to intended deployment and compare against a simple baseline. Random row splits can leak neighboring/serially correlated information. Do not use a visually smooth surface as evidence of accuracy.
- **Regulatory metrics:** Obtain the current pollutant-specific standard, approved averaging/completeness/exclusion rules, and authoritative validated data/calculation procedure. Never substitute a generic pandas aggregation for an official design value or compliance analysis.

No one averaging period, completeness threshold, statistical test, or interpolation algorithm is correct for every pollutant and objective. If a critical premise is missing, state it, seek the applicable metadata/rule, and limit the result to defensible descriptive summaries rather than inventing a threshold.

## 6. Python workflow and implementation checks

A robust pipeline is layered:

1. **Ingest:** Read source files with explicit dtypes where codes/IDs could be mangled; retain raw rows and source identifiers. Inspect schema, row counts and null/sentinel codes.
2. **Normalize:** Parse value, time and metadata into explicit typed columns. Do not discard method, unit, POC, duration or qualifier fields. Check value ranges, duplicate keys, impossible dates, coordinate bounds, and station metadata joins.
3. **Filter/convert:** Apply only documented quality and comparability rules. Store a reason per excluded row and a unit-conversion record. Compare counts before/after.
4. **Align/aggregate:** Use documented interval keys and explicit groupby keys; guard against many-to-many joins (`validate=` in pandas merge). Report coverage and unmatched rows.
5. **Analyze/map:** Use suitable CRS for spatial operations, preserve geometries, and distinguish observed locations from model surfaces. Record software versions and projection choice.
6. **Export:** Prefer formats that preserve CRS and fields (e.g., GeoPackage for vector GIS); accompany summaries with a methods/provenance note. CSV does not preserve CRS: include coordinate reference metadata separately.

Common errors to actively check:

- Treating `set_crs` as reprojection; missing or wrongly assigned CRS; latitude/longitude swapped; computing meters from degrees.
- Joining on calendar date alone, ignoring start time, local standard time, daylight saving or sample duration.
- Mixing pollutant codes, units, methods, averaging periods, instruments or monitor relocations; silently converting units or values.
- Deleting all flagged rows without understanding qualifiers; dropping nulls without a row-count audit; mistaking absent measurements for zero.
- Averaging unequal seasonal/time coverage and interpreting the result as monitor effect; claiming independence for serial readings.
- Many-to-many join duplication; accidental aggregation across monitor IDs; arbitrary nearest-site attribution.
- Interpreting a point map as exposure, an interpolated field as observed, or association as causal attribution.
- Reporting statistical significance or regulatory compliance without assumptions, appropriate rules, and uncertainty.

### Geographic and temporal counterchecks

Inspect a near-road monitor versus a background monitor, sites with different elevation or wind exposure, an inconsistent sampling interval and relocated/added stations where applicable. Test whether the reported regional comparison changes when limited to common observation times or an unchanged monitor set. Explain any remaining geographic variation with monitoring design and plausible atmospheric processes, not merely GIS proximity. A significant mean difference between monitoring records is not independent evidence of a regional exposure disparity.

## 7. Expected results and verification

Expected output is an auditable derived observation table, a site/monitor metadata layer with valid CRS, comparison summaries with explicit unit/time period/sample counts, optional maps, and a concise methods/limitations record. A correct pipeline need not yield a particular concentration or significance result; expected output values depend on source data and comparison design.

Verification is part of analysis, not a cosmetic final step:

- **Semantics:** Inventory pollutant/unit/method/duration/time basis and QA status by comparison group. Assert no unintended mixing. Verify conversion with an independently calculated example and correct dimensional units.
- **Rows and joins:** Reconcile source, filtered, matched, unmatched, aggregated and exported counts. Check uniqueness of intended keys and merge cardinality. Manually trace a few source records through transformation.
- **Time:** Inspect parsed values around date boundaries and daylight-saving transitions where relevant; compare records with original source time fields. Check counts versus expected frequency without presuming that all missing intervals are invalid.
- **GIS:** Verify CRS before and after transformation, coordinate ranges, bounds, units, site count, and points against known geography. Test a known distance or location manually. Confirm raster resolution/transform/CRS and nodata handling when rasters are used.
- **Statistics:** Recompute key summaries on a small subset or independently; inspect distributions, missingness, and coverage by site/time. For inference, check dependence/model assumptions and uncertainty construction. For predictions, test held-out spatial/time blocks and report error by region/support.
- **Maps and communication:** Label pollutant, units, period, aggregation and data source; make uncertainty/coverage visible where material; use a comparable scale for side-by-side maps. State limitations and avoid causal, exposure, or legal claims unsupported by design.
- **Reproducibility:** Retain input provenance, configuration, code and package versions, CRS, transformation/filter logs, and output metadata. Rerun from unchanged inputs and confirm same counts and summaries.

A plausible map or passing code is not proof of valid measurement semantics, representative siting, or correct statistical inference. Report assumptions and unresolved evidence gaps.

## Source notes

- U.S. EPA, [AQS Format](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html): AQS field meanings, including parameter, POC, sample duration, unit, method, local-standard-time date/start time, sample value and qualifiers. Product-specific documentation should still be checked.
- GeoPandas, [Projections user guide](https://geopandas.org/en/stable/docs/user_guide/projections.html): CRS concepts and Python handling.
- U.S. EPA, [AQS Data Handling (2014 conference presentation)](https://epa.gov/sites/default/files/2015-09/documents/aqs_data_handling.pdf): distinction between monitoring and regulatory completeness and pollutant-specific regulatory handling. This is older explanatory material, not a substitute for current rules.

These sources support field meaning and CRS/completeness cautions; this skill's analysis recommendations are general methodological guidance, not a formal review of a particular pollutant, dataset, or jurisdiction.

## Decision rules and supporting evidence

### compare-like-measurements

When: Before pooling, subtracting, mapping, or aggregating monitor observations, especially when files differ by network, method, pollutant, or period.

Action: Identify the real atmospheric comparison first: common-air-mass variation, near-road/background contrasts, stable-site trends or representative regional conditions, accounting for site location, height, meteorology and source footprint. Then confirm pollutant/parameter, units, sample duration, method, monitor/POC identity, timestamp convention and QA qualifiers. Convert units only with a documented valid conversion; stratify or exclude non-equivalent methods/averaging periods where warranted. Apply QA and exceptional-event rules for the program and study purpose, retaining exclusion reasons. Never infer comparability from numeric values alone.

Limits: AQS examples do not define rules for every pollutant or jurisdiction. Do not apply blanket qualifier or completeness rules; compliance calculations require current governing standards and approved procedures.

Check: Create a metadata inventory before analysis; assert one intended parameter/unit/duration per comparison stratum; inspect records/qualifiers and report counts before and after filtering or conversion.

Sources: [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html)

### validate-coordinates-and-crs

When: Before distance, buffer, spatial join, overlay, interpolation, raster sampling, or map production from station coordinates.

Action: Choose geographic coordinates, station linkage and spatial context according to monitoring-site meaning and actual exposure environment; planar distance between inlets is not sufficient evidence that their sampled air is comparable. Then check coordinate fields/order and plausible geographic bounds against site metadata; preserve raw coordinates. Set the source CRS only when known from provenance, then explicitly reproject with `to_crs` into an appropriate local projected CRS for metric calculations. Confirm units, area of use, transformed bounds, and station placement on a known basemap or boundary.

Limits: Never repair a CRS by guessing or use `set_crs` as a transformation. A local UTM CRS may not suit broad or multi-zone areas; choose a projection appropriate to extent and measurement. A plotted location check cannot establish exact positional accuracy.

Check: Compare site coordinates against trusted station records and geographic extent; verify CRS before/after transformation; confirm distance units and inspect a map with known control geography.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### choose-comparison-alignment

When: When comparing monitor levels, paired changes, co-location, neighborhood differences, or site/time trends.

Action: Define the estimand and unit of analysis first. For monitor-to-monitor contrasts, align observations on the same actual sampling interval/time basis and compatible duration, method, and units; preserve site and instrument identifiers. Report unmatched periods and per-site coverage. For neighborhood comparisons, select spatial matching based on exposure question and geography—not nearest distance by default. If using nearest join, specify a maximum distance and report unmatched sites. Do not call unmatched time averages paired.

Limits: Local standard time, daylight-saving behavior, start-versus-end timestamp conventions, and sample duration vary by data product. A common timestamp string is not proof of identical sampling intervals. Proximity is not exposure equivalence; monitors may represent different microenvironments or siting objectives.

Check: Inspect time-zone and start-time metadata; count and report matched/unmatched site-time records, duplicates and expected versus observed intervals; compare results under reasonable alternative alignment choices.

Sources: [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html)

### fit-method-to-purpose

When: When choosing summaries, inference, trend analysis, spatial interpolation, regulatory metrics, or handling incomplete/qualified observations.

Action: Use transparent descriptive summaries and paired contrasts for descriptive questions; state the estimand, aggregation, exclusions, sampling coverage, and uncertainty. Use inferential models only when their temporal/spatial dependence and sampling assumptions are addressed. Interpolation creates predictions, not observations: map support and uncertainty, assess with spatially/temporally blocked validation suited to intended use, and compare against a simple baseline. For regulatory metrics, use pollutant-specific current rules and validated official calculations rather than generic means or completeness ratios.

Limits: No universal averaging period, completeness threshold, significance test, interpolation method, or uncertainty interval applies across pollutants, agencies, and purposes. Convenience samples and sparse monitors limit representativeness; spatial autocorrelation can make random train/test splits overoptimistic.

Check: Check whether the method matches the question and actual sampling design; report coverage/missingness and dependence; validate predictions on held-out spatial or temporal blocks; reconcile official metric definitions with current pollutant-specific regulations.

Sources: [Microsoft PowerPoint - AQS_Data_Handling.pptx](https://epa.gov/sites/default/files/2015-09/documents/aqs_data_handling.pdf), [Microsoft PowerPoint - AQS_Data_Handling.pptx](https://epa.gov/sites/default/files/2015-09/documents/aqs_data_handling.pdf), [Microsoft PowerPoint - AQS_Data_Handling.pptx](https://epa.gov/sites/default/files/2015-09/documents/aqs_data_handling.pdf)

### auditable-results

When: When delivering tables, maps, model outputs, or a repeatable analysis pipeline.

Action: Preserve raw inputs and provenance; record CRS, code/library versions, units, time basis, filters, QA handling, matching/aggregation choices and output dates. Reconcile input/output counts, units and geometry bounds; map monitor points against context, label pollutant/unit/period, show coverage and uncertainty where appropriate, and avoid visual scales that imply unsupported precision. Explain what comparison does and does not establish.

Limits: Maps do not validate data quality or representativeness. Cartographic polish, plausible surfaces, or a low error statistic cannot by itself establish causal or regulatory validity.

Check: Recompute key aggregates from filtered source records independently; assert unit/CRS consistency; inspect map extent and station placement; save a compact transformation/exclusion log and make the script reproducible from unchanged inputs.

Sources: [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- General guidance only; no jurisdiction-specific or pollutant-specific regulatory calculations are supplied.
- Sources inspected include EPA AQS documentation/material and GeoPandas CRS documentation; no dataset-specific validation or fieldwork was performed.
- Seven executable checks for the optional paired-record helper are builder-authored self-tests, not independent reference validation; they do not validate timestamp interpretation, metadata semantics, GIS accuracy, statistical claims, or the full skill.
- No independently supplied test suite passed and comparative answers do not establish overall correctness or improvement.
- Use the code helper only on already-normalized records with documented interval keys and explicitly selected semantic fields; it is not an end-to-end air-quality QA system.
