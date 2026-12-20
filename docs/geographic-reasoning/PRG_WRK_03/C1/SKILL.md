---
name: healthcare-gis-aggregation
description: Reusable guidance for aggregating healthcare and population data in Python GIS workflows, including spatial joins, areal summaries, rates, accessibility measures, privacy safeguards, and validation.
---

# Healthcare GIS Data Aggregation

## Purpose

Use this skill to design, implement, and validate Python workflows that combine healthcare data with geographic boundaries or population data. Typical tasks include:

- Counting encounters, patients, providers, facilities, or services by area
- Calculating healthcare rates using population or other denominators
- Summarizing demographic or health indicators by administrative area
- Assigning facilities or records to service areas
- Estimating access to healthcare using distance, travel time, or spatial weights
- Producing privacy-conscious, reproducible GIS outputs

Treat health-related location data as sensitive. Minimize the data handled, follow the applicable legal and organizational privacy requirements, and do not assume that removing names makes precise locations safe to publish.

## Operating principles

1. **Clarify the unit of analysis.** Determine whether a row represents a person, encounter, claim, provider, facility, or other entity.
2. **Define the target geography.** Record its source, vintage, identifier, and intended role.
3. **Choose the correct aggregation method.** A point-in-polygon count, an areal interpolation, and a travel-time catchment answer different questions.
4. **Keep numerators and denominators aligned.** Use compatible periods, populations, geographic definitions, and inclusion rules.
5. **Preserve uncertainty and missingness.** Do not silently convert unknown values into zero.
6. **Use an appropriate CRS for spatial operations.** Geographic coordinates are not planar distances or areas.
7. **Protect privacy by design.** Avoid unnecessary person-level coordinates, identifiers, and fine-grained outputs.
8. **Make the analysis reproducible.** Record inputs, parameters, software versions, and transformation steps.
9. **Validate before interpreting.** Check counts, geometry, joins, rates, and spatial coverage independently.

## Key concepts

### Units, records, and measures

- **Event-level data:** A row may represent an encounter or service, so counting rows measures events, not unique people.
- **Person-level data:** Multiple records per person may need deduplication under a documented rule.
- **Facility-level data:** A facility count is not a measure of patient volume or service capacity.
- **Numerator:** The count or quantity of interest, such as eligible encounters.
- **Denominator:** The population at risk or other comparison base, such as resident population.
- **Rate:** A numerator divided by a compatible denominator, often multiplied by a scale such as 1,000 or 100,000.

Do not describe event counts as patient counts, or provider counts as capacity, unless the data support that interpretation.

### Geographic units and spatial support

Administrative boundaries, ZIP-like areas, census units, custom service areas, and raster cells have different definitions and vintages. Use stable geographic identifiers rather than display names wherever possible. Names can change, be duplicated, or differ in spelling.

The **modifiable areal unit problem (MAUP)** means that patterns and rates can change when boundaries or aggregation scales change. Area-level summaries describe areas, not necessarily the individuals within them. Avoid individual-level claims from aggregated results; this is an ecological inference risk.

### Spatial assignment methods

Choose a method based on the question:

- **Point-in-polygon:** Assign each valid point to the polygon containing it. Suitable for geocoded events or facilities when point locations are sufficiently accurate.
- **Nearest polygon or facility:** Assign to the nearest feature using a distance metric. Use only when “nearest” is meaningful and the distance CRS is suitable.
- **Areal interpolation:** Transfer counts or measures between overlapping polygon systems when source and target boundaries differ. Simple area-weighted interpolation assumes uniform distribution within source polygons; population-weighted approaches may be more appropriate when a suitable ancillary population layer exists.
- **Raster zonal summary:** Summarize cells within polygons, such as population or environmental exposure. Define whether boundary cells are included by center, overlap fraction, or another rule.
- **Network or travel-time analysis:** Estimate accessibility along a transport network. Straight-line distance is a proxy, not a travel-time measure.

Document the assignment rule, treatment of boundary points, unmatched records, and any interpolation assumptions.

### CRS and measurement

- Longitude/latitude coordinates commonly use a geographic CRS such as EPSG:4326. They are suitable for storage and many web maps, but not for planar distance or area calculations.
- Reproject to a suitable local projected CRS before measuring distance or area. Choose a CRS appropriate to the study region and metric.
- Do not assign a CRS to coordinates merely to make an operation run. **Setting** a CRS declares what coordinates already mean; **reprojecting** transforms coordinates from one CRS to another.
- For large or cross-region studies, consider geodesic calculations or region-appropriate projections, and document the choice.

