# Python air-quality cartography

## Capability and boundaries

Use this skill to make reproducible maps and GIS artifacts from air-quality station observations, area summaries, or modeled/gridded products. The aim is a map whose spatial and temporal meaning is explicit—not merely attractive. Typical tools are pandas, GeoPandas/Shapely, pyproj, Rasterio, NumPy, Matplotlib, and optionally contextily/cartopy; confirm installed versions and exact APIs before relying on version-sensitive behavior.

Assume ambient outdoor air quality, but never assume a jurisdiction, AQI scheme, pollutant, averaging period, or provider. If the user asks for regulatory compliance, health advice, official AQI calculation, or a specific threshold, obtain the applicable current governing source. This skill does not make those determinations. Do not claim personal exposure, causality, population burden, or regulatory exceedance from a descriptive map alone.

## Geographic reasoning contract: atmosphere, monitoring, and representation

An air-quality map answers a question about an *atmospheric quantity observed or estimated over a specific geography and period*, not just a colored pollutant column. Establish the environmental medium and geographic mechanism before deciding how to place, interpolate, aggregate or classify observations.

1. **Define the scientific question:** Are readers locating elevated values *at monitors*, comparing regional background concentrations, examining a smoke episode, interpreting an exposure scenario, or assessing a specified averaging window? Those are different geographical constructs.
2. **Establish observation support:** Point monitor inlets, roadside/background station types, indoor/outdoor context, satellite footprints and modeled grid cells do not represent equivalent spatial support. Examine pollutant species, measurement method, inlet height, time coverage, QA/detection flags and concentration units.
3. **Account for environmental transport:** Wind, inversion, source emissions, topography, coastal circulation and the time of observation can explain discontinuities. A circular station buffer or generic interpolation does not automatically model pollutant dispersion.
4. **Select map form from evidence:** Show discrete station readings when only stations were observed. Use continuous fields only when a physically plausible surface and sampling/model validation support that inference. Treat monitoring gaps as unknown rather than clean air, and keep station-based trends distinct from changing monitor networks.
5. **Choose classification on the true metric:** A pollutant concentration, an AQI calculated under a documented authority, and an exceedance under a jurisdiction-specific regulation are different variables. Do not select a regulatory cutoff from a convenient color palette.
6. **Diagnose anomalous geography:** Investigate whether hot spots correspond to source activity, monitor siting, meteorology, missing coverage, interpolation or changed averaging periods before reporting environmental disparities.

**Required decision record:** pollutant and meaning, real-world geography, source type/space/time support, process rationale for spatial generalization, chosen depiction/scale, uncertainty, and supported interpretation.

## Decision path

### 1. Establish what the values mean

Before styling, identify the measured/estimated pollutant and species, units, averaging duration, time stamp and timezone convention, spatial support, monitor/model method, quality flags, and source/version. Distinguish:

- **Station observation:** a value at a site for a sampling period. Plot as a point (or a deliberate symbol/summary), not as a continuous field.
- **Area summary:** an aggregation over a defined polygon and time window. Map polygon values only when aggregation and denominator/support are known; display unsampled/unavailable areas distinctly.
- **Model or interpolation grid:** a spatial estimate over cells. Call it modeled/estimated, state grid resolution and method, show valid-data footprint and preferably uncertainty/coverage where available.
- **AQI/index:** a derived, jurisdiction-specific index and reporting period, not concentration units. Do not silently convert concentration to AQI or apply a familiar color ramp to raw concentration.

For EPA AQS-style inputs, inspect the code dictionary as well as the data: the AQS format defines sample duration as an averaging period, unit as a code, date/time as local standard time, and qualifier fields as codes that may indicate exceptional events, natural events, or QA. Do not blindly drop qualified rows or treat all as equally valid; follow source-specific inclusion rules and record the choice. Handle daylight-saving/time conversion carefully: “local standard time” is not necessarily local civil time.

