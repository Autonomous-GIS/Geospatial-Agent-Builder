# Python GIS attribute validation

## Purpose and scope

Use this capability to check whether attributes in a geographic layer are present, structurally usable, and consistent with **declared** schema, domain, and relationship rules. The objective is reliable findings with traceable feature-level evidence—not to make every dataset follow one universal schema.

Attribute validation includes schema/required-field checks, missingness, type/parseability, allowed categories, numeric/date ranges, unique or composite keys, cross-field constraints, and carefully justified checks against spatial context. It does **not**, by itself, establish that an attribute is true on the ground, that a classification is correct, or that geometry/topology/positional accuracy is valid. Those require suitable reference evidence or separate geometry/quality procedures. Treat statistical anomalies as review leads, not proven errors.

Assume a vector layer is read with GeoPandas and attributes are analyzed using pandas. Inputs may be GeoPackage, Shapefile, GeoJSON, database, or other OGR-supported vector sources. No fields, authoritative code lists, tolerances, identifier, CRS, or business rules are assumed. Ask for missing rules when they change the validation claim; otherwise report the checks that are supported and label remaining uncertainty.

## Geographic entity and process determine the attribute contract

**An attribute is valid for GIScience only if it describes the intended real-world geographic entity at the relevant place and time.** A numerical range or category code can be syntactically valid yet attached to the wrong census unit, road segment, land-cover patch or monitoring site.

First specify whether each record represents a stable administrative geography, observed environmental feature, service location or modeled spatial support. Establish authoritative source/version, measurement unit, reference period, boundary vintage and population/feature domain before constructing field rules. A county code can be valid but refer to a former boundary; a reported hospital capacity might belong to a campus rather than an individual building; class labels might describe land use rather than land cover.

Derive spatial-context checks from the relevant geographic relation. Polygon containment is appropriate only where real membership is defined that way; a site may serve a district outside its coordinate polygon, and imprecise points near boundaries can have genuinely ambiguous assignments. Preserve legitimate many-to-many relations, valid zeros, suppression flags and uncertain source records. Interpret outliers using the physical or social process and sampling design rather than automatically clipping extreme values.

**Decision record:** geographic ontology, source and period, field meaning/units, intended use and allowable geographic relations, mandatory constraints versus plausibility warnings, authoritative evidence and unresolved contradictions. Separate structural validity from actual thematic or positional accuracy.

## Set the validation contract first

Before checking values, record:

- Dataset path/URI, layer/table name, source version/date, read engine and relevant software versions; preserve source and do not overwrite it.
- Expected fields, meaning, storage/semantic type, nullability, units, valid codes/ranges, key scope, and rule provenance (data dictionary, specification, steward, or explicit task instruction).
- Whether field names/codes may be normalized (case, whitespace, Unicode, leading zeros), and whether comparison is exact or normalized. Never normalize silently.
- Feature identifier and its stability. A DataFrame index or OGR feature ID is useful for locating a record but is not automatically a durable business key.
- Which outcomes are errors (contract violation), warnings (suspicious or ambiguous), and informational profile results. A missing authoritative rule is not a data error.

Keep independent concepts apart: completeness (presence), logical consistency (declared structure/relations), and thematic correctness (agreement with an accepted reference) require different evidence. A successful domain-membership test proves only that a value is in the declared list.

## Read and preserve the evidence

```python
import geopandas as gpd

# Specify layer when a container has multiple layers; record the engine/version.
gdf = gpd.read_file("source.gpkg", layer="assets")
print(gdf.shape, gdf.columns.tolist(), gdf.crs)
```

For large sources, load only the required attribute fields plus an identifier/geometry needed for spatial checks, when supported by the chosen engine. GeoPandas documents `columns=` for field filtering; availability depends on the Fiona/pyogrio version. Some formats store a feature ID not returned as a normal attribute by default; check the format/engine behavior and deliberately retain an identifier if needed. Do not equate a generated row number with a stable key. Verify layer name, row count, fields, CRS, and read warnings before interpreting checks.

