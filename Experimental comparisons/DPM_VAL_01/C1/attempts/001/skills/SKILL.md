# Census Data Integrity Assessment

## Purpose

Use this skill to assess whether census-related tabular and geographic data are structurally sound, correctly identified, internally consistent, spatially valid, and fit for a stated analysis.

The assessment must distinguish **confirmed defects** from **warnings, methodological differences, and expected statistical variation**. Do not silently repair source data, infer missing values, or treat every failed check as proof that the data are wrong.

## Scope

This skill applies to census and census-like data, including:

- Decennial census counts
- Sample surveys and estimates, including ACS-style products
- Population, household, housing, demographic, and socioeconomic tables
- Administrative or statistical geographic boundaries
- Tables joined to geographic features
- Data aggregated across geographic levels or time periods

It is jurisdiction-neutral. Geographic identifiers, table conventions, confidentiality rules, and statistical methods vary by country and source. Confirm the source’s documentation before applying jurisdiction-specific assumptions.

## Operating principles

1. **Establish provenance before judging values.** Identify source, product, release, reference period, geography vintage, extraction date, and transformations.
2. **Preserve identifiers exactly.** Treat geographic IDs and coded categories as strings, including leading zeros.
3. **Respect statistical meaning.** A missing, suppressed, unavailable, not applicable, and true zero are not interchangeable.
4. **Check comparability before comparing.** Geography, universe, definition, reference period, units, and product must align.
5. **Use source metadata as the authority.** Do not assume all tables have the same universe or additive structure.
6. **Report evidence, not just a pass/fail label.** Include the check, affected records, observed values, expected condition, severity, and limitations.
7. **Do not “fix” data without authorization.** Preserve raw inputs and document any approved repair in a separate output.
8. **Protect confidential information.** Do not attempt to reverse suppression or disclose protected small-area information.

---

## Assessment workflow

### 1. Clarify the assessment target

Before running checks, establish:

- Intended use and acceptable error tolerance
- Source and release
- Reference period or survey period
- Geographic level and boundary vintage
- Geographic identifier and expected uniqueness
- Table definitions, universes, units, and value types
- Whether values are counts, estimates, percentages, rates, ranks, or derived measures
- Whether margins of error, confidence intervals, suppression flags, or special codes are supplied
- Whether the task is a quality review, an aggregation, a spatial join, or a comparison across releases

If essential metadata is unavailable, state that limitation and avoid conclusions that depend on it.

### 2. Preserve and inspect the inputs

Keep immutable copies of source files. Record file names, sizes, checksums when practical, read options, and processing versions.

Load geographic identifiers as strings. Inspect the actual schema and sample values before renaming, casting, or merging.

```python
from pathlib import Path
import hashlib

def sha256_file(path, chunk_size=1 << 20):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()

for path in Path("input").glob("*"):
    if path.is_file():
        print(path.name, path.stat().st_size, sha256_file(path))
```

For CSV files, specify identifier columns as strings:

```python
import pandas as pd

df = pd.read_csv(
    "census_table.csv",
    dtype={"GEOID": "string", "STATE": "string", "COUNTY": "string"},
    keep_default_na=True,
)
```

Do not let automatic numeric conversion remove leading zeros from codes. For GIS files, inspect the driver, layer, schema, CRS, and feature count rather than assuming they match the file name.

### 3. Build a machine-readable findings log

Use a consistent record for every test:

- `check_id`
- `category`
- `severity` (`error`, `warning`, `info`)
- `status` (`pass`, `fail`, `not_run`, `not_applicable`)
- `description`
- `affected_count`
- `examples`
- `expected_condition`
- `observed_condition`
- `method`
- `limitations`
- `recommended_action`

A failed check is not automatically a source defect. For example, a parent total that differs slightly from the sum of survey estimates may be expected because of estimation, rounding, or product design.

---

## Core integrity dimensions

### A. Provenance and metadata integrity

**Check for**

- Source, release, reference period, and retrieval date
- Geography level and boundary vintage
- Table identifiers, labels, universe, units, and value type
- Documented suppression and special-value conventions
- Transformations, filters, joins, and aggregations already applied

**Apply when**

Always, especially before comparing data across files, releases, geographies, or years.

**Common errors**

- Treating a table label as a complete definition
- Confusing a survey period with a single-year reference
- Comparing estimates with decennial counts as though they were the same product
- Ignoring changes in universe, classification, methodology, or boundaries

**Expected outcome**

A concise metadata manifest that allows another analyst to understand what the data represent and what comparisons are valid.

