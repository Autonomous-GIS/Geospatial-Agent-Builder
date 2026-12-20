# Python GIS Census Data Integration

## Purpose

Use this skill to retrieve, prepare, join, aggregate, and validate U.S. Census Bureau data in Python. It covers Census API data, ACS and decennial census attributes, TIGER/Line boundaries, geographic crosswalks, and common spatial integration tasks.

The goal is a reproducible result with a clearly defined geography, time period, statistical measure, and join or allocation method. Never silently treat different Census vintages, universes, or geographic definitions as equivalent.

## When to use this skill

Apply this guidance when a task involves one or more of the following:

- Combining ACS or decennial census statistics with Census geographies or other GIS layers.
- Retrieving Census data using the Census API.
- Joining data to tracts, block groups, counties, places, ZIP Code Tabulation Areas (ZCTAs), or other Census areas.
- Converting data between geographic boundary vintages.
- Aggregating counts or estimates, including ACS margins of error (MOEs).
- Allocating source-area values to different target areas.
- Diagnosing duplicate, missing, or mismatched geographic records.

## Core principles

1. **Define the statistic and geography before processing.** Confirm the source, table or variable, estimate type, year or release, geographic level, geography vintage, and population universe.
2. **Prefer official geographic identifiers to names.** Names can vary, be duplicated, or change. Use GEOIDs or equivalent stable keys whenever available.
3. **Preserve provenance and uncertainty.** Retain the source, release, variable labels, MOEs, and processing assumptions.
4. **Use a geographic-key join when areas correspond exactly.** Use spatial overlays or crosswalks only when the source and target geographies differ.
5. **Do not imply false precision.** Spatial allocation and derived estimates are modeled estimates, not observed counts.
6. **Validate before delivering.** Check keys, row counts, coverage, geometry, estimate types, and totals appropriate to the method.

## Concepts and terminology

### Census statistical products

- **Decennial Census:** A population and housing census conducted every ten years. Product availability and detail vary by year.
- **American Community Survey (ACS):** A sample survey producing estimates and uncertainty measures.
  - **1-year estimates:** More current, generally available for larger populations and geographies.
  - **5-year estimates:** Cover a five-year period and are available for smaller areas. They are not single-year measurements.
- **Estimate (`E`):** The reported estimate for an ACS variable, commonly named with a suffix such as `_001E`.
- **Margin of error (`M`):** The reported ACS MOE, commonly named with a suffix such as `_001M`. ACS MOEs are generally reported at the 90% confidence level.
- **Universe:** The population or housing universe a table measures. Do not compare or combine figures with different universes without explaining the difference.
- **GEOID:** A Census geographic identifier, usually formed by concatenating geographic components. Treat it as a string, not a number, so leading zeroes are retained.

### Common geographic identifiers

Lengths below are typical for standard Census geographic codes. Confirm the relevant product’s schema rather than assuming every source uses the same field.

| Geography | Typical components | Typical GEOID length |
|---|---|---:|
| State | State FIPS | 2 |
| County | State + county FIPS | 5 |
| Census tract | State + county + tract code | 11 |
| Block group | State + county + tract + block-group code | 12 |
| Census block | State + county + tract + block code | 15 |
| Place | State + place code | 7 |
| ZCTA | ZCTA code | 5 |

A tract code such as `000100` is not numeric data. Converting it to an integer destroys its leading zeroes.

### Geography vintage

A geographic boundary year, data release year, and ACS observation period are related but not interchangeable. Census statistical products and TIGER/Line boundaries may refer to different geographic vintages. Confirm compatibility from the product documentation and metadata. Record any mismatch and resolve it with an official relationship file or a documented crosswalk when necessary.

ZCTAs are Census statistical representations of ZIP Code areas; they are not USPS ZIP Codes and should not be treated as interchangeable with them.

## Recommended workflow

### 1. Clarify the request

Before retrieval or processing, establish:

- The desired statistic, table, or variable.
- The Census product and release or year.
- Whether the task needs an estimate, percentage, count, or another measure.
- The geography level and geographic area of interest.
- The boundary vintage to use.
- Whether the result is a direct join, aggregation, spatial assignment, or modeled allocation.
- Whether MOEs or other uncertainty measures must be retained.
- The required output format and CRS, if applicable.

If these details are missing and affect the result, ask for clarification. If proceeding with an assumption, state it explicitly.

### 2. Inspect the source data and metadata