## Recommended workflow

### 1. Define the question and output

Before coding, specify:

- What each input row represents
- The measure to aggregate and the inclusion/exclusion rules
- The target geographic unit and its vintage
- The relevant time period and population denominator
- Whether the output is counts, rates, proportions, distances, or another measure
- Required privacy constraints and publication scale
- How unmatched and missing records will be handled

### 2. Inspect and profile inputs

For each source, inspect:

- File format, schema, row count, and data types
- Unique identifiers and duplicate patterns
- Null, invalid, or out-of-range coordinates
- Geometry type, CRS, extent, and validity
- Time range and geographic coverage
- Whether the source is event-level, person-level, or facility-level
- Data provenance, version, and permitted use

Use a minimum necessary data principle: load only fields needed for the analysis.

### 3. Normalize identifiers and prepare geometry

- Standardize join keys without losing meaningful leading zeroes. Geographic codes should generally be treated as strings.
- Normalize dates and time zones when time period matters.
- Validate coordinates against plausible study-area bounds, but do not use bounds alone as proof that a location is correct.
- Check and, when justified, repair invalid polygon geometries. Record how many were changed.
- Ensure both layers have a known CRS before spatial operations.

### 4. Assign records to geography

For point-to-polygon assignment:

- Reproject both layers to the same CRS if needed.
- Use an explicitly chosen spatial predicate.
- Inspect unmatched points and points that match more than one polygon.
- Define a deterministic boundary rule. A point on a shared edge can be assigned to multiple polygons under some predicates; use an appropriate predicate or a documented tie-breaking rule.
- Do not discard unmatched records without reporting their count and likely causes.

If input coordinates are approximate, geocoded to a centroid, or masked, the assigned area may be unreliable. Consider aggregating to a coarser geography or reporting the uncertainty.

### 5. Aggregate and calculate measures

- Aggregate using the correct unit of analysis and unique key.
- Keep separate fields for counts, denominators, and derived rates.
- Join area-level denominators using stable geographic identifiers and matching vintages.
- Handle zero or missing denominators explicitly. A rate with denominator zero is undefined; a missing denominator is not zero.
- Preserve suppression or missing-value indicators where present.
- Do not average area-level rates to create an overall rate. Recalculate the overall rate from summed numerators and denominators.

### 6. Validate, document, and export

- Compare totals before and after assignment and aggregation.
- Confirm output geometry, CRS, key uniqueness, and expected number of areas.
- Check for unexpected nulls, duplicate area rows, negative counts, or impossible rates.
- Save metadata describing sources, dates, CRS, methods, exclusions, and limitations.
- Choose an output format that preserves the needed geometry and field types. For interchange, GeoPackage is usually preferable to Shapefile when field names, types, or encoding matter.

## Python implementation patterns

Install or use a managed environment with compatible versions of `pandas`, `geopandas`, `shapely`, `pyproj`, and `pyogrio` or another supported I/O engine. For large datasets, consider spatial indexes, chunked processing, database-backed processing, or DuckDB/GeoParquet workflows.

### Point-in-polygon aggregation

This pattern assumes a point layer, a polygon layer with a unique `area_id`, and one row per event. Adapt the predicate and deduplication rules to the data and question.

