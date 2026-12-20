# Geographic identifier management in Python GIS

## Purpose and scope

Use this guidance to inspect geographic identifier fields, preserve their meaning, match/join tabular and spatial data, and verify derived outputs. It applies across jurisdictions and code systems; it does **not** presume a particular schema, authority, administrative hierarchy, or vintage. Typical tools are pandas and GeoPandas, but the reasoning applies to other Python GIS stacks.

A geographic identifier is a value in a defined namespace, assigned to a geographic entity at some level and often for a particular authority and time. It is not merely a number or label. Codes may be hierarchical, only locally unique, reused or retired, and revised when boundaries change. Names are often nonunique and mutable. Geometry can help check or generate candidate matches but does not itself establish authoritative identity. For example, the US Census describes FIPS codes as nested (county codes unique within states) and distinguishes them from GNIS; that is an example, not a global convention.

## Geographic identity governs identifier management

An identifier is a claim that two records refer to the **same real geographic entity under a defined authority and time**, not merely equal strings. Before joining, determine whether each record denotes a jurisdiction, statistical area, physical feature, service territory, administrative office or historical version. Geographic identity can persist while geometry changes; a code can also be reused or reassigned to a different place.

**Geographic-first decision sequence:** (1) state which entities and periods must be linked for the scientific question; (2) inspect code authority, hierarchy and vintage; (3) compare boundary geometry and source population where meaningful; (4) decide whether the task requires exact same-vintage linkage, temporal change-of-support, parent-child aggregation or historical crosswalk; (5) only then choose normalization, string concatenation, joins or spatial candidate matching.

Identical names or coordinate proximity cannot prove administrative equivalence, while differing codes can still refer to a renamed entity. A successful merge that silently joins the wrong county or a retired geography can manufacture demographic change. Treat split/merged territories and disputed/mixed boundaries as substantive geographic cases requiring documented allocation or explicit unmatched status—not string-cleaning errors.

**Decision record:** intended geographic entity, issuing authority and namespace, geographic level, time/boundary version, expected identity relation, matching evidence, and consequences of unresolved or historical differences.

## Decision process

### 1. Identify what the key means before joining

First specify what geographic entities must be identified or linked for the analytical question, including whether the task assumes stable boundaries, population or administrative authority over time. For each candidate field, determine from metadata and code lists, if possible:

- system/namespace and issuing authority;
- geographic entity type and level (e.g. region, municipality, statistical area);
- jurisdiction and any parent context needed for uniqueness;
- vintage, effective date, or boundary version;
- whether the field is a complete identifier or only a component, display label, or source-specific composite.

Check documentation, schema/field descriptions, original download page, code list, and sample values. Compare examples to an authoritative reference when available. Do not infer that two fields are equivalent just because they have the same name, length, digits, or familiar-looking values. If identity, level, or time context is unresolved, state the uncertainty and limit the claim; descriptive checks can still be useful.

### 2. Preserve identifier values

Treat identifiers as text, even when they contain only digits. Leading zeroes, separators, prefixes, and component boundaries can be meaningful. Keep an untouched raw field and create a separate normalized field only for a documented transformation. Never cast to integer or float to “clean” a key. Do not automatically zero-pad, strip punctuation, trim, change case, Unicode-normalize, or concatenate/split components without a specification. If a transformation is justified, document its rule and check that it does not collapse distinct raw keys.

For CSV, specify types at read time rather than trying to recover values after inference:

```python
import pandas as pd

attrs = pd.read_csv("attributes.csv", dtype={"geo_id": "string"})
# GeoPandas: gdf = geopandas.read_file("areas.gpkg")
# Inspect dtypes and sample IDs; driver capabilities vary by format.
```

For spreadsheet input, verify the cell values and export path: a spreadsheet may already have removed leading zeroes before Python sees the data. GeoPackage is often preferable to shapefile for richer field support, but check actual driver and consumer behavior rather than assuming any format preserves all types identically.

Example safeguards for a *known-approved* normalizer:

```python
raw = attrs["geo_id"].astype("string")
attrs["geo_id_raw"] = raw
# Only if the source specification says surrounding whitespace is accidental:
attrs["geo_id_key"] = raw.str.strip()
# Before using geo_id_key, inspect raw-to-key groups and collisions.
collisions = (attrs.dropna(subset=["geo_id_key"])
              .groupby("geo_id_key")["geo_id_raw"].nunique())
collisions = collisions[collisions > 1]
```