Keep an immutable source copy or work from a copy. Do not call `fillna`, `drop_duplicates`, `astype`, string trimming, or other repair operations on the only evidence. Preserve raw values in findings; use temporary parsed/normalized series for checks and record the transformation. Use `isna()` / `notna()` rather than equality comparisons to identify missing values: pandas nullable `NA` propagates in comparisons and cannot safely be used as a Boolean. Empty strings, whitespace strings, sentinel codes (`-999`, `0`, `Unknown`) are not inherently missing; classify them only from metadata or an agreed rule. For identifiers, retain text and leading zeros. Nullable integer dtypes can avoid forcing missing integers through floating point, where large IDs may lose precision; inspect the actual reader/dtype rather than blindly casting.

## Choose checks that follow the contract

### Schema and missingness

- Required field absent: report a schema error and stop checks that depend on it (do not turn it into a misleading all-null result).
- Check field names exactly before considering any approved aliases; duplicate/case-colliding names can be format-dependent.
- Count nulls and, separately, agreed blank/sentinel representations. Compare to field-specific nullability. A null in an optional field is not an error.
- Report both counts and denominator/percentage; zero-row inputs need an explicit `not applicable` result, not division by zero.

### Types and parseability

Compare actual stored types with declared expectations and distinguish (a) stored type mismatch, (b) value cannot be parsed under intended interpretation, and (c) valid parse but domain violation. `pd.to_numeric(..., errors="coerce")` is useful on a temporary copy only if newly introduced missing values are tracked as parse failures; coercion without tracking masks bad strings. Do not use numeric coercion for codes, account numbers, ZIP/postal codes, or identifiers. For integer measures verify integrality as well as parseability; casting floats to integer can truncate. For dates, parse under explicit format/time-zone and invalid-date policy; do not infer an ambiguous day/month interpretation. Confirm source driver and pandas behavior on representative raw values.

### Domains, ranges, and units

Use an authoritative allowed-value set for categorical attributes, accounting explicitly for null and documented aliases. Check numeric minima/maxima only when the range is specified for the relevant units, population, and time period. Include endpoints according to the rule (`<` vs `<=`) and check units and sentinels before treating outliers as invalid. A value outside a plausible statistical envelope is a warning for inspection unless a specification makes it a hard bound. Do not invent global thresholds or treat observed min/max as the valid range.

### Uniqueness and relationships

Check a key only when its uniqueness scope is specified (whole layer, partition, time slice, etc.). Detect duplicates across every row with `duplicated(subset=..., keep=False)`; checking only a single primary key may miss valid composite-key logic. Treat null key components according to the contract, and report missingness separately. Duplicate values are not necessarily duplicate features and do not justify deleting a row. Use a domain/reference table for code-to-label or foreign-key checks; verify join cardinality and unmatched rows before accepting the result.

### Cross-field and spatial-context rules

Encode only documented relationships: e.g., `end_date >= start_date`, status-dependent required fields, or totals constrained by component definitions. Make null behavior explicit; skip, fail, or report indeterminate cases intentionally. Separate a failed rule from a case that cannot be evaluated.

Spatially contextual attribute check (e.g., polygon region code agrees with the authoritative region containing a point) is useful only if both layers have known compatible CRS, date/vintage, boundary definition, and trustworthy attribute/reference values. Reproject with `to_crs()` only when the CRS is defined; assigning a CRS with `set_crs()` labels coordinates and does not transform them. Select spatial predicate for the rule. Boundary points may match zero or multiple polygons; do not force a single answer without an agreed tie-break rule. GeoPandas spatial operations are planar; it does not account for a third dimension. Keep unmatched, multiply matched, and contradictory assignments distinct. Spatial agreement is a consistency check, not proof of positional or thematic accuracy.

## Implementation pattern

