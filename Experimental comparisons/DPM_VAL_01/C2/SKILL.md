# Python GIS Census Data Integrity Assessment

## Purpose and scope

Use this skill to assess whether U.S. Census-style tabular data and associated boundaries are structurally coherent, correctly keyed, geographically compatible, interpretable, and reproducibly handled. Typical inputs include ACS estimates/MOEs joined to TIGER/Line polygons, decennial tables, Census API downloads, and derived census-geography files. First determine what the data are; do not assume an example input schema or that every census product uses the same rules.

The goal is diagnosis and defensible evidence, not automatic correction, demographic interpretation, or official certification. Treat findings as **confirmed defect**, **review signal**, **not assessed**, or **no issue detected by the named check**. A green report does not prove source truth.

## GIScience-first integrity diagnosis

Census integrity is not only whether tables have valid keys and legal values; it is whether their **population, place, period and measurement support** match the proposed geographic comparison. Establish the substantive question before declaring a record erroneous. Ask whether an extreme value could be a real neighborhood characteristic, a small/uncertain survey estimate, a changed boundary or universe, systematic undercoverage, or a processing mistake.

Use a scientific diagnosis sequence:
1. Define the population universe, variable, source program and temporal support; distinguish enumeration from modeled/survey estimates and administrative records.
2. Confirm that each statistic refers to the expected geography and vintage, including boundary changes, splits, mergers and partial coverage. Matching identifiers alone are not proof of identical geography.
3. Identify where data are missing, suppressed, unreliable or noncomparable; inspect their **spatial concentration** rather than using only aggregate missing percentages. A bias affecting a geographic subgroup may be consequential even if few total records are affected.
4. Test candidate data anomalies against source definitions, parent-area totals, documented sampling uncertainty, and geographic context. A large value or sudden local change is a review signal, not automatic corruption.
5. Separate confirmed invalid records from valid but uncertain observations, modeling choices, unresolved geographic inconsistencies and genuine extreme phenomena. Preserve original values and document evidence before a repair.

**Acceptance evidence:** target geographic interpretation; observed units, denominators and vintages; spatial distribution of suspect records; source-supported diagnosis; and what valid comparisons remain after exclusions. A green data-quality checklist must not imply representativeness or geographic truth.

## 1. Establish the frame before testing

Inventory source files, raw schema, data dictionary/table shell, product/program, release/vintage, geography level and summary level, reference period, units, universe/denominator, annotations, estimate/MOE pairs, boundary source/vintage, CRS, and transformations already applied. Preserve URLs/download dates and, when feasible, file hashes. Identify whether a multiyear ACS estimate represents a period rather than a single-year count. If key metadata are unavailable, say so and restrict interpretation-sensitive checks; still perform useful structure, null, duplicate, and join checks.

Census identifiers are **strings**, not numbers: leading zeros are meaningful. A GEOID identifies an area; summary level identifies the type of area. Do not infer the correct geography from string length alone. Census Bureau guidance documents that TIGER/Line vintages 2022 and older did not use fully qualified GEOIDs in the same way as later materials, so matching logic must be version-aware. Names are useful for review, not safe as unique join keys.

## 2. Tabular checks: separate hard integrity failures from context-sensitive signals

Start with low-risk, high-value checks:

- Expected columns and dtypes, unexpected schema drift, duplicate rows, duplicate geographic/table keys, malformed identifiers, and records outside documented domains.
- Row counts and key uniqueness at the intended grain. State the grain explicitly (for example one row per GEOID and table variable, or one row per GEOID with wide estimate columns).
- Missingness by field and key, blank strings, non-finite values, parsing failures, and values that cannot be interpreted under the documented schema.
- Documented identities only: compare a total with its mutually exclusive exhaustive parts only if the table definitions establish that the parts sum to that total. Account for rounding and estimate construction. Never invent an equality constraint from labels alone.