For API data, inspect the variable labels, predicate availability, and geography support for the selected release. For files, inspect column types, key formats, CRS, geometry types, and duplicate keys.

Do not infer a variable’s meaning from its identifier alone. A variable code should be accompanied by its label and universe where available.

### 3. Retrieve data reproducibly

Record the API endpoint or file source, request parameters, retrieval date, and any API key handling. Retrieve only the fields needed, but include identifiers, estimates, MOEs, and names or labels useful for verification.

For large API requests, split work by state or another supported geography. Do not assume that a request returned every desired record merely because it returned successfully.

### 4. Normalize geographic keys

- Read identifiers as strings.
- Preserve leading zeroes.
- Construct the same level of GEOID on both sides of a join.
- Trim whitespace and check for unexpected nulls or malformed codes.
- Do not join on names if a suitable geographic identifier is available.

### 5. Join or transform geographically

Choose the method based on the relationship between the source and target areas:

1. **Exact geographic match:** Join on a matching GEOID.
2. **Nested Census geography:** Aggregate only when the source units partition the target geography as intended.
3. **Point assignment:** Use a spatial join for points that must be assigned to polygons; verify boundary cases and unmatched points.
4. **Different polygon boundaries:** Use an official crosswalk where available, or an explicit areal or population-weighted allocation method.
5. **Different boundary vintages:** Resolve the vintage mismatch before claiming a direct comparison.

### 6. Validate and document

Run the checks in **Verification checklist**. Deliver the output with enough metadata to reproduce the result and understand its limitations.

## Retrieval with the Census API

A typical ACS endpoint has the form:

```text
https://api.census.gov/data/{year}/acs/acs5
```

For example, a tract-level request for an estimate and MOE might request:

```text
get=NAME,B01003_001E,B01003_001M
for=tract:*
in=state:06
in=county:037
```

The variable is illustrative: verify the variable, label, universe, and release before using it. ACS variable suffixes commonly distinguish estimates (`E`) from MOEs (`M`); other variable types may use other suffixes.

Example Python retrieval:

```python
import requests
import pandas as pd

url = "https://api.census.gov/data/2023/acs/acs5"
params = {
    "get": "NAME,B01003_001E,B01003_001M",
    "for": "tract:*",
    "in": "state:06",
    "in": "county:037",
}

response = requests.get(url, params=params, timeout=60)
response.raise_for_status()
payload = response.json()

if not payload or len(payload) < 2:
    raise ValueError("Census API returned no data rows.")

df = pd.DataFrame(payload[1:], columns=payload[0])

for column in ["B01003_001E", "B01003_001M"]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df["GEOID"] = (
    df["state"].str.zfill(2)
    + df["county"].str.zfill(3)
    + df["tract"].str.zfill(6)
)

if df["GEOID"].isna().any():
    raise ValueError("Some records have a missing GEOID.")

if df["GEOID"].duplicated().any():
    raise ValueError("Duplicate tract GEOIDs returned.")
```

Implementation notes:

- Census API values are commonly returned as strings. Convert numeric fields explicitly and inspect values that become null.
- Preserve the identifier component columns as strings.
- A Census API response usually has a header row followed by records; do not treat the header as data.
- Confirm that the requested geography and predicates are supported for the chosen product and release.
- Handle HTTP errors, timeouts, empty responses, and API limits explicitly.
- Do not place API keys in source code, shared notebooks, logs, or version control. Use environment variables or another secrets-management method if a key is needed.
- Save request parameters and retrieval time alongside the data.
- Use the Census API variable metadata or group metadata to verify labels and definitions rather than relying on memory.

## Joining attributes to Census boundaries

### Preferred method: GEOID join

When the statistical data and boundary file represent the same geographic units and vintage, join on GEOID.

```python
import geopandas as gpd

geo = gpd.read_file("census_boundaries.gpkg")
geo["GEOID"] = geo["GEOID"].astype("string").str.strip()
df["GEOID"] = df["GEOID"].astype("string").str.strip()

if geo["GEOID"].duplicated().any():
    raise ValueError("Boundary layer has duplicate GEOIDs.")
if df["GEOID"].duplicated().any():
    raise ValueError("Attribute table has duplicate GEOIDs.")

result = geo.merge(
    df,
    on="GEOID",
    how="left",
    validate="one_to_one",
    indicator=True,
)

print(result["_merge"].value_counts(dropna=False))
```

