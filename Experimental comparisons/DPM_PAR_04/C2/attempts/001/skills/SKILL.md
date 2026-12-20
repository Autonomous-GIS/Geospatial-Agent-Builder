# Python GIS monitoring-site identity management

## Purpose and scope

Use this skill to decide whether records represent the same **monitoring site/location**, maintain stable cross-source identities, and produce traceable decisions. It covers source inventory, spatial/attribute linkage, crosswalk design, update handling, and QA in Python. It does **not** decide legal identity or silently define what a site's grain means. A “site” might mean a station, well, sampling point, facility, or instrument; ask the caller or declare a bounded operational definition. Do not conflate a location with measurements, sampling events, projects, sensors, or administrative areas unless the requested entity explicitly is one of those.

Assume records may have organization-specific IDs, names, coordinates, site context, and effective dates; missing or inaccurate fields are possible. No jurisdiction, authoritative registry, schema, positional-accuracy specification, CRS, or universal match radius is assumed. Prefer an authoritative registry and its rules when available. For example, EPA WQX/STORET distinguishes monitoring locations from monitoring activities and results, and its location IDs are assigned by the owning organization; this illustrates why identity grain and ID namespace matter, but is not a universal schema.

## Geographic sampling identity precedes site linkage

**Monitoring-site identity is a claim about the real sampling location and its continuity, not just the nearest similar name or coordinate.** Define what a site represents: an instrument, fixed station, well/sampling depth, river reach, bank, sampling platform or a monitoring network's administrative site.

Describe the measured environmental medium, geographic support, depth/height and microenvironment, observation period, positional uncertainty and source site history. Distinct instruments may share a building while collecting independent observations; one station may retain its identity after a documented coordinate correction or relocation. Different river banks, well depths or local source environments can be meaningfully different despite near-identical coordinates.

Use authoritative IDs and dated provenance as primary identity evidence. Generate distance-based candidates only at a radius justified by coordinate precision and geography. Compare sampling design, station histories, medium, location and time before matching; preserve ambiguous and many-to-one relationships. Keep canonical site IDs distinct from instrument and observation identities, and represent relocation, split, merge or retirement as dated lineage events.

**Scientific decision record:** real monitoring entity and observation support, site geography and time, uncertainty and provenance, evidence for equivalence, candidate radius rationale, unresolved links and the possible effect of a link on spatial patterns and time series.

## Core concepts and decisions

- **Identity grain:** State what one canonical entity represents. One facility can contain multiple stations; different instruments can share coordinates; one station may move or be recorded at different precision. Relationships are often safer than flattening these entities into one row.
- **Source identity versus canonical identity:** A local ID is not necessarily globally unique. Treat it as `(source_or_organization, local_id)` unless the issuing system guarantees otherwise. Keep local IDs and raw values unchanged. Canonical IDs are separate, opaque, stable identifiers, not hashes of mutable names or coordinates.
- **Record linkage versus deduplication:** Linkage joins different sources; deduplication finds repeated records within one source. Both need candidate generation, comparisons, decisions, and evaluation. A similarity score is evidence, not identity.
- **Evidence types:** Prefer verified identifiers with understood scope and continuity rules. Then compare independent attributes: name/aliases, operator, site type, hydrologic/address context, coordinates, dates and monitoring purpose. A matching name can be common; coordinates can be rounded, miscoded, or shared. Contradictions matter; missing values are not agreements or disagreements.
- **Time and lifecycle:** Distinguish relocation, correction, retirement, split/merge, and simple metadata change. Preserve effective dates and history rather than overwriting past decisions. Reuse of a canonical ID is a policy decision, not an automatic consequence of proximity.
- **Cardinality:** Do not assume one-to-one matching. Projects may involve many sites; several source records may refer to one site; multiple stations may be colocated. Enforce one-to-one assignment only when source and domain rules require it. Avoid blind transitive clustering: A≈B and B≈C does not prove A=C.

## Workflow: choose actions by evidence and risk

### 1. Define the task and inventory evidence

Clarify entity grain, source systems, identifiers and their namespaces, update cadence, acceptable false-merge versus missed-match risk, whether decisions must be reversible, and who can adjudicate. Inventory key fields, units, date semantics, coordinate fields/CRS, nulls, known alternate IDs, and provenance. Inspect duplicates within each proposed source key. Keep an immutable/raw layer and derive normalized comparison fields separately.

If identity policy or source semantics are unknown, do useful safe work (profile fields, flag collisions, generate candidates and diagnostics), but leave outcomes unresolved rather than manufacturing definitive IDs.

### 2. Prepare records without destroying evidence