Validate field names, types, units, plausible coordinates, timestamps, duplicates, missing/sentinel values, value distributions, station IDs, and completeness. Check duplicates at the actual observational key (e.g., site + parameter + instrument/POC + period), not just station. Preserve raw inputs and create an explicit cleaned/analysis table with exclusions and reasons. If metadata are incomplete, make only the descriptive map supported by known fields and mark unresolved semantics; do not invent unit, period, or QA status.

### 2. Pick spatial representation and projection

Choose representation from source support and map question:

- Use station points when communicating measurements at monitoring locations. Symbol size may encode a second variable, but avoid oversized symbols that imply areal coverage; report station count or coverage when sparse sampling is important.
- Use polygons only for the supplied/defensible aggregation geography. State the aggregation period and method; do not imply that an area average describes every location or individual exposure.
- Use a continuous raster only when provided by a model or justified by a prediction procedure. Interpolation is an inferential operation, not a cosmetic way to fill space between sparse stations.

A CRS defines how coordinates relate to Earth; distinguish **assigning** known CRS metadata from **reprojecting** coordinates. Use `set_crs` only when the CRS is known but absent (it does not move coordinates); use `to_crs` when transforming between known CRSs. Never guess a CRS merely because coordinates look plausible. Check point coordinates against expected longitude/latitude or projected bounds and use a local/regional projected CRS appropriate to analysis. Choose a display projection according to map extent and purpose; no projection preserves all geometric properties. Use equal-area for area comparisons and a suitable local metric CRS for distance/buffering; do not measure metres in longitude/latitude degrees. Keep source CRS and export CRS explicit.

For rasters, verify CRS **and** georeferencing transform, dimensions, cell size, band meaning, units, mask/nodata, and bounds before plotting/warping. Raster georeferencing has two parts: the reference system and the pixel-to-world coordinate transform. Do not treat nodata as zero or draw it as a real concentration. For resampling, nearest-neighbor generally preserves discrete/categorical values; continuous concentration grids may use an explicitly chosen continuous resampler, but document that values change and check extrema/edges. Avoid resampling merely for visual sharpness.

### 3. Select temporal/spatial processing with purpose

Make one map correspond to an explicit time window and statistic (e.g., hourly observation, daily mean, daily maximum, period average). Check sampling completeness, irregular cadence and timezone before aggregation; a simple mean over available values may bias results if coverage varies. Keep pollutant/species and averaging periods separate unless the intended method explicitly combines them. Label the displayed period and statistic prominently.

Prefer displaying observations directly when that answers the question. Aggregate only when needed, with a stated grouping key, statistic, minimum coverage rule if applicable, and count/coverage metadata. No single minimum completeness or interpolation threshold is universal; use the governing source or task specification.

Interpolate only if a spatial surface is needed and the data design supports prediction. Choose method (e.g., IDW, kriging, or a covariate-based model) based on sampling design, spatial process assumptions, domain, and validation—not habit. Define the prediction extent/mask; constrain predictions to defensible areas and avoid implying certainty outside monitor coverage. Record CRS/units, grid spacing, parameters, covariates, software versions, and whether uncertainty is available. Inspect surface artifacts, extrapolation, edge effects and station density. Compare plausible choices/resolutions when those alter the story.

If claiming predictive performance, evaluate on held-out locations representative of deployment. Ordinary random splits can place spatial neighbors in train and test and produce optimistic validation; use spatial blocks/exclusion buffers or another design matched to the intended prediction task, and report the design and uncertainty/error metrics. This is not required for a simple observed-points map, and spatial CV is not one universal fixed procedure.

### 4. Encode values honestly

- **Continuous, nonnegative concentration:** usually a sequential scale with monotonic lightness; label pollutant, unit and temporal statistic. Linear versus logarithmic normalization should follow data distribution and interpretive purpose; disclose transforms and do not hide zeros/negative values through an invalid log transform.
- **Deviation around a meaningful reference:** a diverging palette centered on that reference, only when positive/negative differences are meaningful.
- **Discrete official categories:** use the jurisdiction's specified category boundaries, labels and colors, preserving exact break semantics. For US Daily AQI for ozone/particle pollution, AirNow gives Good 0–50 (green), Moderate 51–100 (yellow), Unhealthy for Sensitive Groups 101–150 (orange), Unhealthy 151–200 (red), Very Unhealthy 201–300 (purple), and Hazardous 301+ (maroon). Apply this only to valid US Daily AQI values, not concentration or another AQI/time product. Consult current official instructions for exact calculation, reporting, and special cases.
- **Categories or stations with no order:** use distinguishable categorical colors, not a sequential numeric ramp.

