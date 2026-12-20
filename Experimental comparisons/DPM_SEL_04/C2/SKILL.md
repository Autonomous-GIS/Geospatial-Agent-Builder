# Census data completeness assessment with Python GIS

## Purpose and scope

Use this skill to audit whether a census-derived table or geospatial layer contains the expected geographic records, usable values in selected attributes, and usable geometries/joins for a stated analytical purpose. It is a descriptive quality assessment—not a method for measuring census undercount, accuracy, representativeness, or overall fitness without requirements. The census program, jurisdiction, geography, vintage, and input schema are task-specific; discover them before computing scores. Examples use pandas/GeoPandas concepts, not a fixed schema.

**Core rule:** completeness has several distinct dimensions. Keep them separate:

1. **Geographic-record coverage:** which expected eligible geography IDs have records?
2. **Attribute availability:** which eligible records have interpretable values in each requested field?
3. **Geometry completeness/condition:** which rows have known, non-empty, valid geometries?
4. **Integration completeness:** which records match across tables and boundary layers, with intended key cardinality?

A layer can be complete by ID but have null estimates; a table can have all attribute values but omit expected geographies; valid geometry does not prove record coverage. Missing is not zero. Completeness is not accuracy: this audit cannot establish whether a populated value is true.

## Geographic and census-population meaning of completeness

**Missing rows and missing values mean different things depending on the geographic population and census product.** Define completeness in relation to the eligible *geographic universe* and the actual analysis, not to a file's observed row count.

Establish geographic level (e.g., county, tract, block group), jurisdiction, census release and boundary vintage; distinguish statistical areas from inhabited places, legal entities, unpopulated zones and the intended study population. Determine whether a record is expected, structurally excluded, suppressed for disclosure, not applicable to the population, or truly absent. A table with all IDs but no usable values in selected rural or demographic subgroups may be unfit for a spatial comparison despite a perfect overall record-coverage percentage.

Make completeness spatially explicit: map missing expected geographic units, unavailable attributes and failed spatial joins; inspect concentration by region, urban/rural settlement, population subgroup and source/vintage when those distinctions affect the question. Differences at revised boundaries may require a documented official crosswalk, not filling fabricated IDs. Numeric zero means a measured value of zero when supported—not missing data.

**Required geographic report:** intended population/area universe and dates, official expected IDs, eligible and excluded regions, status-aware attribute coverage, spatial concentration of missingness, comparability limitations and specific inferences that the available geographic sample still supports.

## First establish the assessment contract

Before running metrics, identify and record:

- Census program/product/table, release or reference period, geography level and jurisdiction.
- The intended population/universe and whether a geography is eligible for each measure. Distinguish an absent record from documented suppression, not-applicable, or a geography outside the product's universe.
- The official expected geography set, geographic identifier format, boundary vintage, and authoritative source. Use official full-detail geography/reference files or a documented expected-ID list/count when possible. Do not derive the denominator from the file under audit.
- Required variables, any quality threshold explicitly supplied by the user/program, and whether zeros/status codes are valid.
- Input files, download/API settings, date acquired, software versions, and any harmonization/crosswalk method.

Do not assume two nominally identical geography levels or years have identical IDs or boundaries. In U.S. Census Bureau materials, cartographic boundary files are simplified for small-scale thematic maps; the Bureau notes small areas can be excluded and geographies can change across years. Such files may be unsuitable as the sole expected universe or for precise area analysis. Use a reference file appropriate to the purpose and vintage.

If key metadata are missing, continue with clearly labeled descriptive diagnostics (e.g. actual null counts and duplicates), but withhold claims about expected geographic completeness, cross-year change, or pass/fail until the denominator/status semantics are established.

## Methods and when to use them

### A. Expected-geography reconciliation — use for record coverage

Let **E** be the documented eligible IDs and **O** the observed IDs after defining what counts as a record. Report `|E|`, `|O ∩ E|`, missing IDs `E − O`, and unexpected IDs `O − E`. The coverage rate is `|E ∩ O| / |E|`; state the denominator and exclusions. Also report duplicate records per ID: a single row-per-geography expectation is not satisfied merely because the ID appears at least once. If the universe changes by variable or geography, use the relevant field-specific denominator rather than pretending one denominator fits all.

