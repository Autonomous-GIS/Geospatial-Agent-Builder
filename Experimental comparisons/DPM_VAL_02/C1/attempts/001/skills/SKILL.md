# Python GIS Geographic Attribute Validation

## Purpose

Use this skill to design, implement, and verify repeatable validation of geographic datasets in Python. It covers ordinary tabular attributes, attributes constrained by geography, and the geometry and coordinate-reference checks needed to interpret them safely.

Validation identifies records that violate declared rules. It should not silently repair, discard, or reinterpret source data. Keep findings traceable to source records, and distinguish confirmed errors from warnings or assumptions that require domain review.

## When to use this skill

Apply it when checking:

- GIS files, GeoDataFrames, spatial database extracts, or tabular data linked to geometry.
- Required fields, types, nulls, uniqueness, coded values, ranges, dates, and cross-field consistency.
- Geographic plausibility, such as coordinates outside an expected region or attributes inconsistent with a containing area.
- Geometry validity and spatial relationships that affect attribute interpretation.
- Data before analysis, publication, ingestion, or transfer to another system.

Do not assume a dataset is wrong merely because it differs from an external reference. Confirm the intended schema, units, jurisdiction, date, and source authority first.

## Core principles

1. **Make rules explicit.** Record the field, condition, severity, rationale, and any tolerance for every rule.
2. **Preserve the source.** Validate a copy or read-only view. Do not overwrite source values during checking.
3. **Return evidence.** Each finding should identify the feature, rule, field or relationship, observed value, and useful context.
4. **Separate errors from warnings.** A hard error violates an explicit requirement. A warning indicates a possible problem or a rule dependent on uncertain assumptions.
5. **Check the CRS and units before spatial calculations.** A coordinate value or area is meaningless without its reference system and units.
6. **Avoid silent coercion.** Parsing, normalization, reprojection, and correction are transformations. Record them and keep them separate from validation.
7. **Make checks reproducible.** Record software versions, input identifiers, CRS, rule configuration, and validation time where appropriate.

## Inputs and expected outputs

### Inputs

A validation task should establish, where possible:

- The dataset and stable feature identifier.
- Expected fields and types.
- Required/optional status and null policy.
- Allowed values, ranges, formats, units, and date rules.
- Cross-field constraints.
- Expected CRS and geographic coverage.
- Geometry type and spatial constraints.
- The authority and version of any reference dataset.
- Rule severity and acceptable tolerances.

If these are not provided, report the assumptions used. Do not invent strict business rules without labeling them as provisional.

### Outputs

A useful validation result includes:

- A summary: features checked, rules run, error count, warning count, and checks skipped.
- A machine-readable findings table with at least:
  - `feature_id`
  - `rule_id`
  - `severity`
  - `field` or relationship
  - `message`
  - `observed_value` where practical
- Optional diagnostic layers for spatial findings.
- A clear statement of limitations, including unavailable reference data or unresolved assumptions.

A finding table is often easier to filter and export than a single pass/fail flag. A dataset-level pass/fail can be derived from findings using a declared severity policy.

## Recommended workflow

### 1. Inspect without modifying

Load the data and inspect:

- Feature count, field names, dtypes, null counts, sample values.
- Geometry types and empty/null geometry counts.
- CRS, coordinate bounds, and duplicate identifiers.
- Input file, layer name, and relevant metadata.

For GeoPandas:

```python
import geopandas as gpd

gdf = gpd.read_file("input.gpkg", layer="features")

print(gdf.shape)
print(gdf.dtypes)
print(gdf.crs)
print(gdf.geometry.geom_type.value_counts(dropna=False))
print(gdf.isna().sum())
```

Do not infer that a missing CRS is EPSG:4326. A CRS must come from reliable metadata or an explicit user statement.

### 2. Define a rule inventory

Before coding, express rules in a compact, reviewable form. For example:

| Rule | Example condition | Typical severity |
|---|---|---|
| Required value | `parcel_id` is non-null | Error |
| Unique key | `parcel_id` is unique | Error |
| Domain | `status` is one of declared codes | Error |
| Range | `population >= 0` | Error |
| Cross-field | `end_date >= start_date` | Error |
| Coordinate plausibility | point lies in expected region | Warning or error |
| Reference match | point is within its declared district | Error or warning |
| Geometry validity | geometry is valid and non-empty | Error |
| Derived measure | reported area agrees with geometry area within tolerance | Warning or error |

Write down whether string whitespace, case, leading zeros, and numeric strings are significant. For example, `"0012"` may be an identifier and must not be converted to integer `12`.

### 3. Validate tabular attributes