For ACS, inspect estimates and their annotations together. Preserve raw text and annotations; a numeric conversion alone can destroy meaning. Census API documentation states that a null estimate means no data are available for the requested geography, and that `-888888888` annotated `(X)` means not applicable or not available. This is not zero. Other annotation meanings are product-specific and should be read from the current notes. Valid zero, unavailable, suppressed/insufficient-sample, not-applicable, and ordinary numeric estimates are distinct states. Do not apply nonnegative or percentage range checks to sentinel codes as if they were real estimates. Check percentages only against the documented denominator and expected scope; small departures can reflect rounding.

Avoid blanket rejection of negative values, large values, zeros, or missing rows. Establish whether negative values are meaningful (e.g. a change or net quantity), and whether absence is a documented no-data condition or an accidental omission. Report counts and a few sample keys for review; do not dump sensitive or massive records unnecessarily.

## 3. Geographic identity, joins, and boundaries

Before an attribute join, confirm the two sources describe the same geographic population, extent, unit definition and period; differences in boundaries or summary levels may require a documented crosswalk rather than a mechanical key transform. Then preserve keys as strings, validate the intended geographic level and release vintage, and test both inputs *before* merging:

```python
# pandas/geopandas; preserve leading zeros during file import
attrs = pandas.read_csv(path, dtype={"GEOID": "string"})
assert attrs["GEOID"].notna().all()  # only if null keys are forbidden by the task
print(attrs["GEOID"].duplicated(keep=False).sum())
print(set(attrs.GEOID) - set(boundaries.GEOID))  # unmatched attributes
print(set(boundaries.GEOID) - set(attrs.GEOID))  # unmatched geometries
joined = boundaries.merge(attrs, on="GEOID", how="left", validate="one_to_one", indicator=True)
```

Adapt `validate` to the intended cardinality; never hide a many-to-many join by dropping duplicates. Check duplicates and unmatched keys, row counts before/after, coverage against the expected states/areas, and several known IDs with names and parents. Normalize a key only when authoritative vintage/product documentation explains the difference; keep the raw key and record the exact transform. Avoid generic `zfill` or prefix slicing unless the target width/prefix is independently established.

Boundary QA includes missing and empty geometry, geometry type, validity, CRS metadata, extent plausibility, and duplicate geography IDs. Shapely `is_valid` is a well-formedness check; it does not establish that a polygon is the right boundary or vintage. Report missing/empty separately from invalid. GeoPandas/Shapely operations are version-sensitive, so check the installed versions and method signatures. Do not silently call `make_valid`, buffer(0), dissolve, or reproject source data. If a repaired/reprojected working copy is needed, preserve the original, log method/CRS, count changes, and rerun relevant checks.

For map-based or spatial checks, confirm both layers have correctly assigned CRS metadata; `set_crs` assigns/declares a CRS and is not reprojection. Reproject with `to_crs` only when the source CRS is known. Spatial joins require compatible CRS and an intentional predicate (`within`, `intersects`, etc.); boundary points, overlaps, slivers, and shared edges can legitimately create zero or multiple matches. Prefer documented GEOID joins for census-to-TIGER matches; use spatial joins when the question is genuinely spatial and inspect match cardinality. For area/length, reproject to a suitable projected/equal-area CRS; degree-based areas are not meaningful.

## 4. Statistical and temporal review

Outlier screens, distributions, rates, and year-over-year deltas are review signals, not evidence of corruption. Census populations and characteristics can be genuinely extreme or change sharply. Check comparability of product, variable definition, universe, denominator, reference period, geography, and boundaries before comparing. A geographic unit can split, merge, be renamed, or change its boundary; unmatched keys across vintages may reflect real geographic change, not bad records.

For ACS, retain and show MOEs with estimates. Published tabulation MOEs use a 90% confidence level, and small estimate differences may not be statistically meaningful. Use an appropriate documented significance test for comparisons; do not treat raw differences as facts. For aggregates or ratios derived from multiple estimates, use Census guidance/variance replicate methods where appropriate. Some general derived-MOE formulas are approximations; do not simply sum MOEs or omit uncertainty. MOEs measure sampling error, not every source, processing, or geographic error, and cannot certify data integrity.