Matplotlib notes colormap choice depends on data and audience; perceptually uniform scales with monotonic lightness are generally easier to read for quantitative data. Check contrast and color-vision accessibility, and do not rely on color alone where labels, shapes or patterns can clarify. Choose `Normalize`/`BoundaryNorm` deliberately, set `vmin`/`vmax` or class boundaries explicitly, and keep scales fixed across panels or dates when comparison is intended. Use a visibly distinct color for missing/no coverage, not the lowest-value color. Avoid misleading rainbow maps, hidden clipping, arbitrary quantile bins, and auto-scaled panels that suggest incomparable values are comparable.

A legend/colorbar must identify variable, units, averaging period/statistic, boundaries and missing-data meaning. For AQI, include category descriptors, not only colors. Map title should say what/where/when, and source/date, CRS/projection when useful, data/model status, and important limitations should be accessible in caption or metadata. Add geographic context only when it aids location; basemaps can obscure data, add licensing/network dependencies, and their projection may not match the analysis CRS.

### 5. Implement as a reproducible pipeline

Separate acquisition, validation/cleaning, analysis, rendering and export. Keep inputs immutable. Record source URL/provider, retrieval/version date, selected fields, unit conversions, QA/exclusion logic, temporal grouping, CRS transformations, method parameters, package versions and output paths. Use deterministic random seeds for sampling/splits. Avoid silently converting units or timezones.

**GeoPandas point example (template; replace names/CRS after inspecting input):**

```python
import geopandas as gpd
import pandas as pd

# df already read; confirm lon/lat columns actually use WGS84 degrees.
required = {"longitude", "latitude", "value"}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing required fields: {sorted(missing)}")
clean = df.dropna(subset=["longitude", "latitude", "value"]).copy()
if not clean["longitude"].between(-180, 180).all():
    raise ValueError("Longitude outside plausible degree range")
if not clean["latitude"].between(-90, 90).all():
    raise ValueError("Latitude outside plausible degree range")
points = gpd.GeoDataFrame(
    clean, geometry=gpd.points_from_xy(clean.longitude, clean.latitude),
    crs="EPSG:4326",  # only if source metadata confirms WGS84 lon/lat
)
plot_crs = "EPSG:XXXX"  # choose for region/purpose; never use placeholder literally
mapped = points.to_crs(plot_crs)
ax = mapped.plot(column="value", legend=True, markersize=20)
```

This is a sketch, not a complete validation or production map: verify data semantics before assigning CRS; choose an actual display CRS; set explicit normalization/classification, missing-value style, legend label, title, source and time; make the map extent and aspect appropriate. For raw lon/lat columns from another datum/axis order or projected coordinates this construction is wrong.

For a georeferenced raster, use Rasterio metadata and masks (e.g., `with rasterio.open(path) as src: print(src.crs, src.transform, src.shape, src.nodata); arr = src.read(1, masked=True)`). A plotted array has row 0 at the top; use the dataset bounds/transform or `rasterio.plot.show`, not raw array coordinates, and verify orientation/georeferencing against known landmarks. When combining vector/raster layers, transform vectors to the raster/display CRS or warp raster explicitly; matching coordinate numbers do not mean matching CRS.

### Geographic falsification checks

For prominent mapped highs, lows or spatial gaps, inspect source siting (roadside versus regional background), source coverage, time of sampling, wind/terrain context, unit/averaging compatibility and station quality records. Compare an interpolated hotspot with surrounding observations and independent geographic evidence where available. If monitor coverage or meteorology can explain a pattern, identify that possibility rather than asserting an exposure gradient. A successful CRS transformation and readable legend cannot validate the atmospheric field.

### 6. Verify before delivery

Perform both numerical/geospatial checks and visual inspection:

1. **Semantics/data:** reconcile units, averaging window, timezone, QA treatment and provenance against source documentation; summarize rows retained/excluded and missingness. Check key uniqueness, coordinate ranges, valid geometry, feature counts and value ranges. Investigate—not automatically delete—outliers.
2. **Spatial:** inspect CRS on every layer; confirm transformed geometries overlap as expected, boundaries/points fall in the intended region, and distances/areas use an appropriate projected CRS. For rasters, check CRS, affine transform, extent, shape/resolution, masks and nodata; sample known pixels/locations and verify bounds/orientation.
3. **Processing:** recompute selected aggregates for a few groups by hand; check counts and time-window boundaries. For interpolation, compare predicted and observed values at held-out spatial units, inspect residuals and coverage, and compare method/resolution sensitivity. Do not validate only against training observations.
4. **Visual:** inspect the *saved* PNG/PDF, not just notebook output. Confirm legend units and break inclusivity, consistent cross-panel scales, labels, missing-data appearance, symbol overlap, readable typography, contrast, projection/extent, no accidental crop, and that data are not hidden by basemap. Inspect in grayscale or a color-vision simulation when feasible.
5. **Artifact/reproducibility:** reopen GeoPackage/GeoTIFF outputs and confirm schema, CRS, bounds, transform, units/tags/nodata, feature count and expected values. Ensure the map and data file correspond to the same processing run. Rerun from recorded inputs and parameters where feasible.

Expected outcome: a legible map plus a reproducible, correctly georeferenced artifact and a short caption/metadata record that lets another analyst understand exactly what values, place, time, method and uncertainty/limitations it represents. A successful render alone is not evidence of analytical correctness.

## Evidence notes

Source-specific requirements and conditional decisions are linked in the package evidence ledger. Key source assumptions: AQS field meanings apply only to AQS-format data; the AirNow ranges are US Daily AQI categories, not universal concentration classes; GeoPandas/Rasterio/Matplotlib APIs and current docs evolve. The spatial-CV evidence supports avoiding naïve random validation for spatially structured prediction, but does not prescribe a unique block design for all air-quality tasks. No independent benchmark of agent performance or universal mapping recipe is claimed.

## Decision rules and supporting evidence

### aqs-observation-semantics

When: Input follows EPA AQS pipe-delimited or compatible raw-data semantics, or key interpretation fields are uncertain.

Action: Define whether the geographic claim concerns actual monitor locations, a physically modeled concentration field or a population exposure estimate; establish source sampling support, pollutant/meteorology and observation time first. Then interpret sample duration, units, date/time and qualifiers using the AQS field definitions; verify code meanings and local-standard-time convention before temporal aggregation, and retain/describe any QA or exceptional-event filtering choices.

Limits: AQS semantics do not automatically apply to other sources. Do not invent mapping from codes, convert local standard time to civil time without source details, or discard qualifiers without justification.

Check: Compare input header and codes against current provider documentation; confirm the unit and sample-duration code, timezone, QA treatment, duplicate key and period boundaries; report retained and excluded records.