This example is not a universal normalization recipe; `strip()` is inappropriate where whitespace is valid. Compare raw and normalized distinct counts, null counts, and every collision group. Do not fill null identifiers with a shared sentinel, since that can create false matches.

### 3. Choose the match method to fit the evidence

- **Exact key join:** Prefer when both sources document the same identifier system, level, jurisdiction and compatible vintage. Confirm that the key represents the same entity on both sides. Parent identifiers may be required to make locally unique codes globally unique.
- **Authoritative crosswalk:** Prefer when systems or vintages differ and a suitable published crosswalk exists. Check dates, relationship type, direction, one-to-many/many-to-one changes, and any weights. Keep crosswalk source and version in provenance. A changed boundary may have no one-to-one correspondence.
- **Names:** Use for discovery, candidate generation, or corroboration. Normalize names only under explicit rules; retain original names. Resolve duplicates, aliases, transliterations, and historical names against authoritative context; do not silently select the first fuzzy match.
- **Spatial matching:** Use when the intended relationship is spatial (e.g. point-in-area assignment) or to corroborate/candidate-match records, not as a substitute for authoritative code identity. Choose a predicate based on the question: boundary points can match multiple polygons with `intersects`; `within` and `contains` have directional/boundary semantics. Check both CRS and geometries, inspect multiple/no-match cases, and use a suitable projected CRS for distance-based work. GeoPandas spatial operations are planar; a spatial result is a spatial relation, not proof that codes are equivalent.

Keep inferred/candidate matches distinguishable from authoritative matches, and retain ambiguity rather than hiding it. A successful join is not evidence by itself that the key meanings agree.

### 4. Implement joins defensively

Inspect nulls and duplicates on both sides before joining. Decide the expected relationship: one-to-one, many-to-one (many records using one geographic lookup row), one-to-many, or an explicitly modeled many-to-many relation. Duplicate lookup identifiers are not something to solve by arbitrary `drop_duplicates()`; investigate whether the key is incomplete, the geography level differs, or the right side is legitimately repeated.

Pandas can match null keys to each other, unlike typical SQL behavior. Exclude or segregate missing keys unless that matching is intentionally defined. For a left-preserving many-to-one lookup join:

```python
left = observations.copy()
right = areas[["geo_id", "area_name"]].copy()

left["geo_id"] = left["geo_id"].astype("string")
right["geo_id"] = right["geo_id"].astype("string")
left_valid = left[left["geo_id"].notna()]
right_valid = right[right["geo_id"].notna()]

joined = left_valid.merge(
    right_valid, on="geo_id", how="left",
    validate="many_to_one", indicator=True,
)
# Audit: joined["_merge"].value_counts(); inspect left_only keys.
```

This is a pattern, not a complete pipeline: preserve and separately handle left rows with null keys if they must remain in the deliverable. If keys differ by column name, use explicit `left_on`/`right_on`. Use `validate="one_to_one"`, `"one_to_many"`, or `"many_to_one"` to assert intended key uniqueness. `many_to_many` permits the join but does not validate uniqueness; use only when duplication is expected and its effect on row counts/analysis is understood. Use `indicator=True` to audit matched versus unmatched rows. For a GeoDataFrame attribute join, GeoPandas can use `merge` while retaining geometry; verify the geometry column and CRS afterward.
A tested optional utility ships as [`identifier_tools.py`](identifier_tools.py): `merge_checked` performs the null/cardinality-guarded pandas merge and returns the merged frame; `audit_merge` accepts pandas frames (or simple column-to-list dictionaries) and returns a compact JSON-friendly report or error class. The report helper is for diagnostics/tests, not a replacement for retaining the actual merge result. It cannot verify identifier system semantics. Its self-authored checks cover valid many-to-one and composite-key joins, leading-zero retention, null rejection, missing keys, and duplicate lookup keys; no external reference suite was available.

### Geographic plausibility check before accepting matches

Map unmatched, many-to-one, split/merged and cross-vintage records. Inspect a sample of known entities, parent boundaries and administrative changes, not only string uniqueness. If total populations or mapped patterns shift at an identifier change, investigate whether it reflects genuine geographic change, a boundary-crosswalk assumption or a wrong match. Do not repair an apparent key mismatch by guessing a prefix or padding length. A technically one-to-one join is invalid for geographic inference when keys refer to different support, dates or territories.