Use a left/outer ID comparison; do not equate “absent from data” with a zero count. Investigate unexpected and missing IDs in both directions: wrong vintage/jurisdiction, key truncation, leading-zero loss, legitimate suppression/exclusion, and true omissions are different diagnoses. Compare official published counts or metadata where available.

### B. Attribute completeness — use per variable and relevant strata

Profile types, nulls, sentinel values, annotations, and value domain before computing rates. For field `f`, define its eligible denominator from the product's variable-specific universe and report (i) actual null count/rate, (ii) documented nonnumeric status counts (e.g. suppressed/not applicable/insufficient sample), (iii) valid value count/rate, and (iv) unrecognized values. Preserve distinct categories; do not silently collapse all non-values to one “missing” bucket. A zero is ordinarily an observed value unless metadata say otherwise. Report by meaningful geography/subgroup when patterns may be localized; a global average can conceal clusters of absent data.

For ACS specifically, Census Bureau estimate/annotation documentation assigns different meanings to sentinel codes (e.g. insufficient sample, cannot display, or not applicable/not available) and states that a null estimate can mean no data for the requested geography. Interpret these only when the product/release documentation confirms the encoding. Raw CSV/API values may arrive as strings, nulls, or numeric sentinels; do not rely on pandas null detection alone.

### C. Geometry diagnostics — only for spatial deliverables/operations

For each feature row, distinguish null/unknown geometry, empty geometry (an object with no coordinates), and invalid geometry. Check CRS is present and correct, coordinate extents are plausible for the jurisdiction, geometry type is expected, and validity before spatial operations. Geometry validity is a geometry condition, not a test that all expected statistical units are present. A visual map can reveal suspicious gaps or alignment but cannot prove completeness.

Repair invalid geometries only when needed and with an explicit rationale. Preserve the original; report affected IDs, before/after validity and geometry types, and any changed area/coverage. Never assign a CRS to “fix” coordinates without evidence; transform coordinates with an explicit reprojection. Spatial gap/overlap tests depend on topology, tolerances, and whether holes are intended. Use the appropriate full-detail data—not simplified cartographic boundaries—for precision or area analysis.

### D. Joins and boundary harmonization — use when combining tables/layers

Store geography identifiers as strings; preserve leading zeros and composite components. Normalize documented formatting only (whitespace, case, approved padding), retain raw keys, and count keys that changed. Establish uniqueness/cardinality before the join. A many-to-one table-to-boundary join should have one unique reference row per key. Use pandas `merge(validate=..., indicator=True)` to catch invalid cardinality and expose matched/left-only/right-only records. A many-to-many merge is not a safe default: it can multiply rows without raising an error.

For different vintages, do not force an ID join or treat boundaries as equivalent. Identify a documented relationship/crosswalk. State whether allocation is area-, population-, address-, or otherwise weighted, and which variables are suitable for that method. Reconcile totals only when conservation is expected under the method; avoid claims of exact conservation for rates, medians, percentages, or an unsuitable crosswalk.

## Minimal implementation pattern

This example assumes the analyst has already obtained an authoritative expected-ID table (`expected`) and selected the eligible universe. It is illustrative; adapt keys and status codes to documentation. Read IDs as strings at ingestion (for CSV, `dtype={"GEOID": "string"}`), not after leading zeros have already been lost.

