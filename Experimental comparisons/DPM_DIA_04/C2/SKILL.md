# Geospatial identifier validation with Python

## Purpose and scope

Use this guide when assessing whether fields in tabular or vector GIS data can safely identify, reference, join, or support geocoding of features. A field that looks like a code is not thereby a valid identifier. Validation has distinct layers: (1) semantics and intended use, (2) value preservation and format, (3) constraints such as nulls, uniqueness and domain membership, (4) relation to a versioned reference dataset, and optionally (5) spatial consistency. Report each layer separately.

Assume Python tools such as pandas and GeoPandas may be available. No dataset, identifier system, schema, or intended operation is specified here. Never invent a standard, fixed length, regex, code list, uniqueness requirement, or geography vintage. If necessary information is missing, state the assumption and give descriptive findings while marking standards-dependent claims “not tested” or “indeterminate.” This guide does not establish positional accuracy, repair geometries, or perform geocoding by itself.

## Geographic identity determines identifier validity

**An identifier is valid for a purpose only if it identifies the intended real geographic entity within the correct authority, spatial support and time.** Syntactic validity and uniqueness do not prove geographic equivalence. Start with whether a code denotes a current municipality, a census reporting polygon, a facility, a historical administrative unit or an entity within a parent namespace. A code can be valid in two vintages yet refer to changed boundaries, and the same name can describe entirely different spatial units.

Use this order before a format or join check: (1) define the geographic question and which entities must be compared; (2) establish authoritative namespace, hierarchy, jurisdiction, effective date and boundary/feature version; (3) decide if the operation requires exact same-vintage identity, successor/predecessor mapping, containment or a documented change-of-support crosswalk; (4) test textual/code constraints and join cardinality only after those scientific relationships are defined; (5) map and investigate mismatches and changed geography before calling a key wrong.

A clean one-to-one merge is **not** evidence that values were attached to the right places. If identifiers change at a border or between population releases, investigate whether a split, merge, renamed territory, differing parent code or a truly erroneous record explains the difference. Do not manufacture equivalence by padding, truncating, fuzzy naming or copying a nearby geometry. Return "unresolved geographic identity" where records cannot be matched authoritatively.

**Required result:** intended geographic entity/support, time/authority, code specification, identity relation, evidence for matching and limitations for subsequent geographic inference.

## Key concepts and decisions

### 1. Establish the identifier contract before testing format

Clarify the source field(s), identifier family and version, intended operation, scope, temporal/geographic vintage, authoritative specification, and expected join cardinality. Determine whether the key is globally unique, unique only within a collection/parent/area/vintage, or not intended to be unique (e.g. a repeated category). If scope is composite, test the full composite key, not one component in isolation. A URI or API feature ID, a postal code, an administrative code, a parcel number, and a dataset-local row ID have different semantics. OGC API Features Core, for example, describes feature IDs as local identifiers and only requires a unique feature URI in its core; this is not a rule for unrelated identifier systems.

If there is no trustworthy contract, limit conclusions to observable facts such as “3 null values” or “these strings duplicate within this file.” Do not claim that an identifier is valid in a jurisdiction or authoritative system. A reference code list must match the relevant scope and vintage; an unmatched value can mean invalid data, incomplete coverage, a retired code, or a vintage mismatch.

### 2. Preserve values at ingestion; normalize only under a stated rule

Identifiers are labels, not measurements. Read likely key columns as strings as early as possible. For CSV, for example:

```python
import pandas as pd

df = pd.read_csv(
    "records.csv",
    dtype={"area_code": "string"},
    # Configure na_values / keep_default_na deliberately if literal tokens
    # such as "NA" can be legitimate identifiers.
)
```

Pandas documents `dtype` and `na_values` as relevant to preserving/interpreting values; specified `converters` take precedence over `dtype`, so inspect parser options rather than assuming both are applied. On Excel, database, GeoPackage, GeoParquet, shapefile, or other formats, inspect source schema and reader/driver behavior. Once an upstream spreadsheet or numeric conversion has removed leading zeros, string-casting cannot reconstruct them reliably.

Keep original values unchanged and create a separate comparison/normalized field only when the identifier specification permits the transformation. Do not automatically cast to integer, zero-pad, lowercase/uppercase, trim whitespace, remove punctuation, or Unicode-normalize. Such steps can destroy meaningful characters or collapse distinct identifiers. Test normalization for collisions (`"0012"` and `"12"`, or case variants), count changed values, and retain a reversible audit trail where possible. Configure missing-value handling deliberately: the string `"NA"` may be a real code in some systems, whereas blank text may be missing by contract.