Check schema, completeness, uniqueness, domains, ranges, formats, and relationships between fields. Report failures by feature rather than stopping at the first issue.

### 4. Validate geographic context

Check CRS, geometry, coordinate plausibility, spatial relationships, and any geometry-derived attributes. Use appropriate projected units for distance or area and document tolerances.

### 5. Review findings

Inspect counts and samples, test edge cases, and confirm that each reported finding corresponds to a real rule violation. Resolve ambiguous findings with the data owner rather than automatically changing data.

### 6. Deliver results reproducibly

Keep the original data intact. Export findings and, when useful, a copy of the input with validation flags or diagnostic geometries. Label derived outputs so they cannot be confused with source data.

## Attribute validation methods

### Schema and field presence

Check required fields explicitly:

```python
required = {"feature_id", "status", "effective_date"}
missing_fields = required - set(gdf.columns)

if missing_fields:
    raise ValueError(f"Missing required fields: {sorted(missing_fields)}")
```

Also compare expected and actual types. File readers may infer types differently across formats or files. Use explicit parsing only when the intended type is known.

### Missing and blank values

`isna()` identifies null-like values, but not empty strings or whitespace-only strings. For text fields, define whether these are equivalent to missing:

```python
import pandas as pd

text = gdf["status"].astype("string")
missing_or_blank = text.isna() | text.str.strip().eq("")
```

Do not treat values such as `"NA"`, `"unknown"`, or `0` as missing unless the data specification says so.

### Uniqueness

Check uniqueness of identifiers, including the intended scope. A key may be unique within a jurisdiction or date rather than across the whole dataset.

```python
duplicate_key = gdf["feature_id"].duplicated(keep=False)
```

For composite keys:

```python
key_cols = ["district_code", "local_id"]
duplicate_key = gdf.duplicated(subset=key_cols, keep=False)
```

Null key behavior should be specified: nulls may be prohibited, ignored for duplicate detection, or treated as duplicates by the business rule.

### Coded-value domains

Use explicit allowed values, preferably from a documented code list:

```python
allowed_status = {"active", "inactive", "pending"}
invalid_status = ~gdf["status"].isin(allowed_status)
```

Check for whitespace or case variation separately. If normalization is permitted, report both the original value and the normalized candidate; do not silently rewrite it.

For hierarchical codes, validate both format and membership. A regular expression can check shape, but only a reference list can establish that a code is actually assigned.

### Numeric ranges and units

Check bounds only after confirming the field’s units and interpretation:

```python
population = pd.to_numeric(gdf["population"], errors="coerce")

invalid_population = (
    population.isna()
    | (population < 0)
)
```

If coercion is used for diagnosis, separately report non-null original values that failed parsing. Do not treat failed parsing as ordinary missing data.

Use tolerances for measured or rounded quantities. State whether the comparison is absolute, relative, or both. Avoid arbitrary tolerances that obscure meaningful differences.

### Dates and intervals

Parse dates with an explicit expected format or format policy. Report unparseable non-null values separately from nulls. Check relationships such as `end_date >= start_date`, and consider timezone, inclusive boundaries, and whether open-ended dates are allowed.

### Cross-field and conditional rules

Examples include:

- A field is required only when another field has a particular code.
- A date interval must be valid when a record is active.
- A “not applicable” code is permitted only for certain feature types.
- A total should equal the sum of component fields within a declared tolerance.

Express these rules directly and test boundary cases. A cross-field rule should state how nulls affect the result; comparisons involving null values can otherwise produce unintended outcomes.

### Duplicates and near-duplicates

Exact duplicate rows and duplicate identifiers are different checks. Geographic near-duplicates require a defined spatial tolerance and relevant attributes. Do not merge or remove suspected duplicates during validation.

## Geographic and geometry validation methods

### CRS and coordinate plausibility

- Confirm that the CRS is present and correct before interpreting coordinates.
- Distinguish assigning a CRS from reprojecting:
  - `set_crs(...)` declares what existing coordinates mean; it does not change coordinates.
  - `to_crs(...)` transforms coordinates to another CRS.
- Check coordinate ranges only in the CRS in which those ranges are meaningful.
- Do not assume that longitude/latitude ordering, axis order, or a particular EPSG code from coordinate magnitude alone proves the CRS.

A bounding-box check can flag implausible coordinates but is not proof of correctness. A point in a valid longitude/latitude range may still be in the wrong country, swapped, or incorrectly georeferenced.

### Geometry presence, type, and validity

Check for:

- Missing or empty geometries.
- Unexpected geometry types or mixed geometry collections.
- Invalid polygon geometry.
- Duplicate or collapsed geometries where relevant to the dataset.
- Coordinates outside an expected area.

