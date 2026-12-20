---
name: census-completeness-assessment
description: Assess the completeness and structural integrity of census and census-derived data with Python, including geographic coverage, attribute missingness, key validity, time and geography vintages, and spatial checks.
---

# Census Data Completeness Assessment

## Purpose

Use this skill to determine whether a census dataset contains the records, fields, geographies, and time periods required for a stated analysis—and to document gaps and limitations.

Completeness is not the same as accuracy. A dataset can be complete but inaccurate, or accurate for the records it contains but incomplete for the intended population. Do not claim that a completeness assessment validates the underlying census estimates or confirms that every person or household was counted.

## When to use

Apply this skill when:

- Ingesting census, American Community Survey (ACS), decennial census, or census-derived data.
- Checking whether expected counties, tracts, block groups, blocks, or other geographies are present.
- Preparing census data for mapping, aggregation, comparison, or statistical analysis.
- Comparing data across releases, years, geographies, or sources.
- Investigating missing values, missing records, duplicate geographies, or join losses.
- Producing a reproducible data-quality report.

## Core principles

1. **Define the intended universe before measuring completeness.** “All census tracts” is not a valid denominator until the product, release, geography level, geography vintage, and applicable eligibility rules are known.
2. **Use an independent expected universe.** Derive expected geographies from an authoritative reference or documented product-specific universe, not from the data being assessed.
3. **Preserve identifiers exactly.** Census GEOIDs are identifiers, not numbers. Read and store them as strings.
4. **Interpret missingness using product metadata.** A blank, sentinel, suppressed value, structural zero, and ordinary zero are not interchangeable.
5. **Report dimensions separately.** Geographic coverage, attribute completeness, key integrity, spatial validity, and temporal coverage answer different questions.
6. **Make denominators explicit.** State which records or fields were eligible for each metric.
7. **Do not overstate what geometry checks prove.** Valid polygons or full geographic coverage do not prove that the census data are complete or accurate.

## Required assessment specification

Before running checks, record:

- **Product and source:** for example, decennial census table, ACS 1-year, ACS 5-year, or a derived dataset.
- **Release/reference period:** distinguish survey period from publication or download date.
- **Geography level and vintage:** for example, county, tract, block group, or block; document the boundary vintage.
- **Geographic scope:** states, counties, territories, or other area included.
- **Unit of observation:** what one row represents.
- **Expected keys:** usually geography, plus year, estimate type, or other dimensions as appropriate.
- **Required fields:** fields needed for the intended analysis.
- **Eligibility rules:** geographies, variables, or records that are legitimately unavailable for this product.
- **Null and sentinel rules:** how the source represents missing, suppressed, unavailable, or annotated values.
- **Acceptance thresholds:** set based on the use case; do not apply a universal cutoff.

If any of these are unknown, report the assessment as provisional and identify the assumptions.

## Census-specific concepts and cautions

### GEOIDs and geographic hierarchy

Common GEOID lengths include:

| Geography | Typical GEOID length |
|---|---:|
| State | 2 |
| County | 5 |
| Census tract | 11 |
| Block group | 12 |
| Census block | 15 |

These lengths are useful checks, not a substitute for validating against the appropriate reference geography. GEOID construction and available geography types depend on the product and vintage. State and county FIPS components contain leading zeroes; numeric conversion can silently remove them.

Do not manufacture a GEOID by padding an incomplete or ambiguous identifier. If reconstructing one from components, validate each component and its width against the relevant geographic specification.

### Product-specific universes

The expected geography set depends on the release:

- ACS 1-year and 5-year products have different availability rules.
- Some products or variables are not published at every geography level.
- Some geographies may be ineligible, not published, or unavailable for a particular table.
- Decennial census products differ in their table coverage and geographic detail.

Build the expected universe from official documentation, product metadata, or an authoritative reference matched to the correct release and geography vintage. Do not assume every geography in TIGER/Line is expected in every ACS table.

### Missing values, zeros, and annotations

A value of zero can be a valid estimate or count. It is not automatically missing.

Source values may include:

- Blank or null fields.
- Product-specific sentinel values.
- Annotation fields describing an estimate or margin of error.
- Suppressed, unavailable, or not-applicable values.
- Structural zeros or values outside a table’s defined universe.

Consult documentation for the specific product and release before interpreting these values. Do not globally convert negative numbers, a particular string, or all zeroes to null. Preserve original values and, where practical, retain an explicit parsed status such as `valid`, `suppressed`, `not_applicable`, or `unknown`.

### Geography and time vintages

Geographic boundaries and identifiers can change. Before comparing or joining datasets, check:

- Geography vintage for each source.
- Whether the same GEOID refers to comparable boundaries in both sources.
- Whether a crosswalk or areal interpolation is needed.
- Whether the data measure the same time period and statistical concept.

A shared GEOID string does not by itself prove that two records represent identical boundaries or populations.

## Assessment workflow

### 1. Inventory and preserve the source

- Record the source URL or file path, retrieval date, product, release, and any published metadata.
- Keep an unmodified copy of the source data.
- Load identifiers as strings.
- Inspect row count, column names, dtypes, sample values, and file encoding.
- Retain source annotations and margins of error where available.

```python
import pandas as pd

df = pd.read_csv(
    "census_extract.csv",
    dtype=str,              # preserves GEOIDs and source tokens
    keep_default_na=False,  # avoids silently interpreting some strings as NA
)

print("Rows:", len(df))
print("Columns:", list(df.columns))
print(df.dtypes)
print(df.head())
```

If using an API, record the request URL, parameters, response date, and metadata. Check that the response was not truncated, paginated incompletely, or limited by an API result cap.

### 2. Define the row grain and keys

State what uniquely identifies a row. A geography-level estimate may require a key such as:

```text
(GEOID, year, variable)
```

If the dataset is wide, the key may instead be:

```text
(GEOID, year)
```

Test the chosen key for nulls and duplicates. Do not treat duplicate rows as errors until confirming whether they represent separate measures, populations, estimates, or time periods.

```python
key_cols = ["GEOID", "year"]  # adapt to the dataset's actual grain

missing_key_rows = df[key_cols].eq("").any(axis=1)
duplicate_key_rows = df.duplicated(key_cols, keep=False)

print("Rows with blank key components:", int(missing_key_rows.sum()))
print("Rows involved in duplicate keys:", int(duplicate_key_rows.sum()))
```

### 3. Validate schema and required fields

Check that required columns exist, have expected types or representations, and contain interpretable values. Distinguish missing columns from present-but-empty columns.

```python
required_cols = ["GEOID", "year", "estimate"]
missing_cols = sorted(set(required_cols) - set(df.columns))

if missing_cols:
    print("Missing required columns:", missing_cols)
```

Validate GEOIDs using the expected geography level and authoritative reference codes. A length or digit check is a basic screening test, not full validation.

```python
import re

def geoid_format_check(series, expected_length):
    values = series.astype("string")
    return values.str.fullmatch(
        rf"\d{{{expected_length}}}",
        na=False,
    )

# Example only: validate against both a format and a correct reference universe.
format_ok = geoid_format_check(df["GEOID"], expected_length=11)
print("GEOIDs failing basic tract format:", int((~format_ok).sum()))
```

Do not apply this exact length check where the source uses a different identifier scheme or includes a geographic component separately.

### 4. Measure geographic coverage against an expected universe

Create an expected key set from an appropriate authoritative source, with the same product eligibility, geography level, scope, and vintage as the dataset. Compare expected and observed keys using a set difference or anti-join.

Let:

- \(E\) be the set of expected keys.
- \(O\) be the set of observed keys.

Useful measures include:

- **Expected-key coverage:** \(|E \cap O| / |E|\)
- **Missing expected keys:** \(E \setminus O\)
- **Unexpected observed keys:** \(O \setminus E\)

Report the counts and lists of missing and unexpected keys, not just a percentage. Unexpected records may indicate a vintage mismatch, scope mismatch, invalid code, or a legitimate difference in product universe.