### 3. Test separate constraints; do not conflate “valid” with “unique”

Typical checks, enabled only when appropriate, include:

- Presence: null/blank values and their count.
- Structural form: type and an authoritative pattern/check digit/length rule, when specified. Use `fullmatch` for whole-value regex checks, but a regex only proves conformance to that regex.
- Domain: membership in an authoritative enumerated list or versioned reference table.
- Uniqueness: duplicate values at the declared scope; include parent/vintage fields in composite keys where appropriate. Repetition may be valid in observation/fact tables.
- Relationship/cardinality: every expected record matches; reference keys are unique if many-to-one is expected; unmatched keys and duplicate-induced fan-out are inspected.
- Spatial context (optional): location or area consistency against appropriate reference geometries; this is separate from string validity and referential integrity.

Pandas example for a many-records-to-one-reference join:

```python
# Exclude null keys from the match: pandas can match null join keys to null join keys.
left_nonnull = records.loc[records["area_code"].notna()].copy()
ref_nonnull = areas.loc[areas["area_code"].notna()].copy()

joined = left_nonnull.merge(
    ref_nonnull[["area_code", "name"]],
    on="area_code",
    how="left",
    validate="many_to_one",  # asserts keys are unique on the right
    indicator=True,
)
unmatched = joined.loc[joined["_merge"] == "left_only"]
```

Choose `validate` from the intended relation (`one_to_one`, `one_to_many`, or `many_to_one`). `many_to_many` permits a join but does not verify uniqueness/cardinality. Use `indicator=True` to distinguish matched and unmatched records. Keep null keys separate: pandas merge semantics match null keys to each other, unlike ordinary SQL, which can make a naïve referential check look successful. Before joining, verify key dtypes and normalization rules agree. Compare pre/post row counts, investigate fan-out, and use stable source row IDs to map failures back to inputs. A successful merge is not proof that similarly spelled values have the same meaning.

### 4. Apply spatial checks only if the question requires them

An attribute-key join is not the same as a spatial join. If checking whether IDs align with a feature's location, select an authoritative reference geometry set for the correct boundary vintage and scope. Check known CRS metadata on both inputs before spatial operations. Use `to_crs()` to transform coordinates from a known CRS; `set_crs()` assigns/overrides CRS interpretation and does not transform coordinates. Never invent a CRS based only on plausible-looking extents.

GeoPandas `sjoin` defaults to `predicate="intersects"`, which can be inappropriate for points on polygon boundaries, overlapping polygons, or nonmatching feature types. Choose a predicate (`within`, `contains`, `intersects`, etc.) consistent with the geometry relation; available predicates depend on the spatial index (`gdf.sindex.valid_query_predicates`). For multiple conditions, GeoPandas supports `on_attribute` as an additional exact attribute match restriction in versions that expose it. Inspect zero/multiple matches, boundary cases, overlaps, missing/empty/invalid geometries, and reference vintage before interpreting a result. Spatial overlap alone does not prove identifier equivalence.

### 5. Produce a reproducible, qualified result

Return per-rule statuses, not an unexplained binary “valid.” Include field(s), purpose, source/schema, identifier standard and version (or that it is unknown), reference source/vintage, tested rows/denominators, missing/invalid/duplicate/unmatched/multiple-match counts, a small privacy-conscious sample of offending records, normalization choices, software versions where API behavior matters, and checks not performed. Separate:

- **Pass**: a declared rule was tested and satisfied over stated coverage.
- **Fail**: a declared rule was tested and violations found.
- **Warning**: a likely issue or ambiguity needs review.
- **Not tested / indeterminate**: required standard, coverage, or metadata is unavailable.

A zero-error result only means no violations were observed for the tested rules and records. It does not establish semantic validity, reference completeness, correct vintage, or real-world positional accuracy.

## Implementation pattern

Start with a non-destructive inventory: `df[field].dtype`, null count, sample raw values (`repr` can reveal whitespace), distinct count, and duplicate rows. Do not use `astype(int)` to “clean” codes. Use pandas nullable string dtype at load when appropriate. For a declared code list, build a reference set from the correct vintage, explicitly handle duplicate reference codes and nulls, then use membership or an audited merge. For scoped uniqueness, group by the entire composite key. Keep row identifiers to report offending records.

