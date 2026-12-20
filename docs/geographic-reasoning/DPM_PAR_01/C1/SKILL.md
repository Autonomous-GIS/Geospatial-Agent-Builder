# Python GIS Skill: Monitoring Data Harmonization

## Purpose

Use this skill to combine monitoring datasets from different sources into a consistent, spatially and temporally interpretable form. It applies to environmental, public-health, infrastructure, ecological, and other monitoring data represented as station observations, field samples, sensor time series, vector features, or rasters.

Harmonization makes datasets comparable without hiding their differences. It includes reconciling schemas, meanings, units, coordinate systems, time conventions, measurement methods, quality flags, and spatial or temporal support.

The goal is **not** to make all records look identical at the cost of their meaning. Preserve source data, document decisions, and distinguish a genuine conversion from an assumption or estimate.

## Operating principles

1. **Preserve the source.** Never overwrite or silently “clean” original inputs.
2. **Make decisions explicit.** Record mappings, conversions, assumptions, exclusions, and software versions.
3. **Preserve meaning.** A measurement’s parameter, method, units, qualifiers, detection limits, and sampling support matter.
4. **Do not infer precision.** Reprojection, resampling, interpolation, or aggregation cannot add information absent from the source.
5. **Separate harmonization from analysis.** Keep transformations reproducible and avoid embedding analytical choices in data-cleaning code.
6. **Fail visibly.** Unresolved units, ambiguous timestamps, unknown CRS, or conflicting identifiers should trigger review rather than silent defaults.
7. **Retain uncertainty and quality.** Do not discard source flags, uncertainty estimates, or detection-limit information merely to simplify a table.

## What to harmonize

Assess each dimension independently. A dataset can be harmonized in one dimension and remain incompatible in another.

| Dimension | Examples of incompatibility |
|---|---|
| Schema | `site`, `station_id`, and `location` refer to the same concept; fields have different types or names |
| Semantics | “Temperature” could mean air, water, or soil temperature |
| Units | mg/L versus µg/L; feet versus metres; degrees Fahrenheit versus Celsius |
| Space | Different CRS, datums, coordinate order, geometry types, or spatial support |
| Time | Local time versus UTC; date-only versus timestamp; different averaging intervals |
| Sampling | Grab sample, hourly sensor average, and daily maximum are not equivalent observations |
| Methods | Different instruments, analytical methods, detection limits, or protocols |
| Quality | Different flag systems, censoring conventions, missing-value codes, or uncertainty fields |
| Categories | Different names, codes, capitalization, or classification schemes |

## Recommended workflow

### 1. Inventory and profile inputs

Before transforming data, determine:

- File formats, encodings, delimiters, and sheet names.
- Row and column counts, data types, null rates, unique identifiers, and duplicates.
- Candidate identifier, parameter, value, unit, timestamp, quality, and location fields.
- Whether coordinates are present, which coordinate order is used, and whether a CRS is documented.
- Whether time values include a timezone or represent local civil time.
- Whether values include sentinels such as `-9999`, text qualifiers such as `<`, or separate detection-limit columns.
- Whether vector and raster data represent points, boundaries, grids, instantaneous readings, or aggregates.

Do not infer a CRS solely from plausible-looking coordinate values. Record the evidence used to establish it.

Typical Python tools:

- `pandas` for tables and time series.
- `geopandas` and `shapely` for vector data.
- `pyproj` for CRS inspection and transformation.
- `rasterio` and `rioxarray` for raster data.
- `xarray` for multidimensional and gridded time series.
- `pint` for dimensional unit conversion.
- `pandera` or explicit checks for schema validation.

### 2. Define a canonical model

Choose a canonical schema suited to the intended use. Keep source-specific fields where useful and retain the original source identifiers.

A practical long-form observation table may include:

| Field | Meaning |
|---|---|
| `observation_id` | Stable identifier for this source observation or harmonized record |
| `source_dataset` | Dataset, organization, or file identifier |
| `source_record_id` | Original row or record identifier |
| `site_id` | Harmonized station or location identifier |
| `parameter_code` | Controlled code for the measured property |
| `parameter_name` | Human-readable name |
| `value` | Numeric observation, where available |
| `unit` | Unit associated with `value` |
| `observed_at` | Observation time in UTC, if known |
| `time_start`, `time_end` | Support interval for an aggregate or sample period |
| `method` | Instrument, analytical method, or protocol |
| `sample_type` | Grab, continuous, composite, daily statistic, and so on |
| `qualifier` | Source qualifier or harmonized qualifier |
| `detection_limit` | Detection or reporting limit, with its unit |
| `quality_flag` | Source and/or harmonized quality status |
| `uncertainty` | Measurement uncertainty, where available |
| `geometry` | Location geometry, usually a point for a station |
| `source_crs` | CRS as supplied or inferred with documented evidence |
| `provenance` | Transformation history or a reference to it |

Do not force all records into a single table if doing so obscures structure. A normalized design may separate observations, sites, parameters, methods, and source metadata, linked by stable keys.

### 3. Map fields and meanings

Create explicit mappings from source fields and codes to canonical fields and controlled vocabularies. Keep the mapping in configuration or a data dictionary, not scattered through code.

For each mapping, record:

- Source field or code.
- Canonical field or code.
- Mapping rule.
- Whether it is exact, approximate, or unresolved.
- The reason and supporting documentation.
- The version or date of the mapping.

Do not equate similarly named parameters unless their definitions, matrix, fraction, depth, and method are compatible. For example, total concentration and dissolved concentration are not interchangeable; air temperature and water temperature are different parameters.

### 4. Harmonize identifiers and categories

Normalize only what is safe, such as trimming surrounding whitespace or applying documented case normalization. Preserve the original value in a source field.

Use explicit alias tables for station names, parameter codes, and category values. Avoid fuzzy matching as an automatic final decision: it can merge distinct sites or parameters. Use fuzzy matches to generate review candidates, then resolve them with authoritative metadata or human confirmation.

Check that:

- Each canonical site maps to the intended source sites.
- Site names are not used as unique keys unless guaranteed unique.
- Reused identifiers across organizations are disambiguated with a namespace.
- Many-to-one mappings are intentional and documented.

### 5. Harmonize units and measurement meaning

Convert values only when the source unit is known and dimensionally compatible with the canonical unit. Convert detection limits and uncertainty values using the same rule as the observation. Record the original value and unit if auditability is important.

Do not convert or combine values just because they are numeric. Confirm:

- The measured quantity and medium are the same.
- The units have compatible dimensions.
- The concentration basis is comparable (for example, mass per volume versus mass per mass).
- The measurement method and sampling support are acceptable for the intended comparison.
- The qualifier and censoring behavior are understood.

For censored values such as `<0.01`, do not silently replace the value with zero, half the limit, or the limit. Preserve the qualifier and limit; apply a documented statistical method only during analysis.

Illustrative unit conversion with `pint`:

```python
import pandas as pd
import pint

ureg = pint.UnitRegistry()
Q_ = ureg.Quantity

def convert_value(value, source_unit, target_unit):
    """Convert a numeric value; reject missing or incompatible units."""
    if pd.isna(value):
        return value
    if not source_unit or not target_unit:
        raise ValueError("A source and target unit are required")
    return Q_(float(value), source_unit).to(target_unit).magnitude
```

In production, validate the accepted unit strings and parameter-to-unit rules. Do not parse ambiguous unit labels by guessing.

### 6. Harmonize spatial information

#### Vector data and station coordinates