A small validator should return structured findings, not merely print a pass/fail message. Each finding should include at least: `rule_id`, `severity`, field(s), feature locator (stable key if available and source row/index as fallback), raw offending value(s), concise reason, and whether it is an error, warning, or unevaluable. Keep a separate rule registry with expected condition, provenance, scope, null behavior, and version. Return a run summary with source/layer, row count, checked/unevaluable counts, findings by rule and severity, and execution metadata.

A minimal implementation pattern using pandas/GeoPandas attributes:

```python
import pandas as pd

def validate_attributes(frame, schema):
    """schema: {field: {required: bool, nullable: bool,
                         allowed: iterable|None, minimum: number|None,
                         maximum: number|None, unique: bool}}
    Checks value-level rules without mutating frame. Numeric fields are
    temporarily parsed; callers still need to validate stored dtype separately.
    Returns list of row-level finding dicts. Row positions are fallback locators.
    """
    findings = []
    n = len(frame)

    def emit(rule, field, pos, value, message):
        findings.append({"rule_id": rule, "field": field,
                         "row_position": pos,
                         "index_label": frame.index[pos],
                         "value": value, "message": message})

    for field, spec in schema.items():
        if field not in frame.columns:
            if spec.get("required", True):
                findings.append({"rule_id": "FIELD_MISSING", "field": field,
                                 "row_position": None, "index_label": None,
                                 "value": None, "message": "required field absent"})
            continue
        raw = frame[field]
        missing = raw.isna()
        if not spec.get("nullable", True):
            for pos in range(n):
                if bool(missing.iloc[pos]):
                    emit("NOT_NULL", field, pos, None, "null not allowed")

        allowed = spec.get("allowed")
        if allowed is not None:
            bad = raw.notna() & ~raw.isin(allowed)
            for pos in range(n):
                if bool(bad.iloc[pos]):
                    emit("DOMAIN", field, pos, raw.iloc[pos], "value not in allowed set")

        if "minimum" in spec or "maximum" in spec:
            parsed = pd.to_numeric(raw, errors="coerce")
            parse_bad = raw.notna() & parsed.isna()
            for pos in range(n):
                if bool(parse_bad.iloc[pos]):
                    emit("NOT_NUMERIC", field, pos, raw.iloc[pos], "cannot parse as numeric")
            numeric = parsed.notna()
            if "minimum" in spec:
                bad = numeric & (parsed < spec["minimum"])
                for pos in range(n):
                    if bool(bad.iloc[pos]):
                        emit("BELOW_MIN", field, pos, raw.iloc[pos],
                             f"below {spec['minimum']}")
            if "maximum" in spec:
                bad = numeric & (parsed > spec["maximum"])
                for pos in range(n):
                    if bool(bad.iloc[pos]):
                        emit("ABOVE_MAX", field, pos, raw.iloc[pos],
                             f"above {spec['maximum']}")

        if spec.get("unique", False):
            # Nulls are handled by nullability separately; do not flag null groups.
            dup = raw.notna() & raw.duplicated(keep=False)
            for pos in range(n):
                if bool(dup.iloc[pos]):
                    emit("NOT_UNIQUE", field, pos, raw.iloc[pos], "duplicate non-null value")
    return findings
```

The same function is provided as the portable supporting module `attribute_validation.py` (import pandas; run `validate_attributes(frame, schema)`). Its `validate_records(records, schema)` wrapper is for small JSON-like tables and tests, not for full geospatial file I/O. It was exercised locally with self-authored cases for allowed/invalid categories, numeric bounds and parse failures, duplicates, nulls, missing required columns, an empty frame, repeated index labels, and source immutability; these tests are not independent reference answers.

This is an illustrative baseline, not a full schema engine: add composite keys, cross-field rules, storage dtype checks, date/time-zone policy, non-finite number policy, and approved normalization only when required. Numeric strings are accepted as parseable for range checks; if physical numeric storage is required, validate dtype separately. Do not put a potentially huge authoritative code list directly in code; load a versioned reference table and validate it too. For large data, push suitable checks to SQL/database constraints or stream partitions, but confirm identical null, collation, and type semantics. Avoid broad exception handling that converts an I/O or CRS failure into an empty result.