```python
import geopandas as gpd
import pandas as pd

# Read only needed columns where supported by the data source.
events = gpd.read_file("events.gpkg", layer="events")
areas = gpd.read_file("boundaries.gpkg", layer="areas")

required_area_fields = {"area_id", "geometry"}
if not required_area_fields.issubset(areas.columns):
    raise ValueError("Areas must contain a unique area_id and geometry.")

if areas["area_id"].isna().any():
    raise ValueError("Area identifiers must not be null.")
if areas["area_id"].duplicated().any():
    raise ValueError("Area identifiers must be unique.")

if events.crs is None or areas.crs is None:
    raise ValueError("Both layers must have a known CRS.")

# Check and repair only if justified; retain a record of repairs in production.
areas["geometry"] = areas.geometry.make_valid()

# Use a suitable projected CRS when the study region allows it.
# For point-in-polygon, matching CRSs are required; projection is not always
# necessary for the containment test itself, but is useful for metric work.
analysis_crs = areas.estimate_utm_crs()
if analysis_crs is None:
    raise ValueError("Choose an appropriate analysis CRS explicitly.")

events = events.to_crs(analysis_crs)
areas = areas.to_crs(analysis_crs)

# Remove records without usable point geometry, but report the count.
invalid_points = events.geometry.isna() | events.geometry.is_empty
print(f"Events with missing/empty geometry: {int(invalid_points.sum())}")
events_ok = events.loc[~invalid_points].copy()

# 'within' assigns points strictly inside polygons. Points on boundaries may
# remain unmatched; select and document a boundary policy for the use case.
joined = gpd.sjoin(
    events_ok,
    areas[["area_id", "geometry"]],
    how="left",
    predicate="within",
)

unmatched = joined["area_id"].isna()
print(f"Unmatched event rows: {int(unmatched.sum())}")

# If a record can match multiple areas, resolve it explicitly rather than
# silently counting it more than once.
matched = joined.loc[~unmatched].copy()
if matched["event_id"].duplicated().any():
    raise ValueError(
        "Some events matched multiple areas. Apply a documented boundary rule."
    )

# Use a stable event identifier and deduplicate only if the analytical unit
# is unique events. Do not deduplicate merely to reduce a count.
counts = (
    matched.groupby("area_id", as_index=False)
    .agg(event_count=("event_id", "nunique"))
)

result = areas.merge(counts, on="area_id", how="left", validate="one_to_one")
result["event_count"] = result["event_count"].fillna(0).astype("int64")
```

Important adaptations:

- If each row is already a unique person, count distinct person IDs, not rows.
- If the target is encounters, count distinct encounter IDs, not people.
- If duplicate or repeated identifiers are expected, define the unit and deduplication rule before aggregation.
- `fillna(0)` is appropriate only when an area with no matched records genuinely means zero and the data are complete for the period. Otherwise preserve missingness and explain it.
- `estimate_utm_crs()` is a convenience for suitable regional studies, not a universal projection choice.

### Rates and denominators

```python
# denominators contains one row per area_id, with a compatible population field.
if denominators["area_id"].duplicated().any():
    raise ValueError("Denominator table must have one row per area_id.")

result = result.merge(
    denominators[["area_id", "population"]],
    on="area_id",
    how="left",
    validate="one_to_one",
)

# Keep missing and zero denominators distinguishable.
valid_denominator = result["population"].notna() & (result["population"] > 0)
result["rate_per_1000"] = pd.NA
result.loc[valid_denominator, "rate_per_1000"] = (
    result.loc[valid_denominator, "event_count"]
    / result.loc[valid_denominator, "population"]
    * 1000
)
```

Check whether the denominator is appropriate for the numerator. For example, resident population may not be the right denominator for services used by commuters or patients drawn from outside the area. The time period, geography, age range, and eligibility criteria should align as closely as possible.

### Areal interpolation

When source and target polygons differ, a basic area-weighted allocation for an extensive count is:

\[
\text{allocated count}_{ij}
=
\text{source count}_i
\times
\frac{\text{area}(S_i \cap T_j)}{\text{area}(S_i)}
\]

This assumes the source count is uniformly distributed across the source polygon. It may be poor for populations or services concentrated in particular locations. Prefer population-weighted interpolation, dasymetric mapping, or finer-grained source data when available and justified.

For an intensive measure such as a rate, do not generally interpolate the rate directly. Interpolate or allocate the compatible numerator and denominator, then calculate the target-area rate from those quantities.

### Accessibility and distance

For nearest-facility or buffer analyses:

- Reproject to a suitable metric CRS before planar distance or buffering.
- State whether distance is straight-line, road-network, transit, or travel-time distance.
- Consider facility capacity, service type, hours, and eligibility; nearest location alone may not represent access.
- Do not describe a Euclidean buffer as a travel-time catchment.
- For network analysis, verify network connectivity, travel mode, impedance attributes, and restrictions such as one-way streets or turn costs.

## Privacy and responsible handling

Healthcare location data can be identifying, especially when combined with rare conditions, dates, demographics, or small-area geography.

