# Python GIS skill: administrative boundary reconciliation

## Purpose and scope

Use this guidance to compare administrative boundary datasets whose identifiers, names, geometries, CRSs, administrative levels, or vintages differ. “Reconciliation” can mean identity crosswalk, geometry comparison, change detection, or repair: establish which one is wanted before choosing an algorithm. Inputs and jurisdictions are unspecified, so adapt field names, hierarchy, dates, authority, projection, and review thresholds to the particular data. This skill is not legal boundary determination, and spatial resemblance alone never establishes official identity.

Expected deliverables are usually (1) a documented inventory of input layers, (2) an auditable crosswalk retaining unmatched and ambiguous units, (3) optional geometry diagnostics/difference layers, and (4) reproducible validation results. A crosswalk is often more faithful than one “merged” layer because one-to-many and many-to-one changes are real outcomes.

## Administrative geography and institutional history determine reconciliation

**Administrative boundaries are historically governed representations of jurisdiction and population, not merely polygon shapes to be geometrically matched.** First determine whether the user seeks legal entity continuity, spatial overlap, demographic change on constant-area support, or a cartographic update. A stable name can accompany a changed territory, and an official split may create two successor units with no one-to-one equivalent.

Establish the governing authority, jurisdiction, level in the administrative hierarchy, legal/effective dates, boundary and identifier vintages, and which polygons reflect official versus generalized cartographic representations. Identify whether boundary changes represent annexation, territorial splits/mergers, boundary corrections, shifts in digitization accuracy or genuinely different reporting constructs. Spatial overlap is evidence about shared *space*, not proof of legal identity, population correspondence or official succession.

**Derive the matching model from the actual relationship:** exact identity across a consistent vintage may justify ID joins; successor/predecessor history may need one-to-many links; area overlap can describe geometrical correspondence; demographic transfer may require official population crosswalks or modeled within-unit distribution. Do not force a bijection to meet a database schema. Treat enclaves, islands, coastal boundaries and unmatched regions as potentially real geography, not automatically data defects.

**Scientific decision record:** objective, legal geographic entities and history, reporting population, source authorities/dates, type of relation, permissible crosswalk and weights, uncertainty, and unsupported geographic/administrative claims.

## 1. Frame the reconciliation

Before matching, establish the objective: identity (which administrative entity?), geometry (how different are the outlines?), temporal correspondence (between which effective dates?), or repair (which trusted geometry should replace which?). Record jurisdiction, administrative level, source authority, geographic extent, release/vintage/effective date, identifier namespace and meaning, licensing, source URL, CRS, and known generalization/scale. Distinguish legal/effective date from file release date. Do not infer dates or code stability from column names. If identity authority or time semantics are unknown, describe results as candidate geometric/record correspondences, not official matches.

Inspect schema, counts, null/duplicate IDs, geometry types, bounds and CRS before editing. Retain source row IDs and original attribute values; never rely on DataFrame index as a durable identifier. Align administrative levels and geographic coverage first. A municipality should not be matched against a district merely because names or geometries overlap.

## 2. Generate and adjudicate candidates

Use independent evidence in a staged way:

- **Authoritative crosswalk or stable code:** preferred only after verifying issuing authority, code namespace, administrative level and dates. Check one-to-one assumptions, nulls, duplicates, code reuse, and disagreement with names/geography. Keep source codes unchanged.
- **Names and hierarchy:** normalize a comparison copy (Unicode normalization, casefolding, whitespace and punctuation policy; optionally known aliases/transliterations). Preserve original names. Use parent-unit and level context to disambiguate repeated names. Fuzzy string similarity generates candidates, not truth; choose any threshold against labeled local examples and review collisions, not a universal cutoff.
- **Spatial candidates:** after CRS alignment, use `sjoin` predicates (e.g. `intersects`, `within`, `contains`) for candidate generation, or calculate polygon overlaps. Boundary-touching `intersects` may yield neighbors and multiple candidates; it is not a match decision. Use spatial indexes for scale. Combine signals only where their meanings are understood; record each signal and contradictions.

For area-based comparison, calculate intersection area `I`, source coverage `I / area(source)`, target coverage `I / area(target)`, and intersection-over-union `I / (area(source) + area(target) - I)`. Directional coverages reveal a split/merge: e.g. a small source may be almost fully covered by one of several targets, whereas IoU is low. A high overlap is evidence of geometric correspondence, not official/legal identity. Do not choose a single “best” match when ties, mixed signals, or plausible splits/merges remain. Keep all plausible edges in a candidate table with status (accepted/rejected/review), evidence, score components, and reviewer rationale.