### Geographic contradiction tests

Examine a feature near a jurisdictional border, a historical administrative ID, a location with positional uncertainty and a genuine environmental extreme when these exist. Investigate whether attribute mismatches are caused by boundary vintage, source sampling, an authoritative service assignment or data error. Do not overwrite a value with that of the nearest polygon merely because a spatial join succeeds. Mark unverified geographic truth separately from verified schema consistency.

## Interpret, report, and verify

1. Make a compact profile first: row count, field names/dtypes, null counts, distinct counts for likely categorical/key fields, numeric/date summary, and representative raw examples. Profile is descriptive, not a rule.
2. Run the named checks and inspect samples plus full counts. Keep all flagged rows linked to the source; do not output only percentages.
3. Reconcile: row count equals source; each finding maps to an existing row and rule; per-rule counts equal issue-table counts; checks skipped for missing fields are visibly marked; no feature disappears through filtering or spatial joins.
4. Verify the validator with synthetic cases: valid values at bounds, just outside bounds, nulls and blank strings, `pd.NA`, unparseable values, large identifiers/leading zeros, duplicate groups including nulls, empty input, missing columns, and multiple spatial matches/boundary points where applicable. Assert that source values and geometry are unchanged.
5. Review apparent errors against the data dictionary/source authority and representative features (map or query only where relevant). Record adjudications and approved repairs separately, retaining before/after values and provenance. Rerun validation after changes and compare reports.

Expected output is an auditable set of passes, errors, warnings, and unevaluable checks with denominators and provenance. “No findings” means only that the implemented checks found no violations under the recorded rules—not that the attributes are complete, accurate, fit for purpose, or universally valid.

## References

- GeoPandas, *Reading and writing files*: https://geopandas.org/en/stable/docs/user_guide/io.html (field filtering and feature ID behavior; consult the version actually installed).
- pandas, *Working with missing data*: https://pandas.pydata.org/docs/user_guide/missing_data.html (`isna`/`notna` and nullable semantics).
- pandas, *Nullable integer data type*: https://pandas.pydata.org/pandas-docs/stable/user_guide/integer_na.html (missing integers and precision caveat).
- GeoPandas, `GeoDataFrame.sjoin` API: https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html (spatial join and planar-operation limitation).

## Decision rules and supporting evidence

### scope_separate_attribute_truth

When: A requested validation claim goes beyond checking field structure or consistency, especially if it asserts correctness against the real world or geometry quality.

Action: Determine which real geographic entity, measurement process, population and date each attribute describes before asserting a field rule. State precisely which declared attribute rules were checked; require reference evidence for thematic correctness and use separate geometry/topology/positional workflows for geometry claims.

Limits: No findings establish that values are true, complete, fit for use, or that geometry is valid. Spatial agreement only establishes consistency under chosen layers, CRS and predicate.

Check: Report accepted rules, reference data/vintage and unchecked claims; verify spatial checks distinguish unmatched/multiple matches and are not reported as truth.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### schema_missingness_reading

When: A validator checks missing values or interprets numeric identifier attributes that may contain nulls.

Action: Use pandas isna/notna instead of equality tests for missingness; preserve identifiers as text or nullable integer representations when appropriate and inspect source dtype rather than blindly casting.

Limits: Sentinel values and blank strings are not null unless the dataset contract says so; nullable integer types and driver conversion semantics vary by software/version.

Check: Test None, NaN, pd.NA, blank strings, sentinel codes, large integers and leading-zero IDs; compare raw values and source/read dtypes.

