# Geographic Attribute Validation with Python GIS

## Purpose

Use this skill to design, implement, review, and verify repeatable validation of geographic datasets and their attributes. It applies to vector data handled with Python, especially GeoPandas and pandas, and includes checks whose meaning depends on geometry, coordinate reference systems (CRSs), or spatial relationships.

The goal is to **detect, document, and explain** data-quality problems. Do not silently change source data during validation. Keep validation separate from correction.

## When to use this skill

Apply these practices when:

- accepting or publishing a spatial dataset;
- checking data against a schema, specification, or agency data dictionary;
- validating codes, ranges, dates, identifiers, or relationships between fields;
- checking whether attributes agree with locations or spatially joined reference data;
- verifying values derived from geometry, such as area or length;
- comparing datasets before and after transformation, import, or update.

Clarify the intended rules and their authority before validating. A value that looks unusual is not necessarily invalid unless a documented rule defines it as such.

## Core concepts

### Validation rules

A validation rule states:

1. **What is checked** — a field, feature, relationship, or dataset property.
2. **The condition for passing** — for example, a value must belong to a domain.
3. **The scope** — all records, a subset, or a particular feature type.
4. **Severity** — error, warning, or informational finding.
5. **The response** — report, reject, investigate, or correct in a separate workflow.

Use stable rule identifiers such as `ATTR_REQUIRED`, `POP_RANGE`, or `ADMIN_CODE_MATCH`. Stable identifiers make reports comparable across runs.

### Common validation categories

- **Schema:** required columns, expected names, data types, and geometry type.
- **Completeness:** required values are not null or blank.
- **Domain:** values belong to an approved list or code set.
- **Range:** numeric or date values lie within defined bounds.
- **Format:** values match an agreed representation, such as an identifier pattern.
- **Uniqueness:** one or more fields uniquely identify records.
- **Cross-field logic:** fields agree with each other, such as start date preceding end date.
- **Temporal logic:** dates are parseable and lie within appropriate periods.
- **Geographic consistency:** attributes agree with location or with a spatial reference layer.
- **Geometry-derived attributes:** stored area or length agrees with a documented calculation and tolerance.

### Findings are not fixes

A validation report should identify failures, the rule that failed, and enough context to investigate. Do not automatically trim, recode, fill, reproject, or otherwise repair data unless the user explicitly requests a correction workflow. If corrections are made, preserve the original values and record the transformation.

## Recommended workflow

1. **Understand the specification.** Obtain the authoritative schema, domains, units, date conventions, identifier rules, and spatial interpretation.
2. **Inspect the input.** Confirm layer, row count, columns, geometry type, CRS, missing-value conventions, and any known preprocessing.
3. **Preserve the source.** Work on a copy or read-only input. Record the input file, layer, timestamp, software versions, and relevant parameters.
4. **Validate the schema first.** Missing columns can make later checks invalid or misleading.
5. **Run attribute checks.** Check completeness, data types, domains, ranges, uniqueness, formats, and cross-field rules.
6. **Run geographic checks only when their assumptions are met.** Confirm usable geometries, compatible CRSs, appropriate spatial predicates, and units.
7. **Produce a machine-readable issue table and a summary.** Keep findings separate from the input data.
8. **Verify the validator itself.** Test it with known pass and fail cases, and review representative findings.
9. **Correct only in a distinct, documented step.** Re-run validation on the output and compare results.

## Implementation guidance

### Prepare the data carefully

A typical setup is:

```python
import geopandas as gpd
import pandas as pd

gdf = gpd.read_file("input.gpkg", layer="features")
```

Before validating, inspect:

```python
print(gdf.shape)
print(gdf.columns.tolist())
print(gdf.dtypes)
print(gdf.crs)
print(gdf.geometry.geom_type.value_counts(dropna=False))
```

Do not assume that a column name, data type, CRS, or geometry type is correct because a file loaded successfully.

Important distinctions:

- `set_crs(...)` assigns CRS metadata; it does **not** transform coordinates.
- `to_crs(...)` transforms coordinates to another CRS.
- A geographic CRS commonly uses angular units. Do not treat its coordinates as metres or calculate planar area or length as if they were metric.
- Confirm that a projected CRS is suitable for the area of interest before using it for measurement.
- `NaN`, `None`, `pd.NA`, empty strings, and whitespace-only strings may represent different conditions. Define which ones count as missing.
- Do not coerce a field to a new type before recording whether the original values were parseable.

### A reusable issue-collection pattern

The following pattern reports failures without modifying the input. It uses row position as an internal key so duplicate DataFrame indexes do not make findings ambiguous.