### B. Structural and schema integrity

**Check for**

- Required columns and expected data types
- Unexpected or duplicate column names
- Empty files, malformed rows, and unexpected encodings
- Nulls in required fields
- Numeric fields that fail conversion
- Values outside documented domains

```python
required = {"GEOID", "estimate"}
missing_columns = required - set(df.columns)
if missing_columns:
    raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

if df.columns.duplicated().any():
    duplicates = df.columns[df.columns.duplicated()].tolist()
    print("Duplicate column names:", duplicates)

bad_numeric = pd.to_numeric(df["estimate"], errors="coerce").isna() & df["estimate"].notna()
print("Non-numeric estimate values:", int(bad_numeric.sum()))
```

Do not force every field into a numeric type. Some values may be documented flags, suppression markers, or text categories.

### C. Geographic identifier integrity

**Check for**

- Null or blank IDs
- Duplicate IDs where one row per geography is expected
- Incorrect length, format, or component structure
- IDs that do not match the expected geography level
- Mismatches between IDs, names, and parent codes
- Leading zeros lost during import

Use the source’s identifier specification. For example, a jurisdiction may compose an ID from state, county, and tract components, but that pattern is not universal.

```python
geo_col = "GEOID"

df[geo_col] = df[geo_col].astype("string").str.strip()

blank_id = df[geo_col].isna() | df[geo_col].eq("")
duplicate_id = df[geo_col].duplicated(keep=False)

print("Blank IDs:", int(blank_id.sum()))
print("Rows with duplicated IDs:", int(duplicate_id.sum()))
```

A duplicate is only an error if the table is expected to have one record per ID. Multiple rows may be legitimate when records vary by category, period, or statistic. In that case, test uniqueness using the complete key, such as `(GEOID, year, category)`.

Do not rely on name matching alone for geographic joins. Names can change, repeat, contain alternate spellings, or differ in punctuation.

### D. Missing values, suppression, and special codes

Differentiate:

- True zero
- Missing or unknown
- Not applicable
- Suppressed or withheld
- Below a reporting threshold
- Not available for that geography or period
- Invalid or out-of-scope value

**Apply when**

Always inspect value distributions and documentation before recoding.

**Common errors**

- Replacing all missing values with zero
- Treating negative codes such as `-1` as actual estimates
- Parsing symbols or suppression strings as numeric zero
- Calculating rates with suppressed or unavailable denominators

Retain the original field and create a separate normalized value or status field if recoding is necessary. Document the mapping.

### E. Numeric and semantic integrity

**Check for**

- Unexpected negative values in quantities that should be nonnegative
- Invalid percentages or rates
- Inconsistent units or scale factors
- Implausible magnitudes
- Values incompatible with documented bounds

Do not apply universal constraints without checking the variable definition. Some measures can be negative; some percentages are not constrained to 0–100 if they are indexes, ratios, or specially defined statistics.

A domain check should state its assumptions:

```python
values = pd.to_numeric(df["estimate"], errors="coerce")

# Apply only if documentation says this field is a nonnegative count.
invalid_negative_count = values < 0
```

For rates or percentages, verify the denominator, scale, and documented treatment of small or missing denominators before setting bounds.

### F. Arithmetic and table consistency

Census tables may contain totals and subtotals, but not all rows are additive. Confirm table structure and definitions before checking arithmetic.

**Useful checks**

- Total equals the sum of mutually exclusive and exhaustive categories
- Subtotals do not exceed totals where definitions require it
- Derived percentages agree with the stated numerator and denominator
- Recomputed totals agree with published totals within an appropriate tolerance

For exact counts in a documented additive table, use exact integer comparison where possible. For rounded estimates, percentages, or survey estimates, apply a tolerance justified by documentation and methodology.

```python
import numpy as np

components = ["category_a", "category_b", "category_c"]

# Appropriate only when categories are mutually exclusive, exhaustive,
# use the same universe, and represent compatible values.
component_sum = df[components].sum(axis=1, min_count=len(components))
difference = df["total"] - component_sum

tolerance = 1  # Set from the source's rounding rules, not by default.
mismatch = difference.abs() > tolerance
```

**Survey estimates and margins of error**

For sample-based estimates, a small discrepancy between a total and component sum may reflect estimation, rounding, or published-table construction. Do not treat estimates as exact counts. If margins of error are available, use an appropriate documented uncertainty method. For independent estimates, some products use an approximate combined standard error based on the square root of summed squared standard errors; this assumption may not hold for all products, overlapping estimates, or correlated categories. Follow the source’s methodology.