### 5. Verify the result and communicate limitations

Treat these as essential result checks, tailored to intended cardinality:

- Report raw/normalized missingness, unique-key counts, duplicate keys, normalization collisions, and key overlap.
- Report matched and unmatched records (and distinct keys) on both sides. Explain excluded records; do not conceal them with an inner join.
- Check row count and entity count before/after. A left many-to-one join should not increase left row count; a many-to-many join may multiply rows and needs an explicit explanation.
- Inspect representative matches, including leading-zero and boundary cases, against independent names, parent codes, geometry, or an authority list. Review high-risk/ambiguous records, not just random successful rows.
- Confirm the declared geographic level and vintage are compatible. Check whether geometries correspond to joined identifiers; inspect CRS, null/empty/invalid geometry as relevant. Use `sjoin` only with a deliberate predicate and investigate multiple matches.
- Write to the target format, re-read using the intended driver, and compare identifier values, types, counts, CRS and relevant invariants. Verify in the downstream consumer when practical.

Record sources, system/authority, entity level, vintage, normalization, crosswalk version, join keys/type/cardinality, software versions, counts, unmatched/ambiguous cases, and known limitations. Preserve raw values and keep an audit table for unresolved records. Expected outcome is a traceable result whose matched records have defensible identity, whose failures/ambiguities are visible, and whose key values survive output round-trip—not necessarily a 100% match rate.

## Common failure modes

- **Numeric inference destroys leading zeros:** specify text dtype at ingestion; if already lost, recover only from an authoritative fixed-width schema, never guess.
- **False equivalence across code systems or vintages:** identify namespace and time context; use an authoritative crosswalk, not string surgery.
- **Locally unique code used globally:** include parent geography or use the full documented identifier.
- **Name matching silently resolves duplicates:** create candidates, preserve scores/alternatives, and require independent corroboration.
- **Null-to-null match:** pandas behavior can create spurious joined values; explicitly handle nulls before merge.
- **Join explosion or dropped records:** declare cardinality, use `validate`, indicator, and row-count audits; investigate duplicates/unmatched values.
- **Spatial join interpreted as unique identity:** boundary predicates can yield multiple results; CRS/predicate/geometry quality matter, and spatial relation does not prove code equivalence.
- **Output round-trip changes identifiers:** test the actual format/driver/consumer and retain a text representation plus provenance.

## Assumptions and limits

No country, jurisdiction, code system, or input schema is assumed. References to Census GEOIDs, FIPS, GNIS, pandas and GeoPandas are concrete examples of general principles, not universal standards. Dataset-specific field semantics, code validity, boundary history, authoritative status and legal meaning must be verified from the responsible source. No automatic fuzzy-matching threshold, fixed format, or universal normalization is recommended. The research checked current pandas merge and GeoPandas spatial-join documentation plus US Census identifier guidance; broader jurisdiction-specific authorities and file-driver edge cases were not exhaustively researched. This skill has not been independently benchmarked against external evaluation tasks.

## Decision rules and supporting evidence

### establish-geography-before-equating

When: An identifier field is proposed as a join key or appears to encode geography.

Action: Establish the geographic identity and relationship the task requires (same real area, administrative successor, parent-child geography or change-of-support) before treating codes as matching data. Verify code namespace, entity type and level, parent jurisdiction, issuing authority and effective vintage from documentation; inspect geographic consequences of splits, mergers or code reuse. Treat similarly formatted identifiers as distinct unless an authoritative specification or crosswalk establishes equivalence. Record unresolved items and avoid asserting temporal/legal equivalence.

Limits: Census GEOID/FIPS/GNIS are examples, not universal identifiers; some code components are only unique within parent areas and systems differ in assignment methodology.

Check: Inspect source metadata, code lists, entity level, jurisdiction, and vintage. Compare representative identifiers and names/geometry to the documented authority. Test uniqueness only at the declared level and flag unresolved system/version.