Use pandas for tabular records and GeoPandas for vector data. Normalize only fields whose semantics are understood (e.g. trim whitespace or standardize case in a *comparison* field); preserve original spelling, punctuation, leading zeros, and raw IDs. Track which values were absent versus blank, invalid, or imputed. Normalize Unicode and punctuation carefully; remove directional or facility qualifiers only if domain rules confirm they are non-distinguishing.

A CRS describes how coordinates map to Earth. Confirm it from metadata/source documentation; plausible-looking longitude/latitude is not proof. `set_crs(...)` assigns known CRS metadata without changing coordinate values; `to_crs(...)` transforms values. Never use `set_crs` to repair coordinates that need transformation. Validate coordinate ranges, geometry empties/validity, axis order and units; map a sample against a basemap or trusted reference. For distance matching, reproject both layers to a suitable local projected CRS with known linear units, or use geodesic distance for broad/extreme regions. Projection distortion and area of use matter; “metres” alone does not establish an appropriate CRS.

### 3. Generate candidates broadly, then compare

A Cartesian comparison of N by M records is usually wasteful. Use multiple complementary, explainable candidate routes (e.g. same trusted scoped identifier; normalized name + operator; spatial neighborhood plus broad site/context block). Preserve the route(s) that generated each pair. Blocking is a performance tradeoff and can exclude true matches; measure candidate recall on known links where possible. Do not interpret no candidate as proof records differ.

Spatial proximity is a candidate-generation signal, not an identity rule. Choose a radius from documented coordinate accuracy, site type and operational scale; if that basis is unavailable, expose distances and label candidate/review rather than asserting a universal cutoff. Nearest joins can return multiple equidistant candidates. Keep ties, all plausible candidates, and distances; do not arbitrarily retain the first row. Check CRS units before applying a threshold. Polygon containment or nearest-road snapping is not itself evidence that two records identify the same station.

Compare candidates across independent fields. Exact trusted scoped-ID agreement may be decisive only if ID continuity and entity grain are verified and no strong contradiction exists. Fuzzy names, coordinates, or matching organization alone rarely justify automatic merge. A major distance/temporal/context conflict should trigger review even where names match. Where only weak evidence exists, return unresolved. Use a conservative three-way decision (confirmed match / review / no match) rather than forcing every pair into binary classes. For labeled data, evaluate precision and recall at the intended cost of errors; recordlinkage supports preprocessing, blocking/indexing, comparisons, classification, and evaluation, but algorithm outputs still need domain validation. For large or high-impact registries, benchmark scalability and validation requirements before choosing a library or model.

### 4. Assign and maintain canonical identities

Maintain separate entities/tables rather than replacing source identifiers. A practical minimum is:

- `site`: canonical ID, approved site attributes, current geometry (if policy chooses one), status;
- `source_record`: source name, organization/namespace, local ID, source version/as-of time, raw record locator;
- `link`: source record ↔ canonical ID, status, rationale/evidence, method/model version, reviewer, decision/effective timestamps;
- optional `site_event`/lineage: relocation, retirement, merge, split, correction, successor/predecessor relationships and dates.

This is a pattern, not a mandatory schema. Use an opaque generated ID (UUID or governed sequence) and persist it in a durable registry; do not regenerate based on row order. Store uncertain candidates separately from approved links. Use transactions/uniqueness constraints for source key and canonical mappings appropriate to the cardinality policy. If a previously linked record changes, compare against its prior identity and investigate rather than minting a new ID automatically. New IDs should require a documented rule; mergers/splits should retain lineage and never erase old mappings. Make linkage idempotent: the same unchanged input and mapping history should yield the same output.

### Geographic identity counterexamples

Test independent colocated instruments, distinct depths, upstream/downstream sampling points, relocated sites and corrected coordinates where present. Inspect source history before merging. If assigning a common site ID changes a monitoring hotspot or longitudinal trend, determine whether the change represents genuine continuity or an identity error. Preserve uncertainty rather than fabricating an exact site-to-site crosswalk.

### 5. Verify and publish

Return a crosswalk with source namespace/local ID, canonical ID or explicit unresolved state, match status, evidence/reason, distance and units when used, source snapshot, effective date, and reviewer/model provenance. Summarize input/output counts, missing/invalid keys and geometry, duplicate scoped IDs, many-to-many links, candidate counts, unmatched records, ties, contradictions, and review queue. Avoid representing model scores as calibrated probabilities unless calibration was tested and described.

Check at least:

1. **Key integrity:** no accidental collisions after normalization; identifiers retain source namespace and leading zeros.
2. **Geometry integrity:** known CRS, valid coordinates, plausible mapped locations, documented units, and no planar distance in geographic degrees.
3. **Decision integrity:** every source record has a disposition; many-to-many links are either policy-approved or flagged; ties and contradictions remain visible.
4. **Temporal/stability integrity:** re-running and reordering input rows does not change established IDs; refreshed extracts preserve prior mappings; changed locations/attributes have explicit history.
5. **Accuracy:** inspect false merges and missed links against independent known pairs where available; sample high-confidence, low-confidence, and boundary cases on maps and from source documentation. Self-authored cases are useful software tests but do not establish real-world matching accuracy.

Expected result: an auditable, updateable identity crosswalk and canonical registry, plus transparent unresolved/review cases—not necessarily a complete forced match. Descriptive counts and geometry QA can still be reported when identity evidence is incomplete; clearly separate those from deduplicated site counts.

## Python implementation pattern

API details vary by installed GeoPandas/Shapely versions; check local versions and the current API before deployment. The following is a schematic spatial candidate step, not a site-identity matcher:

```python
import geopandas as gpd

# left/right must already have verified CRS metadata and stable row keys.
# Choose a suitable local projected CRS for this study area (not blindly EPSG:3857).
left_m = left.to_crs(target_projected_crs)
right_m = right.to_crs(target_projected_crs)

candidates = gpd.sjoin_nearest(
    left_m,
    right_m[["source_key", "geometry"]],
    how="left",
    max_distance=policy_candidate_radius,  # CRS units; e.g. metres only if CRS units are metres
    distance_col="candidate_distance",
)
# Preserve all ties and unmatched rows. Next compare IDs, names, context and dates;
# do not automatically equate nearest candidates with identical sites.
```

For larger data, use a spatial index/nearest join to reduce spatial candidate work, plus attribute blocks. Retain original CRS and key fields, candidate provenance, and software/config versions. For non-point or geographic-scale tasks, verify geometry semantics and use an appropriate distance approach. Avoid reducing nearest results to one candidate before tie review.

## Common failure modes

- Matching only on coordinate equality, or merging everything inside an arbitrary radius.
- Treating EPSG:4326 degree differences as metres, assuming all projected CRS units are metres, or relabeling a CRS instead of transforming.
- Treating source-local IDs as globally unique; dropping organization/source namespace; coercing identifiers to numbers and losing leading zeros.
- Treating a monitoring activity, sensor, project, result, or facility as interchangeable with a monitoring location.
- Using one restrictive blocking key and assuming omitted pairs are nonmatches; selecting arbitrary first/nearest candidate when ties exist.
- Removing qualifiers during name cleaning, treating nulls as agreement, or letting one fuzzy-field score override contradictions.
- Recomputing canonical IDs from coordinates/name, using row order, overwriting old crosswalks, or silently applying transitive clustering.
- Reporting precision/recall or confidence without independent labels, and reporting a site count without disclosing unresolved identity cases.

## Evidence notes and assumptions

Official GeoPandas documentation defines CRS as the relationship between coordinates and Earth locations and distinguishes setting CRS metadata from reprojection. Its nearest-join documentation states distances use CRS units and that equidistant neighbors can produce multiple output rows. The Record Linkage Toolkit documentation describes a cleaning/indexing/comparison/classification/evaluation workflow and blocking/comparison options; this supports workflow choices but does not establish accuracy for monitoring sites. EPA's WQX/STORET concepts are used only as a domain example of location/activity distinctions and organization-assigned IDs. No jurisdiction-specific identifier standard, universal distance tolerance, or canonical site schema was identified. Verify current package versions and source-system policies for each deployment.

## References