```python
# expected must come from an independent, documented source.
expected = set(expected_geographies["GEOID"].dropna().astype(str))
observed = set(df["GEOID"].dropna().astype(str))

missing_geographies = sorted(expected - observed)
unexpected_geographies = sorted(observed - expected)

coverage = (
    len(expected & observed) / len(expected)
    if expected else None
)

print("Expected geographies:", len(expected))
print("Observed unique geographies:", len(observed))
print("Missing expected geographies:", len(missing_geographies))
print("Unexpected observed geographies:", len(unexpected_geographies))
print("Expected-key coverage:", coverage)
```

For multi-dimensional tables, compare composite keys, not just GEOIDs. For example, assess each expected geography-year-variable combination if those combinations define the intended universe.

### 5. Measure attribute completeness

For each required field, calculate the number and proportion of eligible records with usable values. Define “usable” with source-specific rules before computing the metric.

A basic null/blank check is suitable only when blank is the documented missing-value representation:

```python
required_attributes = ["estimate", "margin_of_error"]

for col in required_attributes:
    values = df[col].astype("string")
    missing = values.isna() | values.str.strip().eq("")
    eligible_n = len(df)
    usable_n = eligible_n - int(missing.sum())

    print({
        "field": col,
        "eligible_rows": eligible_n,
        "missing_rows": int(missing.sum()),
        "usable_rows": usable_n,
        "completeness": usable_n / eligible_n if eligible_n else None,
    })
```

For product-specific sentinels or annotations, create a documented parser or status field. Count each status separately rather than collapsing every nonnumeric token into a single missing category.

Report field-level completeness by useful groups when applicable, such as state, year, table, variable, or geography type. An overall percentage can conceal a localized data loss.

### 6. Check joins and aggregation loss

Before and after a join, compare row counts and key coverage. Use explicit join validation where the relationship is known.

```python
joined = estimates.merge(
    lookup,
    on="GEOID",
    how="left",
    validate="many_to_one",
    indicator=True,
)

print(joined["_merge"].value_counts(dropna=False))
```

Investigate all unmatched rows. A failed join can result from:

- GEOIDs converted to numbers and stripped of leading zeroes.
- Whitespace or inconsistent string formatting.
- Different geography vintages.
- Different levels of geography.
- A lookup table with incomplete coverage.
- Incorrectly reconstructed keys.

For aggregation, confirm that the source records form the intended partition and that totals are not double-counted. Do not sum ACS percentages, rates, or margins of error as though they were counts. Use appropriate statistical methods and documentation for estimates and uncertainty.

### 7. Run value and logical checks

Check fields for:

- Unexpected data types or nonnumeric values where numeric values are expected.
- Values outside documented ranges.
- Invalid category codes.
- Inconsistent units or scales.
- Impossible combinations among fields.
- Inconsistent estimate, denominator, and percentage relationships.
- Unexpectedly large shifts across periods.

Use domain rules only when they are justified by the table definition. Census estimates may be subject to sampling variability, rounding, disclosure protections, or product-specific conventions. Do not label a value erroneous solely because it appears unusual.

### 8. Check time coverage and comparability

If multiple periods are expected, compare the observed period set with the expected period set. Check for incomplete geographic coverage within each period, not just whether each year appears at least once.

Document whether values are:

- Point-in-time counts.
- ACS estimates covering a multi-year period.
- Annual estimates.
- Derived or interpolated values.

Do not assume that two similarly labeled periods are statistically comparable. Verify release definitions, geography vintages, variable definitions, and relevant methodology changes.

### 9. Perform spatial checks when geometry is supplied or needed

Use GeoPandas for geometry-level checks, such as:

- Missing or empty geometries.
- Invalid polygons.
- Duplicate features or duplicate GEOIDs.
- Geometry-to-attribute join coverage.
- Unexpected coordinate reference systems.
- Overlap or gap checks where appropriate to the geography type.

```python
import geopandas as gpd

gdf = gpd.read_file("geographies.gpkg")

print("CRS:", gdf.crs)
print("Empty geometries:", int(gdf.geometry.is_empty.sum()))
print("Missing geometries:", int(gdf.geometry.isna().sum()))
print("Invalid geometries:", int((~gdf.geometry.is_valid).sum()))
print("Duplicate GEOIDs:", int(gdf.duplicated("GEOID").sum()))
```