Do not compare estimates against margins of error by simply adding or subtracting MOEs unless the product’s statistical guidance supports that operation.

### G. Temporal and cross-source comparability

Before comparing values across years or products, verify:

- Same geography or valid geographic crosswalk
- Same variable definition and universe
- Same units and denominator
- Same product type and reference period
- Consistent boundary vintage or an appropriate harmonization method
- Known changes in collection, classification, or estimation methods

**Common errors**

- Interpreting boundary changes as population change
- Treating overlapping multi-year survey periods as independent annual observations
- Comparing counts from different population universes
- Applying a crosswalk without documenting allocation assumptions

Use official crosswalks or a documented method. If allocating values across changed boundaries, distinguish observed values from modeled or apportioned values and report the allocation basis.

### H. Tabular-to-geographic linkage integrity

**Check for**

- Expected join cardinality
- Unmatched IDs on both sides
- Duplicate keys on either side
- Row-count changes after a join
- Unexpected null attributes after a join

```python
# For a one-row-per-geography table and one feature per geography:
joined = geodf.merge(
    table,
    on="GEOID",
    how="left",
    validate="one_to_one",
    indicator=True,
)

print(joined["_merge"].value_counts(dropna=False))
```

If the table has multiple records per geography, join on the complete key or reshape it first. Do not use a many-to-many join unless it is intentional and its consequences are understood.

A successful join is not proof of correct geography. Also verify the ID vintage, geographic level, and source definitions.

### I. Spatial integrity

For vector geography data, check:

- CRS is present and appropriate
- Geometry type matches expectations
- Empty and missing geometries
- Invalid geometries
- Duplicate geographic IDs
- Unexpected multipart or mixed geometry types
- Implausible extents or geographic displacement
- Overlaps, gaps, or slivers when the dataset is expected to form a partition
- Topological relationships against authoritative boundaries, where available

```python
import geopandas as gpd

gdf = gpd.read_file("boundaries.gpkg")

print("CRS:", gdf.crs)
print("Features:", len(gdf))
print("Geometry types:", gdf.geom_type.value_counts(dropna=False))
print("Missing geometry:", int(gdf.geometry.isna().sum()))
print("Empty geometry:", int(gdf.geometry.is_empty.sum()))

if gdf.crs is None:
    raise ValueError("CRS is missing; spatial measurements and overlays are unsafe.")

invalid = ~gdf.geometry.is_valid
print("Invalid geometry:", int(invalid.sum()))
```

Geometry validity and geographic correctness are different. A valid polygon may still be assigned the wrong ID, use the wrong vintage, or be in the wrong place.

Do not calculate area or distance in a geographic CRS measured in degrees. Reproject to an appropriate projected CRS for the region and purpose. Choose projections deliberately; do not assume one projection is suitable for every jurisdiction or measurement.

Repairs such as `make_valid`, snapping, dissolving, or buffer-based fixes can alter geometry. Preserve original geometry, record the operation, and compare before and after. Never repair silently.

**Overlap and coverage checks**

Use topology tests only when their assumptions are appropriate. Administrative boundaries may intentionally overlap in some datasets, and slivers can arise from source construction. Use a projected CRS and a documented area tolerance. For polygon partitions, verify both overlap and coverage against the expected study area; testing only pairwise overlap does not detect gaps.

### J. Spatial assignment and aggregation

When assigning points or other features to census areas:

- Confirm both inputs have known CRSs and transform them to a common CRS.
- Select the spatial predicate deliberately (`within`, `intersects`, or another appropriate relation).
- Decide how to handle points on boundaries.
- Detect features matching zero or multiple areas.
- Preserve the assignment method and any tie-breaking rule.

A point on a shared boundary may match multiple polygons under `intersects`. Do not arbitrarily retain the first match without documenting the rule.

When aggregating counts or estimates spatially, verify that:

- Source units are assigned exactly once, if required
- Weights sum to the intended total
- The weighting basis is appropriate
- The method does not imply more precision than the source supports

Areal interpolation or population weighting is a modeled allocation, not an exact transfer of observed counts. Label it accordingly.

---

## Choosing checks and tolerances

Set tolerances from the source’s documented precision, rounding, and statistical design—not from convenience.

Examples:

- **Exact identifiers and keys:** normally exact string comparison.
- **Integer counts:** often exact if source values are unrounded and definitions align.
- **Published rounded values:** allow only a documented rounding tolerance.
- **Survey estimates:** account for estimation and uncertainty; do not demand exact additive identities unless the source guarantees them.
- **Geometry:** choose tolerances in suitable projected units and relate them to source scale and intended use.

