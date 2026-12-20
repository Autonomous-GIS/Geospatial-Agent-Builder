# Geographic Identifier Management for Python GIS

## Purpose

Manage, validate, reconcile, and join geographic identifiers in Python GIS workflows. Preserve identifier meaning and provenance, prevent silent mismatches, and make geographic joins reproducible across datasets, jurisdictions, and time periods.

Use this skill when working with identifiers such as:

- Country, subdivision, and local-government codes
- Census geographies and GEOIDs
- Postal codes, place codes, and statistical-area codes
- Gazetteer identifiers, such as GeoNames IDs
- Parcel, tract, district, or service-area IDs
- Spatial-index identifiers, such as H3 or geohash
- Crosswalks between geographic systems or vintages

## Core principles

1. **An identifier is not a coordinate.** A code names or references a geographic entity; it does not by itself describe a location or boundary.
2. **Treat identifiers as strings by default.** Numeric conversion can remove leading zeros, change precision, or make distinct identifiers indistinguishable.
3. **Identify the namespace.** A value such as `001` is not meaningful without its code system, jurisdiction, level, and often year or vintage.
4. **Preserve source values and provenance.** Keep raw IDs alongside canonical IDs and record how mappings were produced.
5. **Do not assume geographic IDs are permanent.** Boundaries, code systems, and entity relationships can change over time.
6. **Make joins explicit and auditable.** Check key uniqueness, match rates, unmatched records, and merge cardinality.
7. **Use crosswalks for changed or incompatible geographies.** Do not invent equivalence from similar names or geometries.
8. **Validate the resulting geography, not just the code format.** A syntactically valid ID may still refer to the wrong place or vintage.

## Key concepts

### Identifier components

A usable geographic key often consists of more than one field:

- **Namespace or authority:** for example, ISO, a national statistics agency, a postal authority, or a local system
- **Geographic level:** country, state, county, tract, parcel, and so on
- **Jurisdiction:** where the code is defined
- **Code value:** the literal identifier
- **Vintage or effective date:** the geography or code-system version
- **Source and provenance:** where the value came from and any transformations applied

Prefer a documented compound key over a bare code when values may repeat across systems or levels.

### Identifiers versus attributes

Names, abbreviations, postal codes, and coordinates may be useful for discovery or validation, but they are not automatically stable identifiers:

- Names can vary in spelling, language, punctuation, or administrative status.
- Postal codes may cover non-contiguous areas, change over time, or fail to align with administrative boundaries.
- Coordinates describe locations and may be affected by geocoding, accuracy, and CRS.
- Spatial indexes identify cells under a particular scheme and resolution; they are not interchangeable with administrative units.

### Geographic vintage and time

Record the vintage or effective period when relevant. A code may be reused, retired, split, merged, or redefined. When combining datasets, confirm that both the identifier and the boundary definition refer to compatible vintages.

### Canonicalization

Canonicalization converts source values into a consistent representation under documented rules. It may include trimming whitespace, Unicode normalization, case normalization, or applying a published mapping table.

Canonicalization must not change meaning. Do not:

- Convert codes to numbers.
- Apply `zfill()` without a documented fixed width.
- Remove punctuation or leading characters unless the relevant code-system specification permits it.
- Treat similar names as equivalent without a verified reference or review.

## Recommended workflow

### 1. Inventory the sources

For each dataset, record:

- Source organization and dataset name
- Geographic identifier field(s)
- Identifier system and geographic level
- Jurisdiction and vintage
- Expected format, length, and allowed values
- Whether IDs are expected to be unique in the dataset
- Boundary source and CRS, if geometry is present
- License, retrieval date, and relevant documentation

If the identifier system is unknown, do not guess. Inspect metadata, data dictionaries, source documentation, and representative values before joining.

### 2. Preserve raw values and normalize carefully

Keep the original field. Create a separate canonical field using explicit, source-specific rules. Use pandas’ nullable string dtype to retain text and missing values.

```python
import pandas as pd
import unicodedata

def normalize_code(series: pd.Series) -> pd.Series:
    """Conservative text normalization; does not alter code punctuation or width."""
    result = series.astype("string").str.strip()
    return result.map(
        lambda value: (
            unicodedata.normalize("NFC", value)
            if pd.notna(value)
            else pd.NA
        )
    ).astype("string")

df["id_raw"] = df["geographic_id"]
df["id_canonical"] = normalize_code(df["id_raw"])
```

Apply upper- or lower-casing only if the code-system specification says case is insignificant. Apply fixed-width padding only when the authoritative specification defines that width and the source values are known to be incomplete.

### 3. Define the key

Use a single ID only if its namespace, level, jurisdiction, and vintage are unambiguous in the dataset. Otherwise, use a compound key or add the missing context as separate columns.

```python
key_columns = ["id_system", "geo_level", "jurisdiction", "vintage", "id_canonical"]
```