- Inspect the declared CRS with `gdf.crs`.
- If the CRS is known, use `to_crs()` to transform coordinates.
- If coordinates are known to be in a CRS but incorrectly or not declared, set the CRS only when supported by source documentation or authoritative evidence. `set_crs()` assigns metadata; it does **not** transform coordinates.
- Check for invalid or empty geometries, impossible coordinate ranges, swapped latitude/longitude, duplicates, and locations outside expected bounds.
- Preserve the source coordinates and CRS when transformations must be auditable.
- Use an appropriate projected CRS for distance, area, or buffering; do not calculate metres or square metres directly from longitude and latitude coordinates.

Example:

```python
import geopandas as gpd

gdf = gpd.read_file("stations.gpkg")

if gdf.crs is None:
    raise ValueError("Unknown CRS: establish it from authoritative metadata")

# Transform to a chosen analysis CRS only after identifying a suitable target.
stations_projected = gdf.to_crs("EPSG:32610")
```

The example target CRS is illustrative only. Select a CRS appropriate to the study region and measurement purpose. For large or multi-zone areas, assess projection distortion and consider geodesic methods where appropriate.

#### Spatial matching and joins

Use spatial joins only when the relationship is meaningful:

- Point-in-polygon assignment is appropriate for assigning a site to a region when boundary rules are clear.
- Nearest-feature matching requires a maximum distance, a suitable CRS or geodesic calculation, and review of ambiguous matches.
- Station identity should ordinarily come from identifiers or authoritative registries, not from proximity alone.
- A point lying on a polygon boundary may match multiple features; define a deterministic rule or retain the ambiguity.

Record the match method, distance, candidate count, and chosen feature where relevant.

#### Raster data

Before combining rasters, compare CRS, transform, resolution, extent, dimensions, band meaning, units, nodata values, pixel alignment, and temporal support.

Reproject or resample only when required for a stated analysis:

- Continuous variables commonly use bilinear or cubic resampling, if suitable for the variable.
- Categorical classes generally require nearest-neighbor resampling.
- Counts, masks, and conservation-sensitive quantities need methods appropriate to their semantics.
- Resampling is not a neutral operation. Record the source and target grids and the resampling method.

Do not treat nodata as zero. Check that output nodata values and masks remain correct after processing. Use `rasterio` or `rioxarray` and verify georeferencing after writing.

### 7. Harmonize time

Establish what each time value means before conversion:

- Instantaneous reading, sample collection time, laboratory result time, or reporting time.
- UTC, a named local timezone, fixed offset, or unspecified local time.
- Start/end of an interval, interval midpoint, or timestamp representing a summary.
- Calendar date versus exact time.

For timestamps with a known offset, convert to UTC. For naive timestamps, do not assume UTC unless source documentation supports that assumption. Localizing times near daylight-saving transitions can be ambiguous or nonexistent; handle this explicitly.

Example for timestamps known to be UTC:

```python
import pandas as pd

df["observed_at"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")

invalid = df["timestamp"].notna() & df["observed_at"].isna()
if invalid.any():
    raise ValueError(f"{invalid.sum()} timestamps could not be parsed")
```

This is **not** a safe default for timestamps documented as local time. Parse and localize those using the documented timezone, then convert to UTC, resolving daylight-saving ambiguities according to a documented rule.

When aligning time series:

- Resample only after defining the target interval, timezone, and aggregation statistic.
- Keep interval bounds or aggregation metadata.
- Do not mix hourly means, hourly maxima, instantaneous measurements, and daily samples as if they were equivalent.
- Avoid filling gaps by interpolation unless the analysis requires it and the method and limits are explicit.
- Avoid aggregating across long gaps or irregular sampling without checking coverage.
- Report observation counts and coverage for each aggregate.

### 8. Harmonize missing values and quality flags

Distinguish:

- No measurement.
- Measurement present but invalid.
- Below detection or reporting limit.
- Rejected by a quality-control process.
- Not applicable.
- Missing because of a known operational outage.

Convert documented sentinel values to nulls only after confirming their meaning. Preserve source quality codes and create a separate, documented harmonized flag if needed. Never delete flagged observations by default; define which flags are excluded for each use case.