## 3. CRS, geometry, and comparison

Check both `.crs` values are present and credible; inspect bounds against the claimed jurisdiction. `set_crs` assigns metadata to existing coordinates and does not transform them; use `to_crs` to transform coordinates when the source CRS is known. Do not repair a CRS mismatch by relabeling coordinates. Choose a projected CRS suitable for the extent and area measurements (often equal-area for broad area comparisons); use the same CRS for both layers. A single planar projection may be unsuitable for very large, polar, or antimeridian-spanning regions; use a defensible regional/geodesic method or split the analysis and state limitations.

GeoPandas/Shapely operations are planar. Do not measure polygon area in longitude/latitude degrees. Check missing, empty, invalid and unexpected geometries before overlay. Inspect `is_valid_reason`; preserve originals. `make_valid` can alter shape and may return collections or collapsed non-area geometries; select a repair method deliberately, log it, and compare pre/post type, component count, validity and area. Do not assume `buffer(0)` is a harmless universal repair. Preserve polygonal components only under a documented policy; otherwise flag for review. Precision snapping can remove slivers or alter boundaries, so use only with an explicit tolerance supported by source accuracy, never as an arbitrary way to force matches.

Example pattern (adapt and test for installed versions and data):

```python
import geopandas as gpd

left = gpd.read_file("source.gpkg", layer="units")
right = gpd.read_file("target.gpkg", layer="units")
assert left.crs is not None and right.crs is not None
# comparison_crs must be selected for these data and the measurement objective.
left_m = left.to_crs(comparison_crs)
right_m = right.to_crs(comparison_crs)

# Spatial index candidate pairs; intersects includes shared boundary contact.
candidates = gpd.sjoin(
    left_m[["source_id", "geometry"]],
    right_m[["target_id", "geometry"]],
    how="left", predicate="intersects",
)
# For area metrics, compute intersections only for candidate source/target pairs.
# Use a pairwise intersection (Shapely or overlay), then area in comparison_crs.
# Group/sum intersection area by each ID pair before calculating the fractions.
```

For a manageable candidate set, `gpd.overlay(left_m, right_m, how="intersection")` produces the pairwise intersected pieces with attributes from both layers; sum their areas by ID pair. Overlay may be expensive on large sets; use spatial-index candidates first. If inputs contain internal overlaps, duplicate polygons, or gaps, summed pairwise intersection areas can exceed a unit's area or fail to conserve coverage; diagnose those conditions rather than clipping metrics silently.

The companion `overlap_metrics.py` helper computes the four pairwise metrics for valid polygon geometries (or WKT strings) already in one suitable projected CRS. It raises `ValueError` for empty, invalid, nonpolygonal or zero-area inputs; it does not set/verify CRS, repair geometry, search candidates, or determine identity. Its small self-authored checks cover exact, containment, partial, disjoint and malformed cases. For production-scale pair generation, prefer GeoPandas spatial-index candidates and aggregate by stable IDs rather than calling every possible pair.

## 4. Represent change without forcing bijections

A source unit may correspond to several target units (split), several sources may correspond to one target (merge), or outlines may change while identity continues. Represent one row per plausible source-target link, with separate source and target identifiers, dates, evidence, status and directional metrics. Include explicit unmatched-source and unmatched-target tables. If a workflow requires a single ID mapping, explain the chosen allocation rule and what information it loses.

Area fractions are not population, service, or legal allocation weights. For downstream aggregation, use the quantity and semantics actually required (e.g. population-weighted crosswalk requires population data and a compatible time period); area weighting is an assumption, not a neutral default. If whole-polygon containment is meaningful, `within`/`covers` can assist but sliver/noise and topology still matter.

### Geographic boundary falsification

Inspect an official split/merger, a coastal or multipart unit, a neighborhood at a revised border and a polygon that differs only through cartographic generalization when present. Check legal or administrative history before labeling geometric overlaps as identity, and compare directional overlap with the actual change chronology. If a demographic result changes under area-weighted versus population-informed crosswalks, identify the distribution assumption. A perfect one-to-one code match is not proof that geographic area, service authority or population stayed constant.