Do not repair geometry silently. If repair is necessary, preserve the original geometry, record the method, and compare results before and after repair.

Spatial coverage checks require a clearly defined study area and an appropriate reference boundary. A polygon layer that covers the study area does not establish census data completeness. Boundary alignment and area comparisons can be misleading when vintages differ or when geographic units legitimately do not form a perfect partition.

### 10. Summarize results and disposition

For each check, record:

- Check name and dimension.
- Expected and observed counts.
- Denominator and eligibility rule.
- Missing, unexpected, or invalid examples.
- Severity and potential impact on the intended analysis.
- Whether the issue is resolved, accepted, or unresolved.
- Any assumptions, source limitations, and follow-up action.

Suggested dispositions:

- **Pass:** the check met the specified rule.
- **Pass with caveat:** an understood and documented limitation remains.
- **Fail:** a required condition is unmet.
- **Not assessed:** evidence or a suitable expected universe was unavailable.

Avoid one aggregate “completeness score” unless its components, weights, and interpretation are explicitly defined. Report the dimensions separately.

## Expected outcomes

A completed assessment should provide:

1. A reproducible record of the source and assessment specification.
2. A list of required fields and key definitions.
3. Geographic coverage metrics and lists of missing or unexpected keys.
4. Field-level missingness metrics with documented treatment of sentinels and annotations.
5. Duplicate, invalid-key, join, time, and spatial check results as applicable.
6. A set of issues, caveats, and recommended actions.
7. A clear statement of what was and was not assessed.

A typical report table might include:

| Dimension | Metric or check | Result | Status | Notes |
|---|---|---:|---|---|
| Geographic coverage | Observed expected keys / expected keys | — | — | Product-specific universe |
| Key integrity | Duplicate composite keys | — | — | Row grain documented |
| Attributes | Usable values per required field | — | — | Missing-value rules documented |
| Joins | Unmatched records | — | — | Vintage compatibility checked |
| Time | Expected periods present | — | — | Period definition stated |
| Geometry | Invalid or missing geometries | — | — | If geometry supplied |

## Common errors to prevent

- Reading GEOIDs as integers and losing leading zeroes.
- Comparing against every TIGER geography instead of the eligible universe for the product and release.
- Treating a valid zero as missing.
- Treating all blanks, negative values, or sentinel-like values identically without checking documentation.
- Ignoring annotation fields or margins of error.
- Counting unique GEOIDs when the row grain also includes year, variable, or population group.
- Using observed data to define the expected coverage denominator.
- Comparing different geography vintages as if boundaries were identical.
- Treating unmatched joins as harmless without inspecting their cause.
- Summing estimates or uncertainty measures without checking the table’s statistical meaning.
- Assuming a valid spatial layer proves complete census enumeration.
- Reporting a high overall completeness percentage that hides missingness in a particular area or field.
- Silently dropping invalid records, repairing geometries, or converting values during preprocessing.

## Verification and reproducibility

Before accepting results:

1. **Reconcile counts.** Confirm that expected, observed, matched, missing, and unexpected key counts are internally consistent.
2. **Inspect samples.** Review examples of missing keys, unexpected keys, duplicates, and unparseable values.
3. **Check boundary cases.** Test leading-zero GEOIDs, empty strings, nulls, zero estimates, and documented sentinel values.
4. **Independently verify the expected universe.** Confirm its source, vintage, geography level, and eligibility rules.
5. **Re-run from the preserved source.** Ensure results are reproducible from a clean load, not dependent on an interactive session’s state.
6. **Check joins in both directions where relevant.** Confirm expected records are not lost and that unexpected records are identified.
7. **Verify transformations.** Compare row counts and key sets before and after cleaning, filtering, aggregation, and geometry repair.
8. **Document code and versions.** Record Python and relevant package versions, such as pandas, GeoPandas, and Shapely, plus assessment parameters.

A passing completeness assessment means only that the assessed data met the stated checks against the stated expectations. It does not establish that the census estimates are error-free, statistically reliable, or suitable for every use.