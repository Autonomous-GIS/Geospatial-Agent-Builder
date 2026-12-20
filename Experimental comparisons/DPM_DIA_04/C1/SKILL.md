# Geospatial Identifier Validation

## Purpose

Use this skill to validate identifiers in tabular and spatial datasets with Python. It covers identifiers such as administrative codes, postal codes, parcel or cadastral numbers, road and facility IDs, UUIDs, and IDs that link records to geospatial features.

The goal is to determine whether identifiers are:

1. **Present** when required.
2. **Well-formed** according to a documented format.
3. **Valid in context** according to an authoritative reference.
4. **Consistent** across records and tables.
5. **Spatially plausible** when a reliable geographic rule or reference is available.

Do not treat a value as valid merely because it looks plausible, or invalid merely because it differs from a familiar format. Establish the identifier’s authority, jurisdiction, scope, and relevant date first.

---

## Core principles

- **Preserve identifiers as strings.** Codes such as `"00123"` may lose meaning if read as integers. Do not convert identifiers to numeric types unless the authoritative specification explicitly defines them as numeric quantities.
- **Keep the original value.** Store normalized values in a separate column; never silently overwrite source identifiers.
- **Separate validation stages.** A string can pass a format check and still be unknown, obsolete, duplicated, or associated with the wrong geography.
- **Use authoritative, versioned references.** Record the source, version or effective date, jurisdiction, and key fields used.
- **Make rules explicit.** Do not invent a regex, padding rule, or correction rule when the identifier specification is unknown.
- **Report uncertainty.** Distinguish “invalid” from “not checked” or “could not be determined.”
- **Make checks reproducible.** Preserve validation rules, reference data provenance, software versions when relevant, and a summary of results.

---

## Validation layers

Apply only the layers relevant to the identifier and available evidence.

### 1. Presence and basic hygiene

Check for:

- Null, blank, or whitespace-only values.
- Unexpected leading or trailing whitespace.
- Non-string values caused by ingestion or type inference.
- Unexpected Unicode characters or invisible separators.
- Placeholder values such as `"N/A"`, `"UNKNOWN"`, or `"0"` when these are disallowed by the specification.

Do not assume every placeholder is invalid. Some systems use sentinel values; confirm the specification.

### 2. Syntax and format

Check the identifier against documented rules, such as:

- Length or allowed length range.
- Character set.
- Prefix, suffix, separators, or component structure.
- Check digit or checksum.
- Case sensitivity.
- Whether leading zeros are significant.
- Whether Unicode letters are allowed or only ASCII characters.

Use `re.fullmatch`, not a partial search, when the entire value must conform.

### 3. Semantic validity

Check whether the identifier exists and is valid in the relevant context using an authoritative reference table or service.

Context may include:

- Country, state, municipality, agency, or dataset.
- Identifier type and namespace.
- Effective date or version.
- Status, such as active, retired, or reserved.

A code can be syntactically valid but unknown or retired. Report these states separately.

### 4. Uniqueness and cardinality

Determine what uniqueness means for the dataset:

- A feature ID may need to be unique within one layer.
- A parcel number may be unique only within a municipality.
- An administrative code may identify one entity in a particular version but be reused across countries.
- A one-to-many relationship may be valid for historical records or multi-part geometries.

Check uniqueness at the correct scope, not automatically across the entire dataset.

### 5. Referential integrity

Check whether IDs in one table or layer match the appropriate key in another. Verify:

- The reference key is unique where a many-to-one relationship is expected.
- Join columns have compatible string representations.
- Missing joins are counted and reported.
- Duplicate reference keys are investigated rather than arbitrarily resolved.

### 6. Spatial consistency

Use spatial checks only when an explicit relationship or authoritative geography exists. Examples include checking whether:

- A point lies within the polygon named by its administrative code.
- A parcel identifier joins to a parcel geometry.
- A feature’s geometry is in the expected jurisdiction.

Confirm coordinate reference systems, geometry validity, boundary rules, and tolerances before interpreting a mismatch. Spatial plausibility does not prove that an identifier is correct.

---

## Recommended workflow