```python
import pandas as pd

key = "GEOID"
value_fields = ["estimate_a", "estimate_b"]

# Keep raw data and make a normalized working copy only after documenting rules.
obs = data.copy()
exp = expected[[key]].copy()
obs[key] = obs[key].astype("string").str.strip()
exp[key] = exp[key].astype("string").str.strip()

# Validate the intended one-row-per-geography universe before rates.
assert exp[key].notna().all()
assert not exp[key].duplicated().any(), "Expected geography IDs are not unique"
observed_counts = obs.groupby(key, dropna=False).size().rename("n_rows")
missing_ids = exp.loc[~exp[key].isin(obs[key]), key]
unexpected_ids = obs.loc[~obs[key].isin(exp[key]), key].drop_duplicates()
duplicate_ids = observed_counts[observed_counts > 1]

# outer audit shows IDs on either side; keep indicator to diagnose omissions.
audit = exp.merge(
    obs, on=key, how="outer", indicator=True,
    validate="one_to_many"  # expected side unique; input may have duplicates to diagnose
)

# Simple actual-null profile only. Census sentinel/status treatment is separate.
null_counts = obs[value_fields].isna().sum()
null_rates = obs[value_fields].isna().mean()  # denominator is all input rows here

# Example, only after consulting source metadata; do not universalize these codes.
status_codes = {"-666666666": "insufficient_sample",
                "-999999999": "not_displayable",
                "-888888888": "not_applicable_or_unavailable"}
```

**Important implementation notes:** if `obs` should have exactly one row per ID, audit duplicates first, resolve them from source documentation, then use `validate="one_to_one"` or `"many_to_one"` for the final join. The example's `one_to_many` only expresses unique expected IDs and allows duplicates to remain visible; it is not an endorsement of duplicates. `isin` above treats IDs as text, but does not prove geography/vintage compatibility. The example null rate uses all rows as denominator and is not a final completeness metric if records include ineligible geographies or status-coded values. Convert sentinel strings/numbers consistently only after profiling and preserve a status column.

A GeoPandas geometry profile can be added when a GeoDataFrame is supplied:

```python
geom = gdf.geometry
geometry_profile = {
    "rows": len(gdf),
    "missing": int(geom.isna().sum()),
    "empty": int((~geom.isna() & geom.is_empty).sum()),
    "invalid_nonmissing": int((~geom.isna() & ~geom.is_empty & ~geom.is_valid).sum()),
    "crs": str(gdf.crs),
}
```

Check API availability/behavior against installed pandas, GeoPandas, and Shapely versions. Geometry operations may behave differently for missing and empty geometries; don't assume a null-only check detects both.

## Common errors and corrective response

- **Wrong denominator:** counting rows in the input or a cartographic map file as the expected universe. Establish authoritative eligible IDs and vintage first.
- **Null means zero:** filling null/suppressed/not-applicable with zero invents data. Retain reason codes; zero is a valid observed value unless metadata say otherwise.
- **One completeness score hides the failure mode:** publish separate geography, field, geometry and join metrics; stratify where useful.
- **Leading zeros lost / malformed GEOIDs:** numeric coercion can merge distinct IDs. Ingest as text, validate lengths/components against the official scheme, and keep raw IDs.
- **Duplicates inflate coverage or totals:** report unique-ID coverage and row duplicates independently; validate merge cardinality and inspect the cause.
- **Inner join hides unmatched cases:** retain unmatched lists or use an outer audit; otherwise omitted records disappear from inspection.
- **Boundary mismatch called a data gap:** verify geography/vintage/scope, exclusions, change notes, and boundary source before labeling an omission.
- **Every non-null value called valid:** apply documented domain checks and status-code rules; completeness does not certify plausible or accurate values.
- **Geometry validity called spatial coverage:** separately check expected IDs, null/empty/invalid features, and (when required) topology/extent.
- **Crosswalk claims conservation by default:** disclose weights and method; reconcile only quantities for which the method justifies conservation.
- **Arbitrary pass thresholds:** do not invent universal acceptable rates. Use stated stakeholder requirements or report descriptive metrics without a rating.

### Geographic completeness falsification

Inspect omitted units geographically rather than reporting only their total. Test an uninhabited expected geography, a changed administrative boundary, a suppressed small-area estimate, and a region with incomplete geometry or a wrong-vintage join when present. Determine whether missingness is concentrated in the very population or geography the task seeks to compare. Do not call absence of a record a census undercount without independent evidence of missed people; separate missing geographic identifiers from missing demographic measurements and from population estimation accuracy.

## Expected output and verification