With Shapely 2.x and GeoPandas:

```python
geom = gdf.geometry
missing_geom = geom.isna()
empty_geom = geom.is_empty
invalid_geom = geom.notna() & ~geom.is_valid
```

Geometry validity does not establish that a feature is geographically correct. Conversely, an invalid geometry may still carry valid attributes. Report geometry issues separately from attribute-rule failures.

Do not automatically call `make_valid()` or otherwise repair geometry as part of validation. Repair may change geometry type, boundaries, area, or spatial relationships. If repair is requested, preserve the original and compare the result.

### Spatial membership and joins

Use spatial relationships when attributes are constrained by geographic features—for example, a point’s declared district must match the district polygon containing it.

Before a spatial join:

1. Confirm both datasets use compatible CRSs; reproject one explicitly if needed.
2. Inspect invalid or overlapping reference geometries.
3. Choose the intended predicate (`within`, `intersects`, `covers`, etc.).
4. Define how boundary points, gaps, overlaps, and multiple matches should be handled.
5. Check unmatched and multiply matched features rather than assuming a one-to-one match.

For point-in-polygon validation, a boundary point may fail `within` but satisfy `intersects` or `covered_by`, depending on the installed GeoPandas/Shapely versions and predicate support. Choose the predicate to match the data specification and verify it with boundary examples.

Example pattern:

```python
# Both layers must have valid, compatible CRS values.
points = points.to_crs(polygons.crs)

joined = gpd.sjoin(
    points[["feature_id", "declared_district", "geometry"]],
    polygons[["district_code", "geometry"]],
    how="left",
    predicate="intersects",
)

match_counts = joined.groupby("feature_id")["district_code"].count()
```

Interpret the result carefully: `intersects` can produce multiple matches where polygons overlap or a point lies on a shared boundary. Check match counts and compare the joined code to the declared attribute. Do not use `drop_duplicates()` to hide ambiguous matches.

For many features, GeoPandas spatial joins use spatial indexing where available. Confirm library versions and predicate support in the execution environment.

### Geometry-derived attributes

A stored area, length, centroid, or count may be checked against geometry, but only if the derivation is defined.

- Reproject to a suitable projected CRS before calculating planar area or length.
- For broad regions, polar areas, or high-accuracy measurement, use an appropriate geodesic method or an equal-area projection.
- Record units, method, and tolerance.
- Consider whether the stored attribute was calculated from the current geometry version.

Example:

```python
# Use a suitable projected CRS selected for the region and purpose.
projected = gdf.to_crs("EPSG:XXXX")  # Replace with an appropriate CRS.
area_calc = projected.geometry.area
```

`EPSG:XXXX` is a placeholder, not a usable CRS. Select the CRS based on geography and measurement requirements. GeoPandas geometry area in a geographic CRS is in angular units and is generally not a valid area measurement.

### Spatial topology and coverage

Where the specification requires it, check:

- Polygon overlaps or gaps.
- Shared boundaries and slivers.
- Line connectivity or network degree.
- Point counts within polygons.
- Coverage of an expected boundary.

These checks need explicit tolerances and rules. Small gaps or overlaps may arise from digitizing, precision, or source differences. Do not classify them as errors without a stated tolerance and suitable reference geometry.

## A simple findings pattern

Use a consistent representation for findings. This example keeps validation results separate from source data:

```python
findings = []

def add_findings(mask, rule_id, severity, field, message):
    """Append one finding for every row selected by a boolean mask."""
    for idx in gdf.index[mask.fillna(False)]:
        findings.append({
            "feature_id": gdf.at[idx, "feature_id"]
                if "feature_id" in gdf.columns else idx,
            "rule_id": rule_id,
            "severity": severity,
            "field": field,
            "message": message,
        })

add_findings(
    gdf["feature_id"].isna(),
    "ID_REQUIRED",
    "error",
    "feature_id",
    "Feature identifier is missing",
)

allowed = {"active", "inactive", "pending"}
add_findings(
    ~gdf["status"].isin(allowed),
    "STATUS_DOMAIN",
    "error",
    "status",
    "Value is not in the allowed status domain",
)
```

For production use:

- Handle missing columns before evaluating rules.
- Include observed values in a safe, readable form.
- Avoid storing sensitive data unnecessarily.
- Ensure masks align with the source index.
- Define how null results are interpreted.
- Add rule metadata and run metadata to the report.

A validation summary can be built from a DataFrame:

```python
findings_df = pd.DataFrame(findings)

if findings_df.empty:
    summary = {"errors": 0, "warnings": 0}
else:
    summary = findings_df["severity"].value_counts().to_dict()
```

## Implementation guidance