- Follow applicable laws, contractual terms, ethics approvals, and organizational policies. This skill is not legal advice.
- Use de-identified or appropriately protected data where possible, and do not assume de-identification removes risk.
- Avoid exposing direct identifiers or exact patient coordinates in maps, logs, temporary files, or examples.
- Restrict access and retain only what is needed for the task.
- Consider minimum cell-size rules, complementary suppression, spatial aggregation to larger areas, or controlled access before publication. Apply the governing policy; do not invent a universal threshold.
- Recognize that suppressing small counts alone may not prevent re-identification through differencing or external data.
- Do not use synthetic or illustrative data as if they were observed results.
- Record disclosure-control changes because suppression and aggregation alter interpretation.

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Counting rows without identifying the unit | Can confuse events, people, and facilities | Define the unit and count a validated unique identifier |
| Joining on names or mismatched codes | Causes missed or duplicated joins | Use stable identifiers, normalize types, and validate join cardinality |
| Dropping leading zeroes from geographic codes | Breaks geographic joins | Read identifiers as strings and preserve their full code format |
| Using longitude/latitude for planar distance or area | Produces incorrect metric results | Reproject to an appropriate projected CRS or use geodesic methods |
| Assigning rather than transforming a CRS | Mislabels coordinates | Use `set_crs` only when the CRS is known but missing; use `to_crs` to transform |
| Ignoring boundary points or multiple matches | Can omit or double-count records | Inspect edge cases and define a deterministic assignment rule |
| Treating missing records as zero | Confuses data absence with no events | Track completeness and preserve unknown values |
| Joining denominators from a different vintage | Produces misleading rates | Align geography and reference period or document the mismatch |
| Averaging local rates for a regional rate | Gives areas equal weight regardless of population | Sum compatible numerators and denominators, then divide |
| Interpolating rates as if they were counts | Can distort the measure | Allocate numerators and denominators separately, then recalculate |
| Using straight-line distance as travel time | Overstates what the analysis measures | Use a validated transport network or label the measure accurately |
| Repairing geometry without audit | Can alter boundaries or area | Record repairs, compare geometry counts and areas, and inspect material changes |
| Publishing fine-grained health maps without review | May create disclosure risk | Apply privacy review, aggregation, suppression, and access controls |

## Expected outcomes

A well-executed workflow should produce:

- One documented record per target area, unless the output is explicitly stratified by time or subgroup
- A stable area identifier and valid geometry in a declared CRS
- Clearly defined aggregate measures with their units and time periods
- Numerators and denominators that are traceable to source data
- Explicit handling of unmatched records, missing values, duplicates, and suppressed values
- Reproducible transformations and an audit trail
- Outputs at a level of detail appropriate to both the analytic question and privacy risk

The workflow does not establish causation, individual risk, or actual healthcare access merely by producing area-level counts or rates.

## Verification checklist

Before accepting or exporting results, verify all of the following:

### Input and geometry checks

- [ ] Every input has a source, version or vintage, date range, and known CRS.
- [ ] Coordinate ranges and study-area coverage are plausible.
- [ ] Geometries are valid or documented repairs have been made.
- [ ] Target geography identifiers are non-null and unique at the intended output level.

### Assignment and aggregation checks

- [ ] The count unit is explicit: events, unique people, providers, or facilities.
- [ ] Total input records, usable records, matched records, unmatched records, and excluded records are reported.
- [ ] No record is counted in multiple areas unless that is intended.
- [ ] Grouped counts reconcile to the matched input under the chosen counting rule.
- [ ] Areas with zero observations are distinguished from areas with incomplete data.

### Rate and denominator checks

- [ ] Numerator and denominator definitions, geographies, periods, and populations are compatible.
- [ ] Zero and missing denominators are handled separately.
- [ ] Rates are recalculated from aggregated numerators and denominators, not averaged from local rates.
- [ ] Rate units and scaling factors are stated.
- [ ] Extreme or impossible values are investigated rather than automatically removed.

### Spatial and privacy checks

- [ ] Distance and area measurements use an appropriate CRS or a documented geodesic method.
- [ ] Interpolation assumptions are stated and, where feasible, compared with alternatives.
- [ ] The map scale and output fields meet applicable disclosure-control requirements.
- [ ] Temporary files, logs, and exports do not reveal unnecessary sensitive information.

### Export and reproducibility checks

- [ ] The output has the expected number of rows, fields, and geometries.
- [ ] Reopening the exported file preserves geometry, CRS, identifiers, and numeric types.
- [ ] The processing script records key parameters, source paths or identifiers, package versions, and output location.
- [ ] A concise metadata note describes methods, limitations, exclusions, and privacy transformations.

## Interpretation guidance

Describe results in terms of the data and geography actually analyzed. Prefer statements such as “recorded encounters assigned to each area during the study period” over unsupported claims about residents’ health or access. Report coverage limitations, geocoding uncertainty, denominator mismatch, boundary and interpolation assumptions, privacy suppression, and the ecological nature of area-level measures.