## 5. Validation and expected outcomes

A correct result is not simply a visually plausible map or maximum score. Validate at multiple levels:

1. **Input/record:** report row counts, unique and null keys, duplicates, administrative level/date coverage, geometry types, CRS and bounds. Ensure no records vanished silently.
2. **Correspondence:** summarize match statuses and candidate cardinalities per source and target; identify ties, code/name conflicts, many-to-many clusters, unmatched units, and distributions of overlap metrics. Manually inspect low-confidence/high-impact cases with maps and source metadata.
3. **Geometry:** after transformations/repairs check non-empty and valid geometry, expected polygonal types, area/bounds outliers, and changed component counts. Compare intersection and symmetric difference for exact or near-exact cases. Confirm units and area calculations are meaningful for the chosen CRS.
4. **Coverage/topology:** where the data are expected to form a partition, test overlaps/gaps and coverage at the appropriate level. Summed overlap coverage near one is interpretable only if extents align and the partition assumptions hold. Do not treat small slivers as automatically irrelevant.
5. **Output:** retain unmatched rows; verify expected ID uniqueness only where the model requires it; ensure every accepted link has provenance and evidence; confirm export/reload preserves CRS, IDs and geometry. Compare against known authoritative crosswalks or independently reviewed examples where available.

Expected findings include exact matches, name-only/code-only correspondences, boundary differences, unmatched units, and genuine one-to-many/many-to-one changes. Report unresolved cases and limitations rather than fabricating certainty. A map overlay, table of candidate evidence, summary counts, repair log and machine-readable crosswalk are useful review artifacts.

## Common failure modes

- Joining on names alone, dropping diacritics/qualifiers, or normalizing distinct places into one name.
- Treating identifiers as timeless or globally unique without checking namespace, level and vintage.
- Comparing coordinate values in unlike CRSs, measuring area in degrees, or using `set_crs` instead of transforming.
- Treating `intersects`/touching as identity, or assuming largest-overlap is necessarily correct.
- Forcing one-to-one matching and concealing splits/merges; discarding unmatched entities.
- Blindly applying geometry repair, arbitrary snapping/tolerance, or thresholds without documenting shape changes and source precision.
- Ignoring overlaps/gaps in inputs, multipart features, holes, islands, geometry collections, null/empty records, or area double-counting.
- Presenting area weights as population weights, or geometric similarity as legal boundary truth.
- Saving only a final map without raw IDs, candidate reasons, date/source provenance, software versions and reproducible checks.

## Evidence and assumptions

This is general, jurisdiction-neutral guidance. It assumes polygonal administrative units and Python GeoPandas/Shapely-style APIs, but package versions vary; consult the installed API and test the code for the runtime. Official GeoPandas documentation states that area can be invalid in a geographic CRS using degrees and recommends projecting before area calculation; its spatial join API describes predicates as geometric relationships and notes that operations are planar. Shapely documents `make_valid` methods as algorithmic choices with different behavior. Those library references support implementation cautions, not administrative/legal conclusions. No independent gold-standard reconciliation cases were available in this build; dataset-specific authority, thresholds and adjudication remain open.

## References