Recommended practice:

- Retain raw value, raw qualifier, and raw quality code.
- Store the parsed numeric value separately if values contain text qualifiers.
- Keep the detection limit and its unit.
- Document how each source flag maps to a harmonized category.
- Summarize counts by quality status before and after processing.

### 9. Apply spatial and temporal aggregation cautiously

Aggregation is an analytical decision, not a generic cleaning step. Before aggregating, determine:

- The statistic required (mean, median, sum, minimum, maximum, count, or another measure).
- Whether observations have comparable units, methods, and support.
- Whether weights are needed (for example, duration or sampling effort).
- How missing intervals and unequal sampling rates are handled.
- How uncertainty and quality flags propagate.
- Whether the intended output represents a point, region, pixel, or time interval.

Do not use an unweighted mean to combine records with different durations or sampling designs unless that is justified. Do not aggregate concentrations, rates, counts, or percentages using the same default rule. Keep the number of contributing observations and temporal coverage with each aggregate.

Spatial interpolation, gridding, and areal summaries require additional assumptions about spatial dependence and support. They are not required merely because input locations differ. Validate interpolation with an appropriate spatial validation design, not only random train/test splitting when nearby samples are correlated.

## Implementation pattern

Use a staged, reproducible pipeline:

1. **Read:** load source data without changing it.
2. **Profile:** inspect schema, values, CRS, temporal conventions, and quality indicators.
3. **Normalize schema:** rename and type fields through explicit mappings.
4. **Normalize semantics:** map parameters, categories, identifiers, and methods.
5. **Convert units:** apply validated, parameter-specific conversions.
6. **Normalize space and time:** transform known CRSs and resolve documented timezones.
7. **Apply QA rules:** flag or exclude records according to stated requirements.
8. **Write outputs:** save harmonized data and a transformation log.
9. **Validate:** run structural, numerical, spatial, temporal, and reconciliation checks.
10. **Report:** summarize changes, unresolved issues, and expected limitations.

Use configuration files for source-specific mappings, canonical units, timezone rules, CRS definitions, and quality-code mappings. Keep those configurations version-controlled. Make processing idempotent where possible: rerunning the pipeline on the same inputs and configuration should produce equivalent outputs.

Keep raw and harmonized outputs separate. Prefer open, self-describing formats such as GeoPackage for vector data, GeoTIFF or cloud-optimized GeoTIFF for rasters, and Parquet for tabular data when supported by the workflow. Store CRS, units, time conventions, field definitions, and lineage in metadata or accompanying documentation.

## Validation and verification

A harmonized result is not correct merely because the code ran. Verify each transformation and the resulting dataset.

### Schema and record checks

- Required fields exist and have expected types.
- Record counts before and after processing reconcile with documented exclusions, splits, or aggregations.
- Stable identifiers are present and unique where required.
- Null rates and category values are within expectations.
- Duplicate checks use the full observation identity, not value alone.
- Every excluded or rejected record has a reason.

### Semantic and unit checks

- Parameter names and codes map only through approved mappings.
- Each parameter has an allowed unit and compatible measurement basis.
- Converted values are finite where expected and within plausible ranges.
- Unit conversions are verified with known test values or independent calculations.
- Detection limits and uncertainties were converted consistently with values.
- Qualifiers and censoring information survived the transformation.

### Spatial checks

- Input and output CRS metadata are correct.
- Coordinate transformations are plausible for known control points or source locations.
- Geometries are valid and nonempty where required.
- Coordinates fall within expected geographic bounds.
- Distance or area operations use an appropriate CRS or geodesic method.
- Spatial joins have expected match counts, and ambiguous or unmatched cases are reported.
- Raster output has the intended CRS, transform, dimensions, resolution, extent, band semantics, and nodata behavior.

### Temporal checks