Use `validate` in pandas merges whenever the expected relationship is known. For example:

- `one_to_one`: one record per geography in both inputs.
- `one_to_many`: one boundary matches multiple records in the attribute table.
- `many_to_one`: multiple input records are expected to map to one boundary.

Do not remove duplicate rows simply to make a join succeed. Find out whether they reflect duplicate records, a mismatched geography level, or a legitimate one-to-many relationship.

### Check join coverage

A left join preserves all geometries but can leave statistics unmatched. Inspect the `_merge` indicator and identify missing or extra GEOIDs. Compare the sets of identifiers in both inputs before deciding whether missing records are expected.

Common causes of join failures include:

- Integer conversion removed leading zeroes.
- One source uses a county GEOID while the other uses a tract GEOID.
- A geographic component was omitted when constructing a GEOID.
- Boundary and statistical data use different vintages.
- One source contains Puerto Rico or other areas not included in the other.
- A file stores the identifier under a different field or encoding.

## Aggregating Census estimates

Aggregate only records that form a valid, non-overlapping partition of the intended target geography and measure the same concept and universe.

For additive counts or estimates, summing estimates may be appropriate when geographies are compatible and non-overlapping. Do not sum percentages, rates, medians, or other non-additive statistics. For a percentage, aggregate its numerator and denominator separately, then recompute the percentage when the table definition supports that calculation.

### Combining ACS MOEs

Do not add MOEs as though they were estimates. For independent estimates, a common approximation for a summed estimate is:

\[
\text{MOE}_{\text{sum}} \approx \sqrt{\sum_i \text{MOE}_i^2}
\]

This approximation assumes the estimates can be combined and their sampling errors are independent under the applicable ACS guidance. ACS does not make every aggregation or derived statistic valid under this simple formula. Use the Census Bureau’s published guidance for the specific statistic, and document any approximation.

For ratios, percentages, rates, medians, or other derived values, do not apply the summed-MOE formula directly. Use the relevant Census methodology for the derived measure. Retain the original estimates and MOEs when possible.

Even where estimates are additive, published values may be rounded, and ACS estimates are subject to sampling error. Do not interpret small differences from published totals as evidence of a processing error without checking the product’s methodology and geography.

## Spatial assignment and boundary mismatch

### Point-in-polygon assignment

Use a spatial join when point records need to be assigned to polygons. Check:

- Both layers have a defined CRS.
- Both layers are projected to the same CRS before planar distance or area operations.
- Points on polygon boundaries and overlapping polygons do not produce ambiguous or duplicated assignments.
- Unmatched points are reported and reviewed rather than silently discarded.

Boundary predicates such as `within` and `intersects` can handle boundary points differently. Select the rule deliberately and report it.

### Polygon overlay and areal interpolation

When source and target polygons differ, an area-based method can allocate an additive source value. This assumes the value is uniformly distributed within each source polygon unless a better weighting surface is used.

For source area \(s\) and target area \(t\), a common area weight is:

\[
w_{s,t} =
\frac{\operatorname{area}(s \cap t)}
{\operatorname{area}(s)}
\]

The allocated value is:

\[
\hat{x}_{s,t} = x_s \times w_{s,t}
\]

This is a model, not an observed target-area value.

Prefer an official Census relationship file or an appropriate population- or housing-weighted crosswalk when available and suitable. For example, an ancillary population surface may be more defensible than uniform area weighting for residential population. State the weighting method, its source, and any assumptions.

### Area and CRS guidance

- Confirm both layers have a valid CRS before overlay or area calculations.
- Reproject geographic coordinates to an appropriate projected CRS before measuring area.
- Choose a CRS suitable for the study area and task. For much of the contiguous United States, an equal-area projection such as EPSG:5070 may be appropriate; do not apply it indiscriminately to Alaska, Hawaii, or other regions.
- Do not calculate area in longitude/latitude coordinates or Web Mercator for an analysis requiring accurate area.
- Inspect invalid geometries before overlay. Repair them only using a documented, appropriate method and compare geometry counts or areas before and after repair.
- Check for slivers, overlaps, gaps, and multipart geometries after overlay.

When allocating counts, assess whether weights sum to approximately one for each source area. A lower sum may indicate uncovered territory, mismatched boundaries, invalid geometry, or a clipped study area. Do not automatically renormalize weights: renormalization changes the method and may conceal incomplete coverage. If it is justified, explain and record it.

## Common errors and how to avoid them