1. **Identify the identifier.** Record its name, type, namespace, issuing authority, scope, specification, and expected relationship to the dataset.
2. **Inspect source data before changing types.** Check how the file was read and whether leading zeros or formatting have already been lost.
3. **Preserve the raw value.** Create a separate normalized field only for documented, safe transformations.
4. **Run basic checks.** Check nulls, blanks, whitespace, type issues, and obvious placeholders.
5. **Run documented syntax checks.** Apply length, character, structure, and checksum rules as appropriate.
6. **Compare against authoritative references.** Use the correct jurisdiction and temporal version.
7. **Check uniqueness and joins.** Apply the correct key scope and cardinality.
8. **Run spatial checks if justified.** Reproject to a suitable CRS where necessary and document the predicate and tolerance.
9. **Produce an auditable report.** Include counts, examples, rule descriptions, reference provenance, and unresolved cases.
10. **Verify the implementation.** Test known valid and invalid examples, edge cases, and output counts before relying on results.

---

## Python implementation guidance

### Reading data without losing identifier information

For CSV data, specify identifier columns as strings:

```python
import pandas as pd

df = pd.read_csv(
    "records.csv",
    dtype={"admin_code": "string", "parcel_id": "string"},
    keep_default_na=True,
)
```

For formats where type inference may already have occurred, inspect the data and source schema. If an identifier has been read as an integer, leading zeros may already be lost; do not recreate them by padding unless the official specification proves the required width and the transformation is valid.

Avoid using floating-point values for identifiers. Values may be rounded, formatted in scientific notation, or otherwise corrupted.

### Preserve raw and normalized values

Normalization should be conservative and documented. Trimming whitespace is often useful, but changing case, removing punctuation, or padding values can alter meaning.

```python
df["admin_code_raw"] = df["admin_code"].astype("string")
df["admin_code_norm"] = df["admin_code_raw"].str.strip()
```

If normalization is not permitted by the specification, validate the raw value instead. Keep both columns when normalization is used.

### Missing and blank values

```python
raw = df["admin_code"].astype("string")
trimmed = raw.str.strip()

is_missing = raw.isna()
is_blank = raw.notna() & trimmed.eq("")
```

Do not use a truthiness check for identifiers: values such as `"0"` may be valid.

### Syntax checks

Use a documented pattern and match the complete string:

```python
import re

pattern = re.compile(r"[A-Z]{2}-\d{3}")

values = df["admin_code_norm"].astype("string")
syntax_ok = values.str.fullmatch(pattern, na=False)
```

The pattern above is only an example. Replace it with the identifier’s official specification. If case is allowed to vary, normalize case only when the specification treats case as insignificant, or use a case-insensitive pattern and retain the original value.

For compound identifiers, validate each component explicitly when this makes the rules clearer and easier to report.

### Check digits and checksums

Implement checksum rules from the issuing authority’s specification. Test the implementation against known valid and invalid examples from that specification. Avoid treating a checksum pass as full validation: the value may still be unissued, retired, or associated with a different jurisdiction.

### Reference lookup

Load reference keys as strings and validate that the reference data itself is suitable for lookup:

```python
reference = pd.read_csv(
    "official_codes.csv",
    dtype={"admin_code": "string"},
)

reference["admin_code"] = reference["admin_code"].str.strip()

duplicate_reference_keys = reference["admin_code"].duplicated(keep=False)
if duplicate_reference_keys.any():
    raise ValueError("Reference keys are not unique; resolve scope or duplicates first.")

input_codes = df["admin_code_norm"].astype("string")

known = input_codes.isin(reference["admin_code"])
unknown_nonblank = input_codes.notna() & input_codes.ne("") & ~known
```

If keys are unique only within a jurisdiction, use a composite key:

```python
key_cols = ["country_code", "admin_code"]

reference_keys = reference[key_cols].drop_duplicates()
checked = df.merge(
    reference_keys.assign(_in_reference=True),
    on=key_cols,
    how="left",
    validate="many_to_one",
)

checked["reference_match"] = checked["_in_reference"].fillna(False)
```

Use `validate=` in `merge` when the expected relationship is known. It helps catch accidental many-to-many joins.

When reference records contain statuses or dates, match against the correct effective period. Do not label a historical code invalid using only a current reference snapshot.

### Uniqueness checks

```python
# Unique per layer:
duplicate_id = df["feature_id"].duplicated(keep=False)

# Unique within a scope:
duplicate_scoped_id = df.duplicated(
    subset=["municipality_code", "parcel_id"],
    keep=False,
)
```

Report the relevant scope and whether duplicates represent an error, an allowed relationship, or a condition requiring investigation.

### Geospatial checks with GeoPandas

Use GeoPandas for checks involving geometries and spatial relationships. Confirm both layers use valid and compatible coordinate reference systems before spatial operations.