- GeoPandas, [Projections](https://geopandas.org/en/stable/docs/user_guide/projections.html) and [sjoin_nearest](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html).
- Python Record Linkage Toolkit 0.15, [About and workflow](https://recordlinkage.readthedocs.io/en/stable/about.html).
- U.S. EPA, [Concepts and Definitions for STORET and WQX](https://www.epa.gov/waterdata/concepts-and-definitions-storage-and-retrieval-and-water-quality-exchange).

## Decision rules and supporting evidence

### define_identity_grain

When: Before linking, clustering, or assigning canonical IDs when the requested meaning of 'site' is not explicit or records include station, sensor, sampling-point, activity, or result concepts.

Action: State the entity grain and model related concepts separately (for example site/location versus monitoring activity/result and instrument). Check whether source IDs identify the location or a different entity; retain relationships rather than forcing all records into one site row.

Limits: EPA WQX/STORET terminology is a domain-specific example, not a universal ontology. Do not assume one coordinate = one site or that same facility means same sampling location.

Check: Check the caller's definition and representative source records. Verify that measurements/activities do not become separate site identities and that distinct colocated stations or sampling points are not silently collapsed.

Sources: [Concepts and Definitions for STOrage and RETrieval and Water Quality Exchange | US EPA](https://epa.gov/waterdata/concepts-and-definitions-storage-and-retrieval-and-water-quality-exchange)

### preserve_crs_and_raw

When: When importing or comparing point locations, IDs, names, or source attributes from heterogeneous monitoring records.

Action: Keep raw fields and source provenance; make normalized comparison fields separately. Confirm actual CRS before assigning one; use set_crs only to label known coordinate meaning and to_crs to transform. Before planar distance/nearest operations, transform both datasets to an appropriate local projected CRS with suitable linear units or use a geodesic method.

Limits: Never infer CRS just from plausible coordinate ranges. Projected CRS units are not necessarily metres, and every projection has area-of-use/distortion limitations. Normalize names cautiously; do not discard meaningful qualifiers or leading zeros in IDs.

Check: Inspect CRS metadata and source specifications, check bounds and map sample points against known locations, verify transformed units/area of use, and compare original values to derived normalization fields.

Sources: [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt), [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt), [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt)

### candidate_generation_and_review

When: When linking records across sources or deduplicating within one source, especially when full Cartesian pair generation is impractical or fields disagree.

Action: Define the actual environmental sampling site, medium and geographic support (including depth, bank or local microenvironment as relevant), position accuracy and site-history continuity. Generate candidates through scoped IDs and documented context first; spatial proximity is a candidate filter only after CRS verification and with a geography- and accuracy-based radius. Compare candidates on identifiers, names, location distance, operator, dates and context, then classify confirmed, review or no-match. Keep ambiguity explicit; assess candidate-generation coverage and do not force a nearest-neighbor match.

Limits: Blocking can omit true pairs; a candidate omission is not evidence of no match. Similarity is evidence, not identity. No universal distance or score cutoff is justified. Supervised models require representative labeled examples, including hard negatives.

Check: Measure candidate counts and recall on known pairs when possible; inspect false/missed matches, block disagreements, multiple nearby candidates, and unlinked records. Review high-impact uncertain pairs on a map and against source details.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### stable_canonical_ids_and_lineage

When: When creating cross-source identities or applying a refreshed source extract after a prior linkage release.

Action: Treat source-local IDs as namespaced keys (at minimum source/organization plus local ID) unless the issuing registry guarantees global uniqueness. Create a separate canonical ID independent of row order and mutable names/coordinates; maintain a versioned source-to-canonical crosswalk and decision history. Model relocation, retirement, split, merge, and correction as explicit dated lifecycle/lineage events; review before reusing an old canonical ID.

Limits: A source ID's uniqueness and permanence are source-specific. EPA WQX/STORET is an example of organization-owned IDs, not a general rule for all registries. Do not invent an official identifier or retroactively rewrite downstream identity without lineage.

Check: Rerun with input rows reordered and verify unchanged canonical mappings; test source-ID collisions across organizations; inspect crosswalk cardinality and effective dates; verify merge/split/relocation history remains traceable.

Sources: [Concepts and Definitions for STOrage and RETrieval and Water Quality Exchange | US EPA](https://epa.gov/waterdata/concepts-and-definitions-storage-and-retrieval-and-water-quality-exchange), [Concepts and Definitions for STOrage and RETrieval and Water Quality Exchange | US EPA](https://epa.gov/waterdata/concepts-and-definitions-storage-and-retrieval-and-water-quality-exchange)

### publish_auditable_identity_results

When: Before publishing an identity crosswalk, canonical registry, or changed mapping after refresh.

Action: Emit decision status and rationale/evidence for each mapping; preserve provenance, source key, canonical ID, effective time, and reviewer/model version where applicable. Report unresolved and contested records, duplicate/collision anomalies, candidate ambiguity, and key-level counts. Use independent known links if available; map-review samples and inspect high-risk cases.

Limits: A confidence number alone is not validation; report how it was calibrated and what evidence it represents. Distinguish self-generated examples from independently verified truth. Missing metadata may prevent a match decision but need not invalidate descriptive summaries.

Check: Reconcile input/output record counts, ensure each source record has one explicit disposition, confirm no unintended many-to-many canonical assignments, inspect candidate-distance/tie diagnostics, and sample decisions against authoritative site documentation or local field knowledge.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Conceptual guidance only; no executable helper is included and no passing executable checks were run.
- No independently supplied reference suite was available or passed; semantic correctness and improvement over baseline are unverified.
- Identity grain, source-ID scopes, CRS suitability, positional accuracy, match thresholds, and canonical-ID lifecycle must be set from the caller's jurisdiction and source-system policy.
- Cited documentation supports specific API and data-model facts, not universal matching thresholds or site-identity conclusions. Validate against independent known links and local data before operational use.