| Error | Why it matters | Prevention or response |
|---|---|---|
| Converting GEOIDs to integers | Removes leading zeroes and can break joins | Keep keys as strings from file read through output |
| Joining by names | Names may be duplicated, abbreviated, or inconsistent | Use GEOID or another documented identifier |
| Ignoring geographic vintage | Boundaries and records may not correspond exactly | Verify vintage and use an appropriate crosswalk if needed |
| Treating ACS 5-year data as a single-year observation | Misstates the time period represented | Label the product and period accurately |
| Combining different universes | Produces invalid totals or comparisons | Check table universe and definitions |
| Adding MOEs | Misstates uncertainty | Use the applicable Census method; do not sum MOEs directly |
| Summing rates, percentages, or medians | These measures are not generally additive | Aggregate valid numerators and denominators or use a suitable method |
| Using area allocation as if it were exact | Implies unjustified precision | Label allocated outputs as estimates and state assumptions |
| Ignoring unmatched features | Hides incomplete coverage or key problems | Report unmatched IDs or points and investigate |
| Silently dropping duplicates | Can discard valid records or conceal schema problems | Identify the cause and enforce expected cardinality |
| Measuring area in degrees | Produces invalid planar area values | Use an appropriate projected CRS |
| Assuming a successful API response is complete | API limits or unsupported requests can omit desired records | Check expected geography counts, response fields, and API metadata |
| Treating ZIP Codes and ZCTAs as identical | They are different systems and have different boundaries | Use each only for its defined purpose |
| Reporting excessive decimal precision | Suggests certainty not present in the source | Preserve source values and communicate model and sampling uncertainty |

## Verification checklist

Run relevant checks before delivering results.

### Data and schema

- Confirm the product, release, variable identifier, label, and universe.
- Confirm that required estimate and MOE columns are present.
- Check that numeric conversion did not turn unexpected values into nulls.
- Preserve original identifiers and source fields needed for audit.

### Keys and cardinality

- Confirm GEOID format, length, and string type for the geography level.
- Check that keys are non-null and unique where expected.
- Check expected join cardinality with `validate`.
- Report unmatched and extra records on both sides of the join.
- Confirm that each output geography appears once unless the output is intentionally one-to-many.

### Geometry

- Confirm the source and output CRS.
- Check for empty or invalid geometries.
- Check feature counts before and after operations.
- For overlays, inspect for unexpected gaps, overlaps, slivers, or area changes.

### Values and uncertainty

- Check estimates for missing, implausible, or unexpected negative values, while respecting the table’s definitions.
- Verify that MOEs were not treated as estimates.
- For aggregation, compare the calculation with the documented statistic and ACS methodology.
- For allocation, inspect weight sums by source geography and report coverage issues.
- Compare selected values against the original Census API response or published source tables.

### Totals and comparisons

Use totals as diagnostic checks, not automatic proof. Totals may differ because of rounding, product methodology, universe differences, boundary coverage, or statistical estimation. Do not force totals to match by silently rescaling values.

For a direct one-to-one join, the number of matched records should be consistent with the expected geography coverage. For a spatial allocation, verify that the weights and allocated values reconcile as expected under the chosen method, allowing for known gaps, rounding, and documented exclusions.

## Expected outcomes

A successful integration should produce:

- A geometry layer with the intended Census statistics attached, or a clearly defined non-spatial table.
- A documented geography level, release, variable definition, and boundary vintage.
- GEOIDs stored without loss of leading zeroes.
- Explicit reporting of unmatched, duplicate, or invalid records.
- MOEs preserved or combined using a justified method where relevant.
- A stated method and assumptions for spatial allocation or boundary conversion.
- A reproducible record of sources, requests, transformations, CRS, and validation results.

## Output and provenance guidance

Include, at minimum, the following in a sidecar file, table, metadata record, or accompanying report:

- Data source and access date.
- Product, release or year, table and variable identifiers, and labels.
- Geography level, GEOID definition, and boundary vintage.
- Processing method: direct join, aggregation, spatial assignment, or allocation.
- CRS used for spatial operations.
- MOE treatment and any approximation.
- Missing-record handling, exclusions, and crosswalk or weighting source.
- Validation checks performed and known limitations.

Avoid embedding unsupported claims in field names. Prefer clear names such as `population_estimate`, `population_moe`, `acs_period`, and `allocation_method` over ambiguous names such as `population` when the statistic is estimated or modeled.