Sources: [Understanding Geographic Identifiers (GEOIDs)](https://census.gov/programs-surveys/geography/guidance/geo-identifiers.html), [Understanding Geographic Identifiers (GEOIDs)](https://census.gov/programs-surveys/geography/guidance/geo-identifiers.html)

### preserve-identifiers-as-text

When: Loading or normalizing geographic identifiers from CSV, Excel, shapefile, GeoPackage, database, or another source.

Action: Represent identifiers as strings; preserve an untouched raw field and make a separately named normalized key only for documented, system-specific transformations. Do not numeric-cast, pad, strip punctuation, casefold, Unicode-normalize, or remove whitespace unless the specification confirms it is safe. Compare distinct values and detect normalization collisions before joining.

Limits: Trimming known accidental whitespace may be appropriate but must be explicit. Padding is valid only when the authoritative schema defines fixed width and no other representation semantics are lost. Some file formats or spreadsheet software may already have altered identifiers before Python reads them.

Check: Read representative values with explicit string dtype where supported; inspect leading zeros and missingness. Compare raw and normalized nunique counts; group raw values by normalized key and investigate every many-to-one collision. Verify key format against the code list.

Sources: [Understanding Geographic Identifiers (GEOIDs)](https://census.gov/programs-surveys/geography/guidance/geo-identifiers.html)

### select-match-evidence

When: The target records have different key formats, code vintages, or no shared exact identifier.

Action: Prefer a documented authoritative crosswalk when code systems or vintages differ. Use exact joins only after establishing common namespace, level, vintage, and key semantics. Use names for candidate generation or corroboration, not silent authoritative assignment. Use spatial predicates only when spatial relation is the intended criterion or as a candidate check; inspect boundary/multiple-match cases and keep spatially inferred matches distinct from authoritative code matches.

Limits: No geometry predicate generally proves identifier equivalence; spatial joins may be many-to-many, depend on CRS/geometry quality and predicate, and GeoPandas operations are planar. Crosswalks can be many-to-many or time dependent; preserve their provenance and match weights/relationship types.

Check: Record the selected method and its authority. For exact keys, check overlap and uniqueness/cardinality. For crosswalks, inspect relationship type and effective dates. For name/spatial candidates, retain ambiguity and validate independently with geography/attributes; do not auto-resolve tied candidates.

Sources: [Understanding Geographic Identifiers (GEOIDs)](https://census.gov/programs-surveys/geography/guidance/geo-identifiers.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### guard-and-audit-merges

When: Performing a pandas or GeoPandas attribute join using geographic identifiers.

Action: Exclude or explicitly segregate null join keys before merging; use pandas merge(validate=...) to assert intended cardinality and indicator=True (or named indicator) to audit matched/left-only/right-only records. Compare result row counts and distinct entity counts with expectations; inspect duplicate keys and report both-side unmatched keys rather than hiding them via inner joins.

Limits: Pandas matches null keys to null keys unlike typical SQL semantics; validation checks key cardinality but cannot establish geographic correctness. many_to_many is permitted without a uniqueness check. Choose join type/cardinality based on data model, not convenience.

Check: For a left-preserving m:1 join, confirm output rows equal left input rows, indicator counts are plausible, right-side keys are unique, nulls were not accidentally matched, and sample joined names/geometries agree with an independent source. Quantify and investigate unmatched records.

Sources: [pandas 3.1.0 documentation](http://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html), [pandas 3.1.0 documentation](http://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html), [pandas 3.1.0 documentation](http://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)

### reproducible-io-and-provenance

When: Building a repeatable identifier workflow or delivering derived GIS data.

Action: Use explicit input field types where possible; keep identifiers in text columns and retain source values. Record source, authority, system/level, vintage, normalization steps, crosswalk provenance, software versions, join keys/cardinality, and match/unmatched counts. Save derived datasets with stable identifier fields and reread outputs to confirm values/dtypes and core invariants.

Limits: Format drivers may impose field-name/width/type constraints or coerce fields; file writing does not guarantee all consumers preserve text identically. Validate the actual target format and consumer, especially CSV/spreadsheets and shapefile limitations.

Check: Round-trip read the delivered file using the intended driver/engine; compare identifier strings and counts with in-memory output, check nulls/duplicates/cardinality, geometry CRS/validity where relevant, and retain a concise provenance log.

Sources: [pandas 3.1.0 documentation](http://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Broad, system-agnostic guidance; authority, identifier semantics, vintages, and crosswalks remain dataset- and jurisdiction-specific.
- Self-authored checks cover the included pandas join helper only; no independently supplied reference suite, external evaluation, or comparative effectiveness test was available.
- No exhaustive compatibility testing across GeoPandas, GDAL/OGR drivers, spreadsheet software, or output formats was performed.
- Census guidance is a US-specific example and must not be generalized as a universal code standard.