### Organization

Separate rule configuration from execution. A maintainable validator usually has:

1. **Input inspection** — file, layer, fields, CRS, counts.
2. **Rule definitions** — declared schema, domains, constraints, tolerances.
3. **Rule functions** — small checks that return findings.
4. **Reporting** — summary, findings table, optional diagnostic layer.
5. **Verification tests** — known-good and deliberately faulty examples.

Use stable rule identifiers such as `FIELD_REQUIRED`, `DOMAIN_STATUS`, and `POINT_DISTRICT_MATCH`. This makes reports comparable across runs.

### Performance

- Vectorize pandas and GeoPandas checks rather than iterating over rows where practical.
- Use spatial indexes and spatial joins for large spatial comparisons.
- Limit expensive geometry operations to relevant subsets.
- Avoid repeatedly reprojecting the same layer.
- For very large datasets, process in chunks only if rules do not require global comparisons, or explicitly maintain cross-chunk state for uniqueness and related checks.

### Version and environment considerations

GeoPandas, Shapely, pyproj, GDAL, and pandas behavior can vary by version. Record versions for reproducibility. In particular:

- Spatial-join predicates depend on the installed spatial stack.
- Geometry repair and precision operations can alter output types or coordinates.
- CRS transformations depend on available transformation grids and PROJ configuration.

If an operation is unavailable, report that the check was skipped or blocked; do not silently substitute a different method.

## Common errors and how to avoid them

| Error | Why it matters | Prevention |
|---|---|---|
| Assuming a missing CRS is WGS 84 | Produces misleading locations and measurements | Obtain CRS from authoritative metadata |
| Using `set_crs` to transform coordinates | Labels coordinates incorrectly | Use `to_crs` for coordinate transformation |
| Calculating area or length in longitude/latitude | Results are in angular units, not suitable planar measurements | Use an appropriate projected or geodesic method |
| Treating all null-like strings as missing | May reject valid codes or identifiers | Define missing-value policy per field |
| Converting identifiers to numbers | Can remove leading zeros or alter large IDs | Preserve identifier strings |
| Using range checks without units | A plausible number may still be in the wrong units | Declare units and allowed bounds |
| Using `within` without considering boundaries | Valid boundary points may be reported as unmatched | Choose and test the required predicate |
| Ignoring multiple spatial matches | Overlap or boundary cases can produce ambiguous results | Inspect match counts and reference geometry |
| Silently fixing invalid geometries | May change spatial meaning or derived attributes | Report first; repair only as a documented transformation |
| Treating every anomaly as an error | Can turn uncertain assumptions into false failures | Use warnings and document uncertainty |
| Dropping rows to make validation pass | Hides data-quality problems | Preserve input and report all affected features |
| Relying only on total error counts | Does not show whether findings are correct or concentrated | Inspect samples and rule-level summaries |

## Verifying correctness

A validator is only useful if both its rules and its implementation are tested.

### Test the rules

Create small fixtures that include:

- A valid record.
- One violation per rule.
- Null and blank cases.
- Boundary values for numeric and date ranges.
- Duplicate and composite-key cases.
- Points inside, outside, and exactly on polygon boundaries.
- Overlapping or invalid reference geometries where relevant.
- Empty, missing, and invalid geometries.

For each fixture, specify the expected finding. Include cases that should **not** produce findings to guard against overbroad checks.

### Test the results

Verify that:

- Every finding refers to an input feature or a documented dataset-level rule.
- The reported field, value, severity, and message match the rule.
- Findings are not duplicated unintentionally.
- Counts reconcile with the findings table.
- The source dataset remains unchanged.
- Spatial operations use the intended CRS, predicate, and reference layer version.
- Area, length, and distance calculations use the intended units and tolerance.
- Rerunning with the same inputs and environment produces the same results, except for intentionally variable metadata such as timestamps.

### Review spatial findings visually where useful

For spatial mismatches, inspect a map of the affected features and relevant reference boundaries. Visual review is supplementary: it can reveal CRS, boundary, and data-version issues, but it does not replace machine-checkable criteria or documented tolerances.

## Assumptions and limitations

- A validation rule is only as authoritative as its specification and reference data.
- Attribute agreement with a spatial layer does not prove either source is correct.
- Coordinate bounds are screening checks, not definitive geolocation tests.
- Geometry validity does not prove positional accuracy or topology against another layer.
- Derived area and length values depend on projection, method, geometry version, and tolerance.
- Automated checks can identify candidates for review but cannot resolve ambiguous domain semantics without additional information.

When required information is missing, state the limitation, run only defensible checks, and label provisional checks as warnings rather than presenting them as authoritative errors.