Sources: [Working with missing data — pandas 3.0.6 documentation](https://pandas.pydata.org/docs/user_guide/missing_data.html), [Nullable integer data type — pandas 3.0.6 documentation](https://pandas.pydata.org/pandas-docs/stable/user_guide/integer_na.html)

### schema_read_contract

When: A vector layer has more fields or records than needed for a validation run, or the feature locator depends on storage-level FID.

Action: Read only needed fields where supported and deliberately preserve a trustworthy locator; verify read behavior and declared schema before checking values.

Limits: Column filtering and fid_as_index depend on engine/version/format; storage FID is not necessarily a durable business key.

Check: Inspect row count, columns, CRS, dtypes and identifier uniqueness after read; compare against source metadata or an independent driver query.

Sources: [Reading and writing files — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/user_guide/io.html), [Reading and writing files — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/user_guide/io.html)

### rules_contract_based_classification

When: Choosing whether a value constitutes an attribute error, warning, or a valid value.

Action: Apply only field-/dataset-specific rules with an identified source and scope; distinguish required/null, domain, range, uniqueness, cross-field, and contextual checks, and classify unsupported anomalies as review warnings rather than proven violations.

Limits: Observed frequencies, extrema or statistical outliers do not establish valid domains; no universal threshold or truth claim is inferred.

Check: For every reported finding, link rule ID, provenance, field, raw value, feature locator and severity; test contract boundaries, null behavior, duplicate scope, and un-evaluable cases.

Sources: [Working with missing data — pandas 3.0.6 documentation](https://pandas.pydata.org/docs/user_guide/missing_data.html)

### spatial_rule_context

When: Checking an attribute against geographic context, such as whether a feature's region code agrees with its spatial location.

Action: Use explicit compatible CRS, authoritative reference layer/vintage and documented boundary semantics; inspect zero/multiple spatial matches and retain ambiguity rather than forcing assignments.

Limits: GeoPandas spatial predicates are planar; boundary, CRS, positional error and date mismatch may yield ambiguous or misleading results. Spatial join agreement is only consistency evidence.

Check: Test known interior, exterior, shared-boundary and multiply matched examples; verify CRS metadata and report unmatched/multiple candidates separately.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### implement_nondestructive_checks

When: A check requires type parsing, numeric range comparison, or categorical membership and could coerce/alter the source column.

Action: Operate on temporary parsed values, preserve the unmodified raw series, explicitly emit parse failures, and validate identifier storage separately from numeric measurements.

Limits: Coercion cannot establish that storage type matches schema; code intentionally offers basic checks only and does not implement dates, composite keys, database collation, or normalization.

Check: Run helper on pd.NA and invalid numeric strings, compare frame to pre-validation copy, and assert only parse failures/rule violations appear.

Sources: [Working with missing data — pandas 3.0.6 documentation](https://pandas.pydata.org/docs/user_guide/missing_data.html), [Nullable integer data type — pandas 3.0.6 documentation](https://pandas.pydata.org/pandas-docs/stable/user_guide/integer_na.html)

### report_findings_and_reconcile

When: Producing validation results for review, correction, or operational acceptance.

Action: Return traceable row-level findings and a run summary with rule/severity counts, denominators, source identity and skipped/unevaluable checks; preserve source and record any repair separately, then rerun.

Limits: A clean report applies only to enumerated checks under the recorded rules; feature indexes may be unstable, so include a stable source key where available.

Check: Reconcile findings to source rows and rule counts; verify row count, unchanged raw input, findings samples, and after-repair rerun.

Sources: [Reading and writing files — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://docs.geopandas.org/en/stable/docs/user_guide/io.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validation code helper covers field presence, nullability, categorical membership, numeric parse/ranges, and single-field uniqueness only; it is not a complete schema or GIS quality engine.
- No dataset-specific domains, field contracts, jurisdictional requirements, CRS or rules were supplied; future users must establish and cite them.
- Spatial-context guidance is conceptual; no spatial join helper was implemented or tested, and geometry/topology/positional accuracy are outside scope.
- All executable cases were builder-authored and self-authored; no independently supplied reference suite, external semantic review, or unseen-task evaluation is available.
- Correct behavior may vary by pandas, GeoPandas, GDAL/OGR and I/O engine versions; verify the actual environment and reader semantics.