Sources: [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html), [AQS Format | Air Quality System](https://aqs.epa.gov/aqsweb/documents/AQS_Format.html)

### crs-assign-versus-transform

When: A vector or tabular coordinate layer has a missing CRS or needs analysis/display in a different CRS.

Action: Choose projection and spatial processing only after identifying which regional atmospheric relationships, monitor footprints and actual measurement distances must be preserved. Then set CRS metadata only when source coordinate reference is known but missing; transform coordinates between known CRSs using to_crs. Choose projection for region and purpose, and avoid planar distance/area operations in geographic degrees.

Limits: Never infer a CRS from coordinates alone or use placeholder EPSG codes. Projection selection depends on extent and task; no projection preserves every property.

Check: Check recorded source CRS and coordinate units before/after; inspect transformed bounds and layer overlays against known geography; confirm analysis units are appropriate for area/distance.

Sources: [Projections — GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/user_guide/projections.html), [Projections — GeoPandas 1.1.2.dev104+g3a911eb2c.d20260617 documentation](https://geopandas.readthedocs.io/en/latest/docs/user_guide/projections.html)

### raster-georeferencing-verification

When: A gridded product is opened, plotted, resampled, reprojected or exported.

Action: Check raster CRS and pixel-to-world georeferencing transform separately, plus dimensions, bounds, resolution and nodata/mask before analysis or display; propagate georeferencing and metadata through export.

Limits: A valid CRS does not guarantee correct transform/orientation, and a transform does not establish what bands or values mean. Do not interpret nodata as zero or resample without a reason.

Check: Reopen output in Rasterio; compare CRS, transform, bounds, shape, resolution, mask/nodata and representative pixel values to intended output; visually compare placement/orientation to trusted boundaries.

Sources: [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/georeferencing.rst.txt), [Untitled](https://rasterio.readthedocs.io/en/latest/_sources/topics/georeferencing.rst.txt)

### aqi-classes-only-for-aqi

When: Map values are explicitly valid US Daily AQI values for ozone or particle pollution and the task intends those categories.

Action: Use official AQI class boundaries, names and associated colors, and present category labels and AQI unit/period. Use a quantity-appropriate encoding for raw concentration or a different jurisdiction/index.

Limits: The cited AirNow source is AQI Basics for ozone and particle pollution; it is not concentration classification or the full AQI calculation specification. Confirm current official requirements and the specific product's validity.

Check: Check source's AQI product type, jurisdiction and temporal period; verify each boundary value enters the correct class (especially 50/51, 100/101, 150/151 etc.) and legend descriptions match official categories.

Sources: [Untitled](https://document.airnow.gov/air-quality-index-aqi-basics.pdf)

### quantitative-color-scale

When: Choosing a continuous quantitative encoding for concentration, difference, or another numeric field.

Action: Choose scale type based on semantics (sequential for ordered magnitude, diverging only around a meaningful reference); generally prefer perceptually interpretable lightness progression, explicitly set normalization and legend units, and distinguish missing data.

Limits: No palette or normalization is universally correct; a sequential palette does not itself establish pollutant severity or regulatory meaning. Test accessibility and maintain common scales when comparing panels.

Check: Review the plotted scale and legend against the variable meaning and value range; check endpoints, clipping, missing-data color and accessibility; verify comparable panels have consistent normalization.

Sources: [https://matplotlib.org/stable/users/explain/colors/colormaps.html](https://matplotlib.org/stable/users/explain/colors/colormaps.html), [https://matplotlib.org/stable/users/explain/colors/colormaps.html](https://matplotlib.org/stable/users/explain/colors/colormaps.html)

### spatial-prediction-validation

When: The map includes interpolated/modelled predictions and predictive accuracy or generalization is being evaluated.

Action: Choose validation partitions to reflect intended deployment; account for spatial dependence, using spatially separated held-out locations/blocks and, where suitable, exclusion buffers rather than relying only on random splits. Report error metrics, validation design and spatial coverage.

Limits: This paper's simulations do not identify one universally optimal scheme, and spatial separation may not match every prediction target. Direct observed-station maps do not need predictive validation.

Check: Check for spatial overlap/proximity between train and holdout using the relevant projected CRS; confirm folds reflect target locations and report held-out performance and uncertainty, not training fit.

Sources: [Assessing the performance of spatial cross-validation approaches for models of spatially structured data](https://doi.org/10.48550/arxiv.2303.07334), [Assessing the performance of spatial cross-validation approaches for models of spatially structured data](https://doi.org/10.48550/arxiv.2303.07334)

## Build verification status

provisional. This does not establish superiority to the base model.

- Conceptual guidance only; no packaged helper code or executable test suite was created or run.
- No independently supplied reference suite, external expert review, or unseen-task evaluation is available; publication is provisional and is not a claim of independent validation.
- AirNow AQI categories apply only to the specified US Daily AQI context; consult current jurisdiction-specific instructions for official computations and special cases.
- Projection, interpolation, aggregation, completeness thresholds, class breaks, and resampling must be selected for the particular data and purpose; the skill does not prescribe universal settings.
- Current third-party library APIs vary; examples are sketches and require verification against the installed versions and actual data schema.