A compound key can be represented by multiple columns; this is often safer than concatenating them. If a single serialized key is required, use an unambiguous encoding and document it.

### 4. Validate format and uniqueness

Validate only rules supported by the relevant code-system documentation. Check nulls, duplicates, unexpected values, and duplicate keys at the intended grain.

```python
def key_quality_report(frame: pd.DataFrame, keys: list[str]) -> dict:
    missing = frame[keys].isna().any(axis=1)
    duplicate = frame.duplicated(keys, keep=False)

    return {
        "rows": len(frame),
        "rows_with_missing_key": int(missing.sum()),
        "rows_with_duplicate_key": int(duplicate.sum()),
        "duplicate_examples": frame.loc[duplicate, keys].head(10),
    }
```

A repeated ID is not always an error. For example, a table may contain multiple observations per geography, year, or category. Define the expected grain before enforcing uniqueness.

For a reference table intended to contain one row per geographic entity:

```python
duplicates = reference.duplicated(key_columns, keep=False)
if duplicates.any():
    raise ValueError(
        "Reference keys are not unique. Inspect duplicate records before joining."
    )
```

### 5. Join with explicit cardinality and match checks

Use pandas merge validation to state the expected relationship. Select the appropriate validation mode based on the actual table grain:

- `one_to_one`: each key occurs once in both tables
- `many_to_one`: many records map to one reference geography
- `one_to_many`: one source record maps to multiple target records
- `many_to_many`: use only when the relationship is intentional and separately controlled

```python
joined = observations.merge(
    reference,
    on=key_columns,
    how="left",
    validate="many_to_one",
    indicator=True,
)

unmatched = joined.loc[joined["_merge"] == "left_only", key_columns]
match_rate = (joined["_merge"] == "both").mean()

print(f"Reference match rate: {match_rate:.1%}")
```

Report unmatched IDs, do not silently drop them. Review unmatched examples and determine whether they arise from missing values, formatting, incompatible vintages, different namespaces, retired codes, or genuine data errors.

### 6. Reconcile different systems or vintages

Use an authoritative crosswalk when IDs come from different systems or geographic vintages. A crosswalk should specify at least:

- Source system, geography level, jurisdiction, and vintage
- Target system, geography level, jurisdiction, and vintage
- Source and target IDs
- Relationship type or allocation method
- Weight definition, if weights are used
- Source, publication date, and documentation

Do not assume that a crosswalk is one-to-one. It may represent splits, mergers, boundary changes, or many-to-many relationships.

When weights are supplied, confirm their meaning. A weight may represent population, area, housing units, or another measure; it is not automatically a general-purpose allocation fraction.

```python
# Example: verify a fraction-based crosswalk at the source geography grain.
# Use this check only if the documentation says weights should sum to 1
# for every source key.
weight_totals = crosswalk.groupby(source_key_columns)["weight"].sum()

if not weight_totals.between(0.999, 1.001).all():
    raise ValueError("Crosswalk weights do not sum to 1 within tolerance.")
```

Choose a tolerance appropriate to the documented precision. If weights are not intended to sum to one, validate against the published specification instead.

### 7. Use spatial matching only as a controlled fallback

A spatial join can help identify candidate correspondences when identifiers are missing or incompatible, but it does not establish authoritative ID equivalence. Before using geometry:

- Confirm both layers have valid geometries and compatible CRS.
- Choose a predicate that matches the question (`within`, `intersects`, or another justified relation).
- Check boundary cases and one-to-many matches.
- Apply a documented assignment rule if a feature matches multiple areas.
- Record the method and its limitations.

Spatial assignment can differ from an official crosswalk, especially for boundaries, slivers, multipart features, population allocation, and historical geographies.

## Python implementation guidance

### Reading identifier fields safely

Prevent software from inferring codes as integers. For CSV input, specify identifier columns as strings:

```python
df = pd.read_csv(
    "input.csv",
    dtype={"geographic_id": "string"},
    keep_default_na=True,
)
```

For formats with an established schema, inspect the schema after reading. Do not assume that a file writer or database has preserved leading zeros or field width.

### Building a reusable reference table

Maintain one row per entity at the reference table’s documented grain. Useful fields include:

```text
id_system
geo_level
jurisdiction
vintage
id_raw
id_canonical
official_name
valid_from
valid_to
source
source_url
retrieved_at
normalization_rule
```

Add aliases or alternative IDs in a separate mapping table when one entity can have multiple names or identifiers. Avoid overwriting the canonical ID with an alias.

### Managing temporal changes

Represent historical and current IDs explicitly rather than replacing old codes in place. Where possible, use effective dates or vintage fields. Record whether a relationship is:

- Stable identity
- Rename or code change
- Split
- Merge
- Boundary adjustment
- Approximate or model-based correspondence

Do not infer continuity solely because two records share a name.

### Working with GeoPandas

Geographic identifiers are attributes; CRS is a separate property of the geometry. Confirm both independently.