## 5. Implementation pattern

Use pandas for schema/key/profile checks; GeoPandas for vector I/O, CRS-aware joins and geometry; Shapely for geometry predicates. Keep checks small, explicit, parameterized by documented expectations, and nondestructive. Separate:

1. **Input facts**: rows, fields, raw key, source, vintage, CRS.
2. **Rule**: what condition was checked and why it applies.
3. **Result**: pass/fail/review/not assessed, count, sample identifiers.
4. **Interpretation**: confirmed issue vs plausible explanation or unresolved question.
5. **Action**: none, investigate, or proposed repair (never applied silently).

Example diagnostics (adapt to actual field names and cardinality):

```python
# Table profile
profile = {
    "rows": len(df),
    "columns": list(df.columns),
    "duplicate_keys": int(df.duplicated(["GEOID"], keep=False).sum()),
    "missing_geoid": int(df["GEOID"].isna().sum()),
}
# GeoDataFrame geometry checks (GeoPandas/Shapely versions affect APIs)
geom = gdf.geometry
geometry_report = {
    "missing": int(geom.isna().sum()),
    "empty": int(geom.is_empty.sum()),
    "invalid": int((~geom.is_valid).sum()),
    "crs": str(gdf.crs),
}
```

For large datasets, compute counts and bounded examples rather than materializing every duplicate/mismatch. Unit tests should cover a correct one-to-one join, duplicate keys, unmatched keys, null keys, leading zeros, and different vintages/explicit key transforms. Verify actual counts against small hand-worked records before running large inputs.

### Optional tested helper

`census_integrity.py` beside this skill provides a dependency-free `audit_key_join(attribute_keys, geometry_keys)` for a pre-join key comparison. It accepts sequences containing strings or `None`, treats `""` as missing, reports duplicates and distinct unmatched keys, and never normalizes keys. It rejects non-string non-null inputs rather than losing leading zeros. Convert pandas missing values to `None` explicitly only after confirming the field semantics; the helper does not validate geography level, vintage, or key format, and does not replace a GeoPandas merge with cardinality validation.

```python
from census_integrity import audit_key_join
report = audit_key_join(attrs["GEOID"].tolist(), boundaries["GEOID"].tolist())
```

## 6. Common failure modes

- Reading GEOIDs as integers and losing leading zeros.
- Assuming all ACS products, years, geography types, and sentinel codes behave alike.
- Treating null, zero, `(X)`, or a negative sentinel as interchangeable.
- Treating a unique boundary file as proof the attribute table has unique keys, or vice versa.
- Ignoring join cardinality, unmatched rows, or a deceptively plausible many-to-many merge.
- Comparing different ACS periods/products or different boundary vintages without checking meaning.
- Calling `set_crs` to fix a coordinate mismatch, using longitude/latitude as planar area, or using `intersects` without reasoning about boundaries.
- Repairing geometries or imputing data in place, then losing the evidence of original defects.
- Declaring outliers erroneous, totals inconsistent without table definitions, or “clean” because automated checks pass.

### Geographic plausibility and fitness-for-use test

Map unmatched areas, uncertain estimates, suppressed records and candidates for correction, and examine their geographic distribution by source, urban/rural context and available population groups where appropriate. Investigate whether anomalous values cluster at changed borders, atypical collection regions or small-denominator units. Inspect representative parent/child geography relationships and distinguish true geographic variation from boundary or sampling artifacts. If a proposed repair changes a mapped spatial gradient or an apparent high/low region, document the before/after interpretation and the evidence for the correction. Do not label an estimate wrong merely because it is geographically surprising or not statistically distinct from its neighbor.

## 7. Expected results and verification