```python
import numpy as np
import pandas as pd

def validate_attributes(gdf, id_field=None):
    """
    Return an issue DataFrame. Each issue represents one failed rule on one row.

    The input GeoDataFrame is not modified.
    """
    issues = []
    data = gdf

    def emit(mask, rule_id, field=None, message="Validation failed"):
        # Convert to a positional boolean array. Treat missing mask values as False.
        mask = pd.Series(mask, index=data.index).fillna(False).to_numpy(dtype=bool)

        for pos in np.flatnonzero(mask):
            row = data.iloc[pos]
            feature_id = row.get(id_field) if id_field and id_field in data.columns else None
            value = row.get(field) if field and field in data.columns else None
            issues.append({
                "row_position": int(pos),
                "feature_id": feature_id,
                "rule_id": rule_id,
                "field": field,
                "value": repr(value),
                "message": message,
            })

    # Schema check: skip field-level checks for absent fields.
    required = ["asset_id", "status", "population"]
    missing_columns = [col for col in required if col not in data.columns]
    for col in missing_columns:
        issues.append({
            "row_position": None,
            "feature_id": None,
            "rule_id": "SCHEMA_REQUIRED_COLUMN",
            "field": col,
            "value": None,
            "message": f"Required column is missing: {col}",
        })

    if "asset_id" in data.columns:
        blank_id = data["asset_id"].isna() | data["asset_id"].astype("string").str.strip().eq("")
        emit(blank_id, "ATTR_REQUIRED", "asset_id", "Identifier is null or blank")

        # Report every member of a duplicate group.
        duplicate_id = data["asset_id"].duplicated(keep=False) & data["asset_id"].notna()
        emit(duplicate_id, "ATTR_UNIQUE", "asset_id", "Identifier is not unique")

    if "status" in data.columns:
        allowed_status = {"active", "inactive", "planned"}
        invalid_status = data["status"].notna() & ~data["status"].isin(allowed_status)
        emit(invalid_status, "ATTR_DOMAIN", "status", "Value is outside the approved domain")

    if "population" in data.columns:
        raw = data["population"]
        parsed = pd.to_numeric(raw, errors="coerce")

        unparseable = raw.notna() & parsed.isna()
        emit(unparseable, "ATTR_NUMERIC", "population", "Value cannot be parsed as numeric")

        # Apply range checks only to successfully parsed values.
        out_of_range = parsed.notna() & ((parsed < 0) | (parsed > 10_000_000))
        emit(out_of_range, "ATTR_RANGE", "population", "Value is outside the permitted range")

    if {"start_date", "end_date"}.issubset(data.columns):
        start = pd.to_datetime(data["start_date"], errors="coerce")
        end = pd.to_datetime(data["end_date"], errors="coerce")
        both_parsed = start.notna() & end.notna()
        bad_order = both_parsed & (start > end)
        emit(bad_order, "DATE_ORDER", "end_date", "End date precedes start date")

    return pd.DataFrame(
        issues,
        columns=[
            "row_position", "feature_id", "rule_id",
            "field", "value", "message"
        ],
    )
```

Example:

```python
issues = validate_attributes(gdf, id_field="asset_id")

print(issues["rule_id"].value_counts())
print(f"{len(issues)} finding(s)")
```

Adapt the example rules to the actual specification. The sample domain and range are illustrative, not defaults.

### Implementing common checks

#### Required values

Use `isna()` for nulls. If blanks are also forbidden, test strings after trimming for the purpose of the check. Report the original value; do not silently replace it.

#### Domains and code lists

Compare values against an authoritative, versioned code list. Determine whether case, whitespace, aliases, and retired codes are valid. Do not normalize values during validation unless normalization is itself the specified rule.

#### Numeric fields

Use `pd.to_numeric(..., errors="coerce")` to identify values that cannot be parsed. Separate parseability failures from range failures. Define whether bounds are inclusive and what units apply.

#### Dates

Use `pd.to_datetime(..., errors="coerce")` to detect unparseable values. Specify expected formats, time zones, date-only versus timestamp semantics, allowed date windows, and whether missing dates are permitted. Avoid comparing dates that failed parsing.

#### Uniqueness

Use `duplicated(keep=False)` to report every row in a duplicate group. Define the uniqueness key explicitly: an identifier may be unique alone or only in combination with another field.

#### Cross-field rules

Express logic as explicit boolean masks and document its meaning. For example:

```python
bad_interval = (
    gdf["start_date"].notna()
    & gdf["end_date"].notna()
    & (gdf["start_date"] > gdf["end_date"])
)
```

Parse or normalize values for comparison only after preserving enough information to report the original values. Define the expected behavior when one or both inputs are missing.

## Geographic attribute checks

### Spatial joins and location-to-attribute consistency

Use spatial joins when an attribute is expected to agree with a reference geography, such as a point’s district code matching the polygon it falls in.

Before checking:

- confirm both layers have a defined CRS;
- reproject one layer with `to_crs()` so both use the same CRS;
- check relevant geometries for missing or invalid values;
- decide how boundaries are handled;
- define what to do when a feature matches zero or multiple reference polygons.

Predicate semantics matter:

- `within` generally excludes a point lying exactly on a polygon boundary;
- `intersects` may match a boundary point to more than one polygon;
- other predicates have their own semantics.