When evidence is inconclusive, report a warning or “not evaluated” rather than asserting failure.

---

## Common failure modes

- Reading IDs as numbers and losing leading zeros
- Joining on display names rather than stable codes
- Assuming every geography ID has the same structure or length
- Mixing geographic vintages or levels
- Converting suppression and missing codes to zero
- Treating all census tables as additive
- Comparing survey estimates with counts without acknowledging uncertainty and universe differences
- Using a blanket numeric tolerance
- Calculating area or distance in degrees
- Treating geometry validity as proof of correct geography
- Ignoring many-to-many joins or unexpected row multiplication
- Applying spatial predicates without handling boundary cases
- Silently repairing geometries or values
- Reporting outliers as errors without investigating source definitions and context

---

## Expected outputs

A completed assessment should provide:

1. **Assessment summary:** scope, source files, methods, and overall interpretation.
2. **Metadata manifest:** source, release, time period, geography, CRS, units, and known limitations.
3. **Findings table:** reproducible checks, severity, status, affected records, and evidence.
4. **Join and coverage summary:** matched, unmatched, duplicated, and unexpected records.
5. **Spatial summary:** CRS, geometry types, empties, invalid features, and applicable topology results.
6. **Limitations and assumptions:** including checks not run and reasons.
7. **Recommended actions:** investigate, clarify metadata, obtain corrected source data, or proceed with stated caveats.
8. **Reproducible artifacts:** script or notebook, environment/package information, and output files where requested.

Do not describe data as “clean” without defining which checks passed and which dimensions were assessed.

---

## Verification of results

Use more than one verification method for important conclusions:

- Re-run checks from a clean process using the immutable source files.
- Confirm row counts before and after every filter, reshape, and join.
- Independently verify key uniqueness and unmatched IDs.
- Recalculate derived values from source fields and compare with reported values.
- Compare selected IDs and values against source documentation or an authoritative release.
- Inspect mapped results for geographic displacement, unexpected gaps, and outliers.
- Review flagged records directly; do not rely only on aggregate counts.
- Test procedures on known-good, known-bad, and edge-case examples.
- Confirm the intended handling of zeros, nulls, suppression, and special values.
- Save parameters, thresholds, software versions, and processing logs.

A check is verified only when its logic, assumptions, and result are reproducible and appropriate for the specific data product.

---

## Implementation guidance

Keep source data read-only and separate processing stages:

1. `raw`: unchanged source inputs
2. `staged`: parsed and standardized data with original values preserved
3. `validated`: findings and explicitly approved corrections, if any
4. `outputs`: deliverables and summary reports

Prefer explicit functions for reusable checks. Avoid embedding undocumented rules in a one-off notebook cell. Use assertions for conditions that must hold, and findings records for conditions that require review.

Example lightweight findings helper:

```python
def finding(check_id, category, status, description, *,
            severity="info", affected_count=0, examples=None,
            expected_condition=None, observed_condition=None,
            limitations=None):
    return {
        "check_id": check_id,
        "category": category,
        "status": status,
        "severity": severity,
        "description": description,
        "affected_count": int(affected_count),
        "examples": examples or [],
        "expected_condition": expected_condition,
        "observed_condition": observed_condition,
        "limitations": limitations,
    }

findings = []

blank = df["GEOID"].isna() | df["GEOID"].astype("string").str.strip().eq("")
findings.append(
    finding(
        "geo_id_nonblank",
        "identifier",
        "fail" if blank.any() else "pass",
        "Check that geographic identifiers are populated.",
        severity="error" if blank.any() else "info",
        affected_count=blank.sum(),
        examples=df.loc[blank, "GEOID"].head(10).tolist(),
        expected_condition="No blank identifiers",
        observed_condition=f"{int(blank.sum())} blank identifiers",
    )
)
```

For large datasets, prefer vectorized pandas/GeoPandas operations and spatial indexes. Avoid unbounded pairwise geometry comparisons. Log versions of Python and relevant libraries, especially when geometry operations or file drivers may affect results.

## Decision rule

Classify each finding as one of:

- **Confirmed error:** violates a documented requirement or an independently verified invariant.
- **Potential issue:** unexpected result that requires source or methodological clarification.
- **Expected behavior:** explained by documented suppression, estimation, rounding, geography, or product design.
- **Not assessed:** insufficient metadata, missing reference data, or unsuitable method.

Recommend use only after the analyst has considered errors and material potential issues in relation to the intended analysis.