```python
import geopandas as gpd

areas = gpd.read_file("areas.gpkg")
if areas.crs is None:
    raise ValueError("Layer has no CRS metadata; resolve CRS before spatial analysis.")

# Reproject only when a known source CRS is defined.
areas_projected = areas.to_crs("EPSG:XXXX")
```

Replace `EPSG:XXXX` with a CRS appropriate to the area and operation. Assigning a CRS (`set_crs`) declares what existing coordinates mean; reprojecting (`to_crs`) transforms coordinates. Do not use either to guess an unknown CRS.

### Avoid fragile joins

- Do not join on display names when an authoritative ID is available.
- Do not use `astype(int)` on geographic codes.
- Do not silently remove duplicate rows to force a merge.
- Do not use `drop_duplicates()` until the expected grain and duplicate cause are understood.
- Do not assume a left join’s row count proves correctness; many-to-many joins can multiply rows.
- Do not treat missing identifiers as a shared matchable value.
- Do not coerce unmatched values to the nearest name, code, or geometry without recording the method and reviewing the result.

## Common errors and remedies

| Error | Why it happens | Remedy |
|---|---|---|
| Leading zeros disappear | IDs were read or stored as numbers | Read and store as strings; recover zeros only from a documented format |
| Valid codes fail to join | Whitespace, case, Unicode, or punctuation differs | Compare raw values; apply documented normalization and preserve originals |
| Duplicate rows appear after a merge | The join key is not unique on one or both sides | Check table grain and cardinality; resolve or model one-to-many relationships explicitly |
| Some records do not match | Different systems, vintages, levels, or retired codes | Check metadata and use a valid crosswalk; report unresolved records |
| Similar names are matched incorrectly | Names are not stable unique identifiers | Use authoritative IDs; treat name matching as candidate generation requiring review |
| A spatial join returns multiple areas | Features cross boundaries, touch edges, or geometry overlaps | Inspect matches, choose a justified rule, and document ambiguity |
| Codes look valid but identify the wrong place | Namespace or jurisdiction is missing | Include system, level, jurisdiction, and vintage in the key |
| Old and new IDs are treated as equivalent | Geographic change was ignored | Use vintage-aware reference data and a documented crosswalk |
| Geometry operations produce misleading results | CRS is missing or inappropriate | Verify CRS metadata and use an appropriate projected CRS where required |

## Assumptions and decision rules

- The identifier’s governing system can be identified from documentation or source metadata. If not, pause reconciliation and mark the system as unknown.
- Any fixed-width or character-normalization rule is supported by an authoritative specification.
- Uniqueness is assessed at an explicitly stated table grain, not assumed for every dataset.
- Crosswalk weights are interpreted only according to their published definition.
- A geometry-based match is considered a spatial assignment, not proof of official identifier equivalence.
- When authoritative sources disagree, preserve the source values, document the conflict, and avoid silently choosing one.

## Expected outcomes

A successful identifier-management task should produce:

1. A documented key definition, including namespace and relevant geographic context.
2. Raw identifier values preserved alongside canonical values.
3. A reproducible normalization or mapping procedure.
4. Validation results for nulls, format, duplicates, and uniqueness at the intended grain.
5. A join or crosswalk with declared cardinality and reported match statistics.
6. A reviewable list of unmatched, ambiguous, or changed identifiers.
7. Provenance sufficient for another analyst to reproduce and audit the result.

## Verification checklist

Before delivering results, verify the following:

### Schema and representation

- [ ] Identifier columns are stored as strings where appropriate.
- [ ] Leading zeros and other significant characters are preserved.
- [ ] Canonicalization rules are documented and do not exceed the code-system specification.
- [ ] The key includes enough context to distinguish namespaces, levels, jurisdictions, and vintages.

### Integrity

- [ ] Missing keys are counted and handled intentionally.
- [ ] Duplicates have been evaluated against the expected grain.
- [ ] Reference-table uniqueness is enforced where required.
- [ ] Merge cardinality is declared and passes validation.
- [ ] Join row counts are compared before and after the merge.
- [ ] Unmatched IDs and match rate are reported.

### Geographic meaning

- [ ] Source and target vintages are compatible or connected by a documented crosswalk.
- [ ] Crosswalk relationship types and weight semantics are understood.
- [ ] Geometry-based assignments use valid geometries and known CRS.
- [ ] Ambiguous spatial matches and boundary cases are reviewed.
- [ ] A sample of matched IDs is checked against an authoritative reference or map.

### Reproducibility

- [ ] Source names, retrieval dates, and references are recorded.
- [ ] Transformations are scripted rather than performed only by hand.
- [ ] Warnings, exceptions, and unresolved cases are retained in the output or log.
- [ ] The final output includes enough metadata to reconstruct the key and its provenance.

A join that runs without error is not sufficient evidence of correctness. Correctness requires that the key definition, geography, vintage, relationship, and resulting match behavior all agree with the intended use.