An optional tiny standard-library helper is included at `helpers/identifier_audit.py`; it provides generic missing/duplicate/regex diagnostics but cannot know identifier semantics or replace pandas/GeoPandas checks. It treats only `None`, float NaN, and empty string as missing, and expects scalar hashable values. Extend missing detection explicitly for pandas `pd.NA`, NumPy NaN, sentinels, or domain-specific blank rules rather than silently guessing.

## Common failure modes and expected outcomes

- **Numeric inference removes leading zeroes** → restore from authoritative source if possible; do not fabricate padding absent a specification.
- **“Looks like a ZIP/code/ID” becomes an assumed standard** → report shape only, or obtain the correct specification and vintage.
- **Global uniqueness imposed on local IDs** → include namespace, parent, collection, geography, or vintage where the contract requires it.
- **Duplicates in observations called invalid** → determine expected relationship/cardinality first; duplicate reference keys are the more direct risk for many-to-one joins.
- **Nulls accidentally join each other** → separate null keys before pandas merge and report them explicitly.
- **Normalization collapses distinct values** → retain raw values and check normalization collisions before using normalized keys.
- **Unmatched keys automatically called invalid** → investigate reference coverage, retired codes, time period, and spelling; state what the reference can establish.
- **Spatial default predicate/CRS assumed safe** → select predicate and establish CRS before comparing; inspect boundary/multiple matches.
- **A clean check described as universal validity** → state tested assertions and limits, not a stronger claim.

Expected result is an auditable, purpose-specific assessment: reproducible counts and examples for checks that can be established, a defensible match/cardinality analysis where relevant, and explicit unknowns where authoritative information is missing.

### Geographic identity and spatial contradiction checks

Inspect representative keys where boundary vintages differ, jurisdictions split or merge, a local code appears under multiple parents, or a point crosses an administrative boundary because of geocoding accuracy. Plot unresolved or surprising matches against authoritative locations where available. Reconcile counts or attributes by parent area and examine whether suspicious maps follow code-vintage boundaries. Treat a geography change as a substantive issue requiring an official crosswalk or qualified noncomparison, not merely a string-cleaning failure. State which records were tested structurally versus geographically and which authoritative evidence was unavailable.

## Verification checklist

1. Confirm the contract and that the chosen checks match the intended operation.
2. Re-open source data with ID columns preserved as text; test leading zeros and literal missing-like tokens.
3. Check raw-versus-normalized differences and collision counts; never overwrite source values.
4. Verify null, pattern, domain, duplicate, and referential-integrity checks independently with known positive and negative examples.
5. Test cardinality with a deliberately duplicated reference key; ensure the declared merge validation fails rather than silently multiplying records.
6. Exclude null join keys and test that nulls cannot count as valid matches.
7. Check before/after row counts and identify unmatched and multiply matched records.
8. If spatial checks are required, inspect CRS metadata, use appropriate transformations/predicate, and review known boundary/overlap examples.
9. Reproduce reported counts from inputs and configuration; label every unsupported rule not tested.

## Evidence and implementation basis

The guidance follows official pandas `read_csv` behavior for `dtype`/`converters`, pandas `DataFrame.merge` behavior for null-key matching, indicators, and cardinality validation, GeoPandas `sjoin` predicate/on-attribute documentation, GeoPandas CRS guidance, and OGC API Features Core as a system-specific example of local identifier scope. Consult current documentation matching installed versions. These references support API behavior and the named standard example; they do not substitute for the identifier specification applicable to a future dataset.

Build limitation: no actual GIS dataset or identifier contract was supplied; the included helper is generic and has only local self-authored tests, not independent validation or comparison against a separate benchmark.

## Decision rules and supporting evidence

### define_authoritative_contract

When: Before declaring an identifier valid for a join, reference, geocoding, or API use, especially when format, scope, version, or cardinality is unspecified.

Action: First identify the geographic entities the analysis needs to equate, including whether they share spatial support, parent jurisdiction, period and boundary history. Establish the named identifier system, issuing authority and vintage from documentation; only then choose format, uniqueness, domain and matching checks that correspond to that real geographic relationship. If unavailable, report only generic observed properties and mark standards-dependent checks indeterminate; do not infer a standard from example values.

Limits: This rule does not prescribe universal syntax, length, uniqueness scope, or authoritative source. OGC API Features is one API-specific example; do not generalize it to other identifier classes.