Do not choose a predicate merely because it produces a convenient result. The boundary policy must come from the data specification or business rule. For a spatial join, validate unmatched features and ambiguous multiple matches separately from code mismatches. Resolve ambiguity according to an explicit policy, not by arbitrarily keeping the first match.

### Geometry-derived attributes

For a stored area or length:

1. Confirm the geometry type and geometry validity.
2. Select an appropriate measurement CRS and units.
3. Calculate the value using a documented method.
4. Compare stored and calculated values using a specified tolerance.
5. Report the difference and units.

Do not expect exact floating-point equality. Define absolute, relative, or combined tolerance based on the measurement method and data precision. Do not invent a tolerance simply to make a dataset pass.

Invalid or empty geometries can make measurements unreliable; report those conditions before interpreting derived-attribute discrepancies.

### Geographic constraints

Some rules depend on location but are not simple joins, such as a feature being inside an allowed region or within a distance of infrastructure. Document the CRS, spatial predicate, distance units, and handling of boundaries. For distance checks, use a suitable projected CRS or an explicitly geodesic method; planar distances in angular coordinates are not metres.

## Assumptions to make explicit

A validation result is meaningful only relative to its assumptions. Record or confirm:

- authoritative source and version for each schema or domain;
- whether identifiers are case-sensitive and whether leading zeros matter;
- null, blank, sentinel, and “unknown” conventions;
- field units and allowed precision;
- date format, time zone, and valid time period;
- expected uniqueness scope;
- CRS and measurement method;
- boundary and multiple-match policy for spatial checks;
- tolerances and their rationale;
- intended treatment of warnings versus errors.

If an assumption is unknown, report it as an unresolved requirement rather than silently selecting a rule.

## Common errors and how to avoid them

- **Treating a successful file read as proof of validity.** Inspect schema, CRS, geometry type, and values explicitly.
- **Using `set_crs()` to reproject coordinates.** Use `to_crs()` for coordinate transformation; only assign CRS metadata when it is known to be missing or incorrect and the coordinate values already use that CRS.
- **Measuring area or distance in degrees.** Use a suitable projected CRS or a documented geodesic method.
- **Applying rules to columns that are absent.** Check schema first and skip dependent checks while reporting the missing column.
- **Conflating missing and unparseable values.** Report nulls and parse failures as distinct conditions.
- **Silently coercing or cleaning values.** Preserve originals and report what failed.
- **Using undocumented bounds or code lists.** Obtain thresholds and domains from an authoritative source.
- **Assuming a spatial join is one-to-one.** Check unmatched and multiply matched features; boundary conditions can create multiple matches.
- **Using exact floating-point equality for measurements.** Use a documented tolerance.
- **Relying on DataFrame index as a unique feature identifier.** Index values may repeat or change; retain a stable source identifier and a positional fallback.
- **Treating all findings as equally serious.** Assign severity based on the specification and intended use.

## Expected outcomes

A validation run should produce:

- an issue table with one row per failed rule per affected feature, plus dataset-level findings where appropriate;
- stable rule identifiers, field names, feature identifiers, original values, and clear messages;
- counts by rule and severity;
- a record of the input, validator version, rule configuration, CRS assumptions, and run time;
- a clear distinction between errors, warnings, and unresolved assumptions.

A dataset with no reported issues has passed only the checks that were actually run. State the scope of the validation; do not claim general correctness from a limited rule set.

## Verifying correctness

Verify both the data and the validator.

### Check the report

- Confirm the input row count and identifier field used.
- Review issue counts by rule.
- Inspect representative failures and confirm each truly violates the stated rule.
- Check for unexpected zero findings, especially for rules expected to catch known problems.
- Confirm that missing columns or invalid prerequisites were reported rather than silently skipped.
- Confirm that a feature with multiple failures produces separate, interpretable findings.

### Test the implementation

Create small test datasets containing known cases:

- valid values that should pass;
- null and blank required values;
- invalid domain values;
- numeric values at, below, and above each boundary;
- unparseable numeric and date values;
- duplicate identifiers;
- cross-field violations;
- spatially unmatched, boundary, and multiply matched features;
- missing, empty, and invalid geometries where relevant.

Assert expected rule identifiers and row positions. Include boundary values to confirm inclusive versus exclusive logic. Test duplicated DataFrame indexes to verify that findings still identify the correct rows.

### Check reproducibility

Run the validator twice on the same unchanged input and configuration. Results should match. Record dependency versions and rule configuration when results need to be auditable. If data or rules change, make that visible in the validation record.

## Practical reporting

For a compact summary:

```python
if issues.empty:
    print("No findings for the configured validation rules.")
else:
    print(issues.groupby("rule_id", dropna=False).size().sort_values(ascending=False))
```

For export, use a tabular format such as CSV or Parquet. If issue values or messages can contain sensitive information, apply appropriate access controls. Keep the issue report linked to the source dataset and rule configuration so findings can be reproduced and investigated.