A useful assessment delivers: (a) a concise provenance/context inventory and unknowns; (b) check results with exact rule, affected field/key, counts, and bounded examples; (c) a distinction between confirmed defects, review signals, and not-assessed conditions; (d) any recommended nondestructive follow-up; and (e) reproducibility details (file identity/hash where available, software versions, CRS, code/config, and run date).

Verify correctness by reconciling diagnostic counts to the source row count, checking samples against raw source records and authoritative metadata, independently recomputing representative arithmetic and joins, confirming output CRS/key types and row counts, and rerunning checks after any transformation. Compare against an authoritative reference only where one exists and is appropriate. State explicitly that automated validity does not establish census source accuracy or official certification.

## Evidence and further reading

- U.S. Census Bureau, [Notes on ACS Estimate and Annotation Values](https://www.census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html) — ACS API annotation and null semantics. Check the release-specific notes.
- U.S. Census Bureau, [How Can I Match the GEOID from data.census.gov with the GEOID from the TIGER/Line Shapefiles?](https://www.census.gov/data/what-is-data-census-gov/guidance-for-data-users/frequently-asked-questions/how-can-i-match-the-GEOID.html) — vintage-dependent identifier matching.
- U.S. Census Bureau / PRB, [Geography and the American Community Survey: What Data Users Need to Know](https://www.census.gov/content/dam/Census/library/publications/2020/acs/acs_geography_handbook_2020.pdf) — summary levels, GEOIDs and geographic context (2020; verify current specifics).
- U.S. Census Bureau, [Understanding and Using ACS Data: Sampling Error](https://www.census.gov/content/dam/Census/library/publications/2020/acs/acs_researchers_handbook_2020_ch03.pdf) — MOEs, significance and derived estimates.
- [GeoPandas: Merging data](https://geopandas.org/en/stable/docs/user_guide/mergingdata.html) and [Shapely 2.1.2 `is_valid`](https://shapely.readthedocs.io/en/2.1.2/reference/shapely.is_valid.html) — implementation reference; check docs for the installed versions.

This guidance assumes U.S. Census Bureau data and common Python geospatial libraries. Other national censuses, microdata, raster products, administrative data, and nonstandard releases require their own metadata and validation rules.

## Decision rules and supporting evidence

### source-context-first

When: Before applying rules to a census table or joining it to boundaries, when program/product, table definitions, year/vintage, geography level, units, or source are unknown or ambiguous.

Action: Inventory fields and metadata; identify product (e.g. ACS 1-year/5-year vs decennial), variable definition, geography level and identifiers, reference period, boundary vintage, units, and provenance. Keep unresolved items explicit and limit checks to product-agnostic structure until resolved.

Limits: Do not infer that GEOID format, sentinel convention, temporal meaning, or geographic hierarchy is universal. The handbook evidence is ACS-oriented and must be supplemented with current product-specific documentation.

Check: Record source release, retrieval date or local path, product, variable definitions, reference period, geography level, key fields, documented key format, and boundary vintage; compare to current official product documentation.

Sources: [Geography and the American Community Survey What Data Users Need to Know](https://census.gov/content/dam/Census/library/publications/2020/acs/acs_geography_handbook_2020.pdf)

### interpret-missing-and-sentinels

When: When profiling numeric ACS estimates/MOEs containing nulls, string annotations, negative sentinel values, or values that look impossible under a generic numeric rule.

Action: Preserve raw fields; consult product-specific estimate and annotation documentation, separate valid numeric zero from missing/unavailable/not-applicable/suppressed states, and parse sentinel/annotation pairs before arithmetic. Apply range and arithmetic checks only to valid numeric records and documented identities.

Limits: The values cited here are documented for ACS API outputs; do not transfer sentinel meanings to non-ACS products. Do not replace sentinel values with zero or conflate zero with unavailable.

Check: For flagged observations inspect raw estimate and annotation columns together and verify against current release notes; ensure parsed values reproduce raw records and that unavailable cases are excluded from numeric comparisons, not counted as zero.

Sources: [Notes on ACS Estimate and Annotation Values](https://census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html), [Notes on ACS Estimate and Annotation Values](https://census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html)

### join-keys-and-geography-vintage

When: When census attributes and census boundary files are merged, or when geometry/key validity is assessed.

Action: Establish whether the source and target represent the same geographic support, population universe and vintage; if boundaries differ, evaluate a documented crosswalk/change-of-support requirement before any normalization. Treat GEOIDs as strings, then verify geographic level, component, vintage, uniqueness and coverage on both sides before joining. For boundary geometry, separately report missing/empty geometries and invalid geometries; confirm CRS and align CRS only for spatial predicates. Preserve original keys/geometries and audit any correction.

Limits: Do not strip leading zeros, truncate keys, assume coordinate units, or use spatial joins in place of a documented attribute key without reason. Census guidance notes TIGER vintages differ in GEOID composition; use specific vintage instructions rather than a universal slice length.

Check: Assert key dtype is string, key cardinality assumptions, duplicate and unmatched counts; compare expected geography coverage and vintage; report missing/empty/invalid geometry counts separately; verify CRS equality before spatial predicates and spot-check known identifiers/geometries.

Sources: [How Can I Match the GEOID from data.census.gov with the GEOID from the TIGER/Line Shapefiles?](https://census.gov/data/what-is-data-census-gov/guidance-for-data-users/frequently-asked-questions/how-can-i-match-the-GEOID.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/2.1.2/reference/shapely.is_valid.html)

### outliers-and-temporal-comparisons

When: When values are extreme, differ across geographies/years, category subtotals do not obviously match, or ACS estimates are compared or aggregated.

Action: Treat anomaly flags as review leads, not failure decisions. Confirm table definitions, universes, denominators, units, reference periods, geography vintage and boundary comparability. For ACS, retain estimates with their MOEs/annotations and use appropriate documented tests for comparisons; use documented uncertainty procedures for derived estimates instead of naive summed MOEs.

Limits: Do not impose universal z-scores, tolerances, or demographic range checks. MOEs describe sampling uncertainty, not all measurement or processing error; they do not establish that data are correct. The handbook documents 90% published-tabulation MOEs; use proper method and current documentation for product, table, or derived statistics.

Check: For each flagged comparison document comparable concepts/time periods/geographies, estimate and MOE fields, test method and assumptions; independently reproduce selected calculations and label unresolved shifts as unexplained, not erroneous.

Sources: [3. SAMPLING ERROR IN THE ACS](https://census.gov/content/dam/Census/library/publications/2020/acs/acs_researchers_handbook_2020_ch03.pdf), [3. SAMPLING ERROR IN THE ACS](https://census.gov/content/dam/Census/library/publications/2020/acs/acs_researchers_handbook_2020_ch03.pdf)

### auditable-nondestructive-results

When: At the end of an integrity review, or before changing data based on a finding.

Action: Preserve immutable source copies; record transformations and software/library versions; report each check's scope, rationale, status, counts, examples, affected keys and limitations. Keep anomalies distinct from confirmed defects and proposed remediations. Rerun checks on output and compare with baseline.

Limits: Do not claim certification, completeness, or absence of error from passing automated checks; no checklist validates source truth without external reference evidence.

Check: Ensure report counts reconcile to input rows and sampled identifiers; hash or otherwise identify inputs; independently recalculate representative diagnostics and post-transformation checks; state external validation limits.

Sources: [Notes on ACS Estimate and Annotation Values](https://census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Scope assumes U.S. Census-style tabular and boundary data; foreign census programs and specialized microdata/raster products require source-specific extensions.
- The executable helper only compares literal string keys, missing keys, duplicates, and set differences; it does not inspect dataframes, validate GEOID formats/vintages, geometry, CRS, or substantive census truth.
- Helper tests are self-authored; no independently supplied reference suite or external task evaluation was available, and passing tests do not establish general semantic correctness.
- Official guidance cited includes 2020 ACS handbooks and ACS API notes; verify the current product/vintage documentation before applying product-specific rules.