- [GeoPandas `GeoSeries.area`](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html) — area units and geographic-CRS caution.
- [GeoPandas `sjoin`](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html) — spatial predicate semantics and planar operations.
- [GeoPandas set operations / overlay](https://geopandas.org/en/stable/docs/user_guide/set_operations.html) — intersection and overlay operations.
- [Shapely `make_valid`](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html) — repair methods and behavior.

## Decision rules and supporting evidence

### target-before-matching

When: When inputs describe different jurisdictions, administrative levels, sources, or reference dates—or metadata are incomplete—before creating links.

Action: Establish and record the reconciliation objective, authority, level, geographic scope, and effective/vintage dates from documentation; treat missing identity/date facts as unknown. Keep identity correspondence distinct from geometric similarity, and do not call a cartographic overlap an official/legal match.

Limits: The evidence cited here establishes that spatial joins are geometric predicates, not legal identity. It does not prescribe a universal administrative schema or authority.

Check: Create a small source inventory with citation/URL, license if relevant, dataset release, CRS, admin level, identifier meaning, time semantics, and known limitations. Resolve conflicts from authoritative metadata or report them as unresolved.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### triangulate-candidates

When: When stable identifiers are absent, inconsistent, reused, or encode a different vintage—or as a sanity check even when codes exist.

Action: First establish whether the real relationship is unchanged legal identity, official predecessor/successor, geometric correspondence or redistribution of residents, including governing authority and effective date. Generate candidates using normalized name and parent/admin hierarchy, then spatial predicates or overlap metrics; combine signals only where their meanings are understood. Treat codes as high-confidence only after confirming namespace, level and temporal meaning. Preserve raw values and candidate evidence; send collisions and contradictory signals to review.

Limits: Names can collide and normalization can erase meaningful distinctions; spatial predicates indicate geometric relationship only. Do not impose universal score thresholds or force a single link.

Check: Sample exact-code matches and conflicts; inspect candidate counts per left and right unit. Check that spatial candidates are computed after CRS alignment; review ties, many-to-many cases, and units with no candidate.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### area-comparisons-require-projection

When: Whenever area, intersection, containment fraction, or IoU is calculated to compare polygon boundaries.

Action: Check that both layers have known CRSs; transform geometries using to_crs into a suitable projected CRS with appropriate area properties for the extent, then calculate planar areas and intersections in consistent units. Check geometry validity; repair only deliberately and inspect output type and area changes.

Limits: Do not assign a CRS to coordinates to disguise a mismatch; set_crs labels existing coordinates, whereas to_crs transforms them. No single projected CRS is appropriate everywhere; very large/antimeridian-spanning extents may require geodesic methods or partitioned projections. Use the same comparison CRS for both layers.

Check: Assert source CRSs are present and transformation succeeds; inspect bounds before/after. Confirm output area units and sanity-check a known feature or geodesic/authoritative value; compare computed symmetric difference and overlap metrics for known identical polygons.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html)

### preserve-nonbijective-links

When: When a source unit overlaps multiple target units, multiple source units map to a target, codes/names suggest reorganization, or dates differ.

Action: Represent each plausible link as a separate crosswalk row with source_id, target_id, evidence and status; explicitly label one-to-one, one-to-many, many-to-one, unmatched and unresolved cases. Use directional coverage fractions (intersection/source area and intersection/target area) alongside overlap/IoU; do not force a bijection. Investigate unexplained uncovered area as boundary change, missing data, CRS/geometry defect or different extent.

Limits: Area-weighted links are not automatically population or legal crosswalk weights. Ratios near 1 are evidence of geometric coverage, not proof of identity. Handle overlaps/gaps in the source geometry before claiming coverage conservation.

Check: Group links by each source and target to count cardinality; inspect unmatched entities. Check summed intersection-area coverage against each polygon, and only claim area conservation when layers are non-overlapping/complete and the CRS and extents are consistent.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin.html)

### validate-repairs-and-provenance

When: After reading, reprojection, geometry repair, matching, export, or any operation that can change feature count/shape or attribute cardinality.

Action: Keep original records/geometries and IDs; record operations and versions. Before and after any make_valid/precision operation, measure validity, empties, geometry type, component count, area and unmatched/duplicate IDs. Save a reproducible crosswalk with candidate score ingredients, match status and review outcome rather than only a merged map.

Limits: Geometry repair changes shape and may produce non-polygonal or empty parts; a valid result is not necessarily the intended boundary. Validation metrics cannot establish legal correctness without authoritative reference and review.

Check: Run automated invariants: source and target row counts reconcile to matched plus unmatched; ID uniqueness only where intended; no null match IDs in accepted rows; geometries non-empty/valid and expected type; CRS retained; inspect repair deltas, outliers and map overlays. Have a domain reviewer adjudicate uncertain/legal boundary cases.

Sources: [Shapely 2.1.1 documentation](https://shapely.readthedocs.io/en/latest/reference/shapely.make_valid.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- General guidance is jurisdiction-neutral and does not identify a particular authoritative boundary source, legal definition, administrative hierarchy, or effective-date system.
- The helper computes planar pairwise overlap metrics only; callers must supply valid polygon geometries in the same suitable projected CRS. It does not perform candidate generation, repair, CRS verification, or identity adjudication.
- Self-authored metric tests passed, but no independently supplied gold-standard reconciliation cases or external evaluation of end-to-end correctness were available.
- Dataset-specific projection choices, fuzzy-name policies, match thresholds, repair tolerances, and domain review remain to be set and verified by the implementing agent.