```python
import geopandas as gpd

features = gpd.read_file("features.gpkg")
admin_areas = gpd.read_file("admin_areas.gpkg")

if features.crs is None or admin_areas.crs is None:
    raise ValueError("Both layers must have a known CRS for spatial validation.")

admin_areas = admin_areas.to_crs(features.crs)
```

For points expected to lie within an administrative area, first join the point to the spatially containing polygon, then compare the polygon’s authoritative code to the point’s code. Define how boundary points should be treated: a point on a boundary may match multiple polygons under some predicates.

Use an appropriate projected CRS for distance or tolerance calculations. Do not interpret distances measured in degrees as metres. For boundary-sensitive or high-accuracy work, document the predicate, CRS, tolerance, geometry repair policy, and treatment of overlaps or gaps.

A geometry-to-code mismatch is an investigation result, not automatic proof that either the geometry or the identifier should be changed.

---

## Result states and reporting

Prefer explicit status categories over one undifferentiated `valid` flag. For example:

- `missing`
- `blank`
- `format_invalid`
- `unknown_in_reference`
- `retired_or_out_of_period`
- `duplicate`
- `reference_match`
- `spatial_mismatch`
- `not_checked`
- `valid`

A record may have multiple findings. Store individual check results where practical, then derive an overall status according to documented policy. Avoid hiding multiple failures behind the first error encountered.

A useful report includes:

- Input file or layer and row count.
- Identifier field, data type, and namespace.
- Rules applied and normalization performed.
- Reference source, version or effective date, and scope.
- Counts and percentages by status.
- Examples of failing values, preferably with stable row or feature identifiers.
- Whether each check was conclusive or unavailable.
- Any assumptions, exceptions, or unresolved ambiguities.

Protect sensitive data when reporting examples; identifiers can sometimes be personally or commercially sensitive.

---

## Common errors and how to avoid them

- **Reading codes as integers:** leading zeros disappear. Read as strings from the start.
- **Padding values speculatively:** creates false matches. Pad only when official rules establish the width and permit padding.
- **Using partial regex matches:** accepts trailing or leading junk. Use full-string matching.
- **Treating format as validity:** a well-formed code may not exist. Check an appropriate authority.
- **Ignoring namespace or jurisdiction:** the same code may exist in multiple systems. Include scope in keys.
- **Using a current reference for historical data:** retired identifiers may be valid for a past date. Use a suitable vintage.
- **Collapsing null and empty string:** they may represent different conditions. Report separately where relevant.
- **Normalizing too aggressively:** stripping punctuation, changing case, or removing characters may merge distinct identifiers. Make transformations specification-based and retain raw values.
- **Ignoring duplicate reference keys:** joins may multiply rows or produce ambiguous matches. Check reference key uniqueness first.
- **Assuming duplicates always indicate errors:** determine the intended entity granularity and relationship.
- **Confusing spatial mismatch with identifier invalidity:** geometry, boundary, CRS, or source-date issues may explain disagreement.
- **Using incorrect CRS units or predicates:** spatial results can be misleading. Confirm CRS, units, geometry validity, and boundary policy.
- **Silently fixing data:** do not replace, truncate, or infer IDs without a documented repair rule and an auditable change log.

---

## Assumptions and limits

Identifier validation depends on access to a reliable specification or authoritative reference. Without one, an agent can report observable issues—such as nulls, duplicates, or inconsistent formatting—but should not claim authoritative validity.

A reference dataset may be incomplete, stale, scoped differently, or distributed under conditions that limit its use. Record those limitations. External API checks can be rate-limited or unavailable; distinguish service failure from an invalid identifier.

Validation cannot establish that an identifier was assigned to the correct real-world entity unless the relevant assignment relationship is independently verified. Spatial agreement can strengthen evidence but does not replace authoritative attribution.

---

## Verification and quality assurance

Before accepting results:

1. Test the validator with known examples from the official specification, including edge cases such as leading zeros, lowercase values, separators, and check digits.
2. Confirm that missing values are not accidentally marked valid by string operations.
3. Confirm that normalization does not change identifiers in prohibited ways.
4. Check that reference keys are unique at the intended scope and that joins have the expected cardinality.
5. Reconcile row counts before and after joins; unexpected row growth often indicates duplicate keys.
6. Manually inspect a sample of passing and failing records, including boundary or historical cases where relevant.
7. Verify spatial inputs have known CRSs and that any distance threshold uses appropriate units.
8. Compare summary counts to the underlying row-level flags.
9. Preserve a reproducible record of inputs, rules, reference versions, and outputs.

The expected outcome is an auditable classification of identifier records, with clear evidence for each finding and no unsupported automatic corrections.