- Timestamps parse according to documented timezone rules.
- UTC conversion is verified using known examples.
- Start and end times are ordered and represent the intended support.
- Duplicate timestamp records are reviewed rather than blindly removed.
- Resampling or aggregation reports counts and coverage.
- Daylight-saving, leap-day, and interval-boundary behavior is tested when relevant.

### Reconciliation and reproducibility

Produce a processing summary containing:

- Input files and checksums or stable source identifiers.
- Input and output record counts.
- Counts parsed, converted, flagged, rejected, unmatched, and aggregated.
- CRS transformations and unit conversions.
- Mappings and assumptions used.
- Software and dependency versions.
- Warnings and unresolved issues.
- Output locations and processing timestamp.

For high-impact transformations, compare representative records manually against the source, and compare independently computed summaries or known control points. Add unit tests for mappings, conversions, timezone handling, CRS transformations, and QA rules.

## Common errors and mitigations

| Error | Why it is harmful | Mitigation |
|---|---|---|
| Assigning a CRS with `set_crs()` when coordinates need transformation | Coordinates remain unchanged but are mislabelled | Establish source CRS, then use `to_crs()` |
| Guessing CRS from coordinate magnitude | Multiple CRSs can have plausible ranges | Use authoritative metadata or control points; report uncertainty |
| Assuming naive timestamps are UTC | Shifts local observations in time | Use documented timezone rules; preserve unresolved values for review |
| Treating all similarly named variables as equivalent | Combines different measurement concepts | Map using parameter definitions, matrix, method, depth, and support |
| Mixing incompatible units or measurement bases | Produces numerically plausible but invalid comparisons | Validate dimensional and semantic compatibility before conversion |
| Replacing `<limit` with zero or the limit | Distorts distributions and trends | Preserve qualifier and limit; use an explicit censored-data method |
| Converting all missing codes without source review | Can erase valid observations or conceal status | Confirm each sentinel and retain source values and flags |
| Averaging irregular or differently sampled observations | Can overweight periods or sites with more records | Define weighting, coverage, interval, and support rules |
| Using latitude/longitude for planar distance or area | Produces invalid or distorted measurements | Use an appropriate projected CRS or geodesic calculation |
| Using nearest-neighbor matches without a threshold | Can attach records to the wrong site or region | Set a maximum distance and review ambiguity |
| Resampling rasters without considering variable semantics | Can create invalid classes, counts, or totals | Choose a method for the variable and document its effects |
| Removing duplicates based only on equal values | Distinct observations can share values | Define duplicate identity from site, parameter, time, method, and source |
| Dropping quality flags after filtering | Hides why records were retained or removed | Keep raw flags and document selection rules |
| Overwriting source data or output files without provenance | Prevents audit and reproduction | Use separate immutable inputs and versioned outputs |

## Expected outcomes

A successful harmonization produces:

- A documented canonical schema with stable identifiers.
- Spatial features or coordinates with known, verified CRS information.
- Timestamps with explicit timezone and support conventions where available.
- Values in declared, compatible units with conversions recorded.
- Retained source qualifiers, quality flags, detection limits, and uncertainty where supplied.
- Transparent handling of missing, invalid, censored, unmatched, and excluded records.
- Reproducible outputs and a concise processing report.
- A clear statement of remaining incompatibilities and limitations.

Harmonization does **not** guarantee that different monitoring programs are scientifically interchangeable. The final report should identify material differences in sampling design, methods, instrumentation, spatial or temporal support, and data quality that remain relevant to interpretation.

## Decision rule for unresolved information

When critical information is missing or contradictory:

1. Identify which conclusions or transformations depend on it.
2. Seek authoritative metadata, documentation, or source-owner confirmation.
3. If uncertainty remains, do not silently choose a default.
4. Preserve the original fields and values.
5. Mark the affected records or dataset as unresolved and explain which uses are unsafe.
6. Proceed only with transformations that do not depend on the unresolved information, or request clarification.