A useful audit normally yields a compact metric table plus exception lists, with fields such as: metric, numerator, denominator, rate, geography level, period/vintage, exclusion/status rules, source, and interpretation. Include:

- expected/observed/overlap/missing/unexpected geography counts and duplicate IDs;
- per-field valid, actual-null, each documented non-value status, and unknown-code counts/rates;
- geometry null/empty/invalid counts and CRS (if spatial);
- join match categories, duplicate keys, cardinality, and any crosswalk reconciliation;
- map or grouped summary only where it helps locate patterns, with legend/denominator clearly labeled;
- limitations, unresolved metadata, and a short reproducibility record (input provenance, code/version/settings).

Verify correctness by recomputing reported counts from intermediate outputs; checking numerator ≤ denominator, rates in [0,1], nonzero denominators, and category reconciliation; confirming IDs and values for sampled unmatched/matched cases against the source; comparing expected counts with authoritative metadata; checking that a known zero remains observed and a documented sentinel is not counted as a valid estimate; and validating map labels against the underlying metric. For joins, compare row/unique-ID counts before and after and inspect left-only/right-only keys. For repairs or crosswalks, compare before/after results and explain any differences. No single automated check proves semantic correctness; release the assumptions and unresolved cases with the results.

## Evidence and checked scope

This guidance is grounded in official Census Bureau notes on ACS estimate/annotation values, Census Bureau cautions about cartographic boundary files, pandas missing-data/merge documentation, and GeoPandas guidance distinguishing missing from empty geometries. Useful starting points: [Census ACS estimate and annotation values](https://www.census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html), [Census cartographic boundary file description](https://www.census.gov/programs-surveys/geography/technical-documentation/naming-convention/cartographic-boundary-file.html), [pandas missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html), [pandas merge](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html), and [GeoPandas missing/empty geometries](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html). The ACS codes are intentionally presented as product-specific examples, not universal census conventions. API recommendations should be checked against the installed package versions. The example logic was manually smoke-tested with synthetic missing/unexpected IDs, duplicate keys, a valid zero, a null, merge validation, and missing/empty geometry using pandas 2.3.3 and GeoPandas 1.2.0. These are self-authored checks, not an independently supplied benchmark or evidence of performance improvement. No external reference suite or independent comparison of agent performance was available in this build; this is guidance, not a certified production audit package.

## Decision rules and supporting evidence

### universe-reconcile-official-ids

When: Before calculating missing geographic records, or whenever file row counts or boundary comparisons are used as the denominator.

Action: Define the real geographic population and comparison the census data are meant to represent, then identify statistical geography, jurisdiction, eligibility, release/period, hierarchy and boundary vintage from official documentation. Determine whether uninhabited, excluded, suppressed or revised units should appear in the expected universe before using official full-detail reference geography/IDs and calculating omissions. Compute missing IDs as expected minus observed and unexpected IDs as observed minus expected; separate legitimate suppression/exclusions from omissions.

Limits: A cartographic or generalized boundary layer may not represent a complete universe and may not align across vintages; geographic ID equality is only defensible after matching geography type, vintage, jurisdiction and scope. No absent unit is evidence of zero population.

Check: Record source name, vintage, geography level, eligibility rules and denominator. Check expected-ID uniqueness, count unmatched IDs both directions, investigate every unmatched type/sample, and reconcile counts with official summaries or metadata.

Sources: [Cartographic Boundary File Description](https://census.gov/programs-surveys/geography/technical-documentation/naming-convention/cartographic-boundary-file.html)

### attribute-status-aware

When: When calculating column missingness or judging whether census estimates are available.

Action: Profile raw values and types first. Use pandas isna/notna for actual nulls, then classify documented sentinels/status annotations separately (e.g. unavailable, suppressed, insufficient sample, not applicable). Keep valid numeric zero as observed. Report distinct statuses, counts and denominators per field and useful strata; preserve original values and annotations in audit outputs.

Limits: Census codes and meanings vary by program, table, vintage and download format; the cited ACS conventions apply only where the corresponding ACS documentation confirms them. Do not convert sentinels to NaN before recording reason; don't impute or interpret unavailable as zero.

Check: Compare raw source values and status/annotation columns to release-specific documentation; manually inspect examples for zero, null, sentinel and annotation combinations. Check that observed + classified non-observed + unrecognized codes equals eligible field denominator.

Sources: [https://www.census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html](https://www.census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html)

### geometry-diagnostic-separate

When: When deliverable includes spatial features or geometry is used to infer coverage, draw maps, or conduct spatial joins.

Action: Check declared CRS, null geometry, empty geometry and validity separately; summarize each against row denominator and inspect invalid examples before any repair. Check geographic extents and IDs/relationships against the intended reference geography. Use full-detail/reference boundaries for coverage validation where possible; cartographic boundaries are for small-scale thematic mapping, not precise area relationships.

Limits: Geometry validity does not establish complete census records; spatial gap/overlap tests depend on geography type and topology and holes may be intentional. Do not silently call make_valid, reproject by assigning CRS, or interpret a map visually as proof of omissions. Cartographic boundary files may exclude areas and vary across years.

Check: Confirm CRS is known and transformations are explicit; independently count null, empty, invalid and valid geometries. Examine repair diffs and resulting geometry types/area if repair is justified. Compare expected IDs and boundary vintage; if asserting topological coverage, report tests/tolerances and inspect mapped residuals.

Sources: [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html), [Cartographic Boundary File Description](https://census.gov/programs-surveys/geography/technical-documentation/naming-convention/cartographic-boundary-file.html)

### validate-key-joins

When: Before or immediately after joining census values to geographic features, or aggregating/crosswalking across geographic units.

Action: Normalize identifiers without losing leading zeros; establish intended key uniqueness/cardinality before merging. Use pandas merge(validate='one_to_one' or 'many_to_one' as appropriate, indicator=True, how='outer' for audit), then quantify left-only/right-only keys and duplicates. For one-to-many crosswalks, encode the intended relationship explicitly and reconcile weighted/unweighted totals and allocation method.

Limits: Many-to-many merges are allowed by pandas but not automatically checked; row counts can inflate silently. Crosswalks between changed boundaries are not simple key joins; do not claim population conservation unless the chosen weights and universe support it. Avoid guessing key formats from numeric coercion.

Check: Assert key null/duplicate expectations before merge; compare row counts and unique key counts before/after; inspect unmatched keys on both sides; test that a known set of sample geography/value pairs is preserved. For crosswalks, recompute source and target totals under stated allocation and reconcile discrepancies.

Sources: [https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html), [https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)

### report-metrics-and-scope

When: When summarizing a completeness audit, publishing a map/table, or assigning a quality rating.

Action: Report separate measures rather than one opaque score: expected-geography record coverage; attribute availability by field and status; geometry missing/empty/invalid rates if relevant; and join match rates. For every metric state numerator, denominator, unit, scope, period/vintage, exclusions, source and classification rules. Stratify where meaningful; provide gap lists and a reproducible sample or code. Call findings descriptive completeness, not accuracy or undercount.

Limits: No threshold or universal pass/fail follows from these sources; use stakeholder/program requirements only when supplied and disclose them. Mapping boundaries and ACS sentinel semantics are product-specific; don't transfer them to unrelated census products. Completeness audit cannot establish factual correctness of populated values.

Check: Recalculate each reported numerator/denominator from saved intermediate tables; independently compare at least one geography and field against the source and release documentation. Check that percentages are within 0–100%, denominators are nonzero and explicit, status categories reconcile, and map legend/labels match underlying measures.

Sources: [https://www.census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html](https://www.census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- No independently supplied executable reference suite was available; code snippets were manually smoke-tested only on synthetic cases using pandas 2.3.3 and GeoPandas 1.2.0.
- This is a general method skill, not an implementation for a specific national census product/schema; product-specific universes, sentinel meanings, geographies, and crosswalks must be checked in source documentation.
- The examples do not certify production robustness, scientific validity for any particular dataset, or a universal completeness threshold; semantic correctness and improvement over a baseline have not been independently evaluated.