Check: Trace every format/domain/uniqueness assertion in the result to the named specification and version; label any ungrounded rule as an assumption or not tested.

Sources: [OGC API - Features - Part 1: Core](https://docs.ogc.org/is/17-069r3/17-069r3.html)

### preserve_raw_identifier_values

When: When loading, comparing, or normalizing key fields—especially codes that may contain leading zeros or literal strings resembling missing values.

Action: Load identifier columns as strings at source when possible; configure missing-token parsing deliberately. Keep immutable raw values and create a separate normalized key only for explicitly documented transformations. Do not cast to integer, zero-pad, change case, strip punctuation, or Unicode-normalize unless the identifier specification declares the transformation semantics.

Limits: String ingestion cannot recover characters already discarded upstream (e.g., spreadsheet numeric coercion). For non-CSV sources inspect schema and driver behavior; test a round-trip in the intended storage format.

Check: Compare raw/normalized outputs for leading-zero, blanks, whitespace, case, punctuation, Unicode, and missing-token examples; show changed-value counts and inspect collisions introduced by normalization.

Sources: [pandas 3.0.6 documentation](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)

### test_constraints_separately

When: When determining whether a field can support the stated join/reference operation or when duplicates/nulls/unmatched values are present.

Action: Separate tests for missing values, format/domain validity, uniqueness at declared scope, and referential integrity. Choose uniqueness at the correct key scope (possibly composite or parent/vintage-qualified). For pandas merges, specify validate= according to intended cardinality and inspect indicator output on a left/full join; exclude null keys from matching and report them separately.

Limits: Many-to-many can be legitimate for some operations and pandas validate='many_to_many' does not test cardinality. Duplicate identifiers in an observation table are not automatically an error. A left-table record absent from an incomplete/out-of-vintage reference is unmatched, not automatically malformed.

Check: Report tested rows and per-check counts; use a synthetic duplicate, null, unmatched-key, and composite-key example to ensure each intended condition is detected without conflating the checks.

Sources: [pandas 3.1.0 documentation](http://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html), [pandas 3.1.0 documentation](http://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)

### separate_spatial_crosschecks

When: When identifier validity also requires consistency with an authoritative geography, feature geometry, or spatially scoped reference.

Action: Use a scoped, dated authoritative reference and distinguish attribute-key joins from geometric spatial joins. For GeoPandas sjoin, select and justify the predicate (not blindly default to intersects), check match cardinality and boundaries/overlaps, and verify CRS metadata before spatial comparisons. Use to_crs to transform known CRS; use set_crs only when assigning verified missing CRS metadata, never as a coordinate conversion.

Limits: Spatial intersection does not prove two IDs denote the same entity, and syntactically valid identifiers may describe historical boundaries. Spatial tests can be ambiguous at shared borders, overlapping polygons, multipart features, or uncertain positional accuracy. Geometry/CRS validity is a separate check from ID syntax.

Check: Record reference source/vintage, CRS of both inputs, predicate and expected cardinality; inspect unmatched and multiply matched IDs and spot-check geometries/locations against known cases.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### report_auditable_findings

When: Whenever returning a validation result, especially if no named identifier standard/reference or full coverage is available.

Action: Report validity per checked rule rather than a single unqualified pass: field and purpose; source/schema and software versions as relevant; raw and normalized policy; specification/reference vintage; tested and untested constraints; tested denominators; counts and examples of failures/unmatched/multiple matches; and limitations. Use pass/fail/warning/not tested status tied to explicit criteria.

Limits: A high match rate or zero observed violations does not prove semantic or positional correctness, especially with incomplete reference coverage. Do not hide dropped/null records or silently repair values.

Check: A reviewer should be able to reproduce each reported count from retained inputs/configuration and identify which claims are specification-based versus data-derived.

Sources: [pandas 3.1.0 documentation](http://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- No dataset or identifier specification was supplied; the skill provides generic procedure, not a validation conclusion for any particular data.
- Uniqueness, regex, domain, scope, and normalization rules must come from the applicable named system/version; no universal identifier format is prescribed.
- The optional helper handles only None, empty strings, and Python float NaN as missing and expects scalar hashable values; adapt explicitly for pandas/NumPy missing sentinels and domain-specific rules.
- Checks are self-authored unit cases plus manual edge smoke checks; no independently supplied reference suite or unseen-task evaluation was available.
- Documentation supports named API behavior and a system-specific OGC example; it does not establish correctness for other identifier systems or authoritative geographies.
