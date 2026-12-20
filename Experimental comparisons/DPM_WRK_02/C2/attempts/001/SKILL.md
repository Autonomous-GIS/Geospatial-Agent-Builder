# Python GIS road inventory preparation

## Purpose and boundaries

Prepare vector road-inventory data for analysis or handoff without silently changing its meaning. Typical inputs are one or more line layers (GeoPackage, Shapefile, GeoJSON, file geodatabase, database extract) and optional reference layers. Typical outputs are a preserved source copy, a prepared line layer, a QA/reject/candidate report, and a concise transformation log. Use GeoPandas with Shapely/pyproj and GDAL-backed I/O where available; check installed versions and drivers before using version-specific APIs.

This skill does not define a jurisdiction's authoritative road schema, class remapping, legal status, network-routing rules, positional accuracy, or tolerances. Ask for these if they change the result. If unavailable, make conservative descriptive checks, preserve original fields/geometry, label assumptions, and flag candidates rather than asserting corrections. Never overwrite source files.

## Road geography governs inventory repair

Road features are representations of a **transport system with different physical and legal meanings**, not anonymous connected lines. Before repairing, snapping or deduplicating, determine what the inventory must support: mapped road length, engineering assets, roads available to pedestrians or vehicles, truck routing, emergency access or reporting by jurisdiction.

A motorway may physically cross a local road at a different grade without a usable junction. Two centerlines along a divided highway may be separately meaningful carriageways. An alley, ramp, private track, temporary closure or ferry link may be eligible for one transport question but not another. Identify feature type, road class, access restrictions, direction, physical layer/bridge/tunnel information, maintenance date and original geometry precision.

**Let the network process determine the transformation:** repair topological errors only where the intended mode can actually move between segments; derive snap tolerance from source accuracy and plausible physical connection, not a convenient number of meters. Preserve cross-boundary routes if the subsequent analysis depends on regional accessibility. Do not collapse nearby or overlapping segments unless identities and represented assets justify it.

An apparently disconnected town may reflect absent source roads, a legitimate barrier or bad intersection preprocessing. Preserve raw and revised geometries with audit lineage, and test the resulting network's connectivity and mapped physical features rather than only zero invalid-geometry counts.

**Scientific decision record:** intended road user and geographic process, feature/asset ontology, source accuracy/date, topology rules, supported corrections, unresolved ambiguities and the analysis affected by each modification.

## Work pattern: profile first, transform second

1. **Establish the data contract.** Identify layer(s), feature meaning (road centerline vs carriageway edge, link vs route), date/source, identifier, expected geometry family, CRS, coverage and downstream use. Inspect all layer names, columns, dtypes, geometry types, null counts, unique/domain values, duplicate IDs, bounds, and feature counts. Save input file hashes or immutable copies when reproducibility matters. Keep a stable source row key; do not rely on dataframe index as a persistent ID.
2. **Build a baseline.** Record CRS, bounds, geometry-type counts, empties, null geometries, validity, zero-length lines, length summary in meaningful units, null/domain profiles, key uniqueness, and suspicious overlap/connectivity candidate counts. A baseline makes later changes measurable.
3. **Apply only requested/justified transformations.** Keep raw fields and geometry (or a source layer) and write normalized fields alongside them. Log operation, parameters, software versions, input/output counts and rejected/flagged feature IDs.
4. **Re-open and verify outputs.** File creation is not proof of correct export. Test the actual saved layer and report any loss or coercion.

## CRS and measurement decisions

A CRS gives coordinates their earth-location meaning. `gdf.crs` being absent is not evidence for a particular CRS. First establish the source CRS from authoritative metadata or a reliable control reference. `set_crs(...)` labels existing coordinates; it does **not** move them. Use it only when the coordinates' actual CRS is known but metadata are missing/wrong (record the evidence). `to_crs(...)` transforms coordinates from a correctly identified CRS. Never use `set_crs(target)` as a substitute for reprojection, and do not override known CRS merely to suppress a mismatch.

For lengths, buffers, nearest distances, and snapping, use an appropriate local projected CRS with known linear units and suitable area of use; geographic longitude/latitude values are angular, not metres. EPSG:3857 is not a universal precision CRS. For broad/multi-zone coverage select a suitable projection or geodesic method based on accuracy requirements; document it. Check source/target CRS, axis/bounds plausibility, transformed extents, known control positions and units. Reproject only as needed for analysis/export, retain declared CRS in every output, and beware that reprojection transforms vertices and represents segments as straight between vertices (densify only where the use case/curvature demands it).

Typical pattern (after confirming metadata and target suitability):

```python
import geopandas as gpd
roads = gpd.read_file("input.gpkg", layer="roads")
if roads.crs is None:
    raise ValueError("CRS unknown: establish it from source metadata before measurement")
metric = roads.to_crs("<appropriate projected CRS>")  # choose for the actual location/use
metric["length_m"] = metric.geometry.length  # units only if CRS units are metres
```

## Geometry and line inventory

Road features are commonly `LineString` or `MultiLineString`; don't assume one record equals one continuous street, a single segment, or a routable edge. Check `None`, empty, zero-length, unexpected point/polygon/collection geometry, Z/M dimensions, and validity separately. Shapely validity is not a road-network topology test; a crossing, gap, disconnected endpoint or duplicate edge may be syntactically valid.

- **Empty/null/unreadable:** quarantine or flag with stable source ID and reason; do not silently drop.
- **Wrong geometry family:** inspect source contract. Extracting line pieces from `GeometryCollection` may discard non-line parts; do so only under an explicit policy and log parts/features. Rejecting/retaining mixed types may be safer than a forced cast.
- **Invalid geometry:** inspect why and sample the before/after changes. Shapely `make_valid` is not guaranteed to return a line of the expected type; it can return a `GeometryCollection`. For road lines, do not run a polygon-oriented “fix all” blindly. Preserve original, apply a version-supported repair only where needed, extract intended linework only by an explicit rule, then assert expected geometry type, nonempty status, validity and length/count effects. Quarantine cases where intended road meaning is unclear.
- **Multipart / splitting / merging:** preserve feature identity and attributes. Splitting at intersections changes row counts/IDs; merging can erase segmentation, route attribution and junction information. Do not dissolve or line-merge by default. Decide whether downstream wants inventory assets, centerline links, or an undirected network graph.

Compare before/after geometry counts, type distribution, length totals and feature-level geometry differences. Review outliers and map candidate changes. Geometry changes can be substantial even when software reports success.

## Network topology, endpoint gaps, intersections, snapping

Distinguish **planar geometry** (lines cross in XY) from **physical/routable connectivity**. Grade-separated road links can cross in XY without connecting; bridge/tunnel, elevation, level, node IDs, access and direction attributes may determine connectivity. Official OS NGD guidance is one dataset-specific illustration: a shared Road Node at different grade-separation values does not permit movement. Do not treat this model's fields as universal.

For descriptive QA, use a spatial index to find candidate line intersections, endpoints near other endpoints/linework, dangling endpoints, overlaps, and disconnected components. Define endpoint logic explicitly (line endpoints vs all vertices; exact vs near; intersection interior vs endpoint). Inspect grade separation and source topology fields before interpreting any candidate. Some dead ends and cul-de-sacs are real; disconnected components may be legitimate islands, private roads or coverage gaps. Report candidates by stable IDs and distance/attributes rather than silently modifying them.

Snap only for a documented objective and with an explicit tolerance derived from positional accuracy, units, scale and application requirements—not a magic universal number. First project to suitable units, make a candidate-only change, retain originals, and compare endpoint gaps, component counts, geometry validity/simplicity, lengths and unintended new intersections. Snapping can miss potential snaps and can damage validity/simplicity. Do not snap across different levels, carriageways or assets. If a defensible tolerance or source topology is unavailable, report near-misses rather than snapping. Graph construction must preserve direction, one-way/access restrictions, turn restrictions and grade separation; a 2D geometric graph is not automatically routable.

## Attribute normalization and identity

Profile before mapping: field names/types, null/blank/sentinel values, unique values, casing/whitespace, units, identifier uniqueness, and cross-field contradictions. Maintain a data dictionary with source field → normalized field, domain mapping, units, null/sentinel handling, provenance, and confidence. Keep raw source values or an untouched source layer. Do not conflate unknown, not applicable, prohibited, and false; never invent absent road classes, names, directionality, speed, access, or asset IDs. Convert types only after checking malformed values, leading zeros, overflow, and whether identifiers are labels rather than numbers.

When joining reference data, inspect key uniqueness and join cardinality before merging; use an explicit expected relationship (e.g. one-to-one or many-to-one), count unmatched rows and duplicated matches, and avoid accidental row multiplication. Retain source IDs and reference/version lineage. Class mappings should follow a supplied authority/code list and preserve unmapped values as explicit unknown/unmapped, not guessed defaults.

## Duplicate and overlap candidates

Exact duplicate records, exact duplicate geometries, reversed coordinate order, coincident centerlines, parallel carriageways and overlapping linear assets are different phenomena. Detect candidates using stable asset IDs, geometry equality/normalized equality, spatial overlap/near-distance, and relevant attributes (road name/class/level/source/date), preferably in a suitable projected CRS for distance. A shared name or overlap alone is not identity. Divided roads, ramps, dual carriageways, jurisdictional overlaps and temporal/source versions can be legitimate.

Produce candidate pairs and reasons; reconcile only under a documented authoritative precedence/identity rule. If removal is approved, preserve the winning ID, rejected IDs, rationale, and before/after counts. Otherwise mark for review. Avoid wholesale `drop_duplicates()` on geometry or attribute subsets.

### Geographic connectivity test

Inspect a grade-separated intersection, divided highway, route crossing an administrative boundary, legitimate cul-de-sac and parallel access road where available. Confirm that repaired geometry does not create impossible turns, erase independent carriageways or block legitimate travel. Compare changes in reachable network components under the intended transport mode and investigate whether an apparent gap is physical or due to missing inventory. A visually tidy line layer is not evidence that routing topology is scientifically correct.

## Output and QA

Choose a format with the recipient and driver/schema needs in mind. GeoPackage is often useful for multiple layers and richer field names/types; Shapefile has legacy schema/type constraints; GeoJSON is convenient for interchange but coordinate/size considerations apply; database formats suit managed workflows. This is a practical default, not a mandate. Inspect available GDAL/engine support. Explicitly set layer, driver, output CRS and field types where needed; do not assume every in-memory pandas value can be stored unchanged.

On the written output, reopen the exact layer and verify:

- expected layer exists; CRS and geometry type(s) are correct; bounds are plausible;
- feature count reconciles: input = retained + explicitly rejected/filtered (account for approved one-to-many splitting); stable IDs behave as intended;
- no unexpected null/empty geometries; geometry family, lengths and invalidity meet the stated contract;
- output schema, field widths/types, encodings, nulls and value domains survived round trip;
- length totals/distributions and representative locations are plausible; changed geometries and topology candidates have been reviewed;
- join cardinality, unmatched IDs, duplicates and filtering decisions are reported;
- QA report, transformation log, source lineage, CRS/tolerance/mapping assumptions and Python/GeoPandas/Shapely/GDAL/PROJ versions accompany deliverable.

Where possible, compare geometry/attributes after read-back rather than assuming byte-identical output; coordinate precision and driver conversions can differ. Keep a rejects/issues layer or machine-readable report with ID, test, reason and disposition. A “pass” means checks met the declared contract, not that the road inventory is complete, legally authoritative or safe for routing.

## Common failure modes and expected result

- **Assigning instead of transforming CRS:** coordinates are reinterpreted in the wrong place; catch via control/bounds checks.
- **Measuring degrees as metres:** meaningless lengths/tolerances; inspect CRS units and reproject/geodesically measure.
- **Blind repair, simplify, dissolve, merge or snap:** removes segmentation or creates false connections; preserve originals and inspect change deltas.
- **Treating 2D crossing as junction:** bridges/flyovers become false turns; consult grade/elevation/node metadata and flag ambiguity.
- **Over-aggressive deduplication:** removes valid assets; use ID + context and human/authoritative reconciliation.
- **Silent null filling or generic class mappings:** changes semantics; retain raw values and document explicit domain rules.
- **Unstable IDs from row order/index:** output lineage breaks; create/retain stable key before filtering/reordering.
- **Trusting write success:** driver truncation/coercion/CRS loss goes unnoticed; reopen and round-trip validate.

Expected deliverable: a reproducible prepared line layer only to the degree supported by the source and contract, with unchanged provenance, an issues/candidate report, and a clear account of unresolved uncertainty. If evidence is incomplete, prefer a useful descriptive inventory plus limitations over unsupported “cleaned” network claims.

## Evidence and applicability notes

See recorded decision rules/references in the skill package. The supporting official references are GeoPandas projection and I/O documentation, Shapely `make_valid` documentation, PostGIS `ST_Snap` documentation, OS NGD road network documentation, and Esri Roads and Highways documentation for overlapping centerlines. APIs and fields are version-/dataset-specific; use those sources for their described semantics, not as universal jurisdictional standards.

## Decision rules and supporting evidence

### crs-dont-relabel-to-transform

When: CRS is missing, suspect, mismatched, or measurements/distances are needed.

Action: Establish coordinate meaning from trustworthy metadata/control first; assign CRS only to label known coordinates, and reproject with to_crs for transformation. Measure distances/lengths in suitable projected units or use a justified geodesic method; verify bounds and controls.

Limits: Do not infer CRS from a plausible-looking extent alone or use a universal projected CRS for all regions. GeoPandas behavior/API is version dependent; suitability is use and area specific.

Check: Compare known control locations and plausible bounds before/after. Confirm expected CRS metadata on output and verify units before reporting length or tolerance values.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### geometry-repair-preserve-line-contract

When: Features are null, empty, invalid, unexpectedly typed or need repair before analysis/export.

Action: Inventory geometry issues, preserve originals, repair only with an explicit rule, then test line type, emptiness, validity and change in counts/lengths; quarantine ambiguous outputs such as collections rather than coercing them silently.

Limits: make_valid does not guarantee intended road semantics or expected line type. Shapely version, algorithm and keep-collapsed settings affect behavior; do not treat validity as network topology.

Check: Compare geometry types, empty/valid counts, feature counts and lengths before/after; inspect representative geometries and ensure every retained record meets the declared line-family contract.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html)

### topology-grade-aware-snap

When: Road endpoints/gaps/intersections are being checked or snapping/network connectivity is proposed.

Action: Define the actual transport-mode connectivity, physical road layer, authorized turns and road assets before interpreting coincident lines as junctions. Treat spatial proximity/intersection as a candidate, consult source node/level/bridge/tunnel/direction data, and snap only for a defined objective using an accuracy-derived tolerance; otherwise report candidates without modifying data.

Limits: XY intersection does not establish real-world connectivity. Tolerance is data/use specific; snapping can omit candidates and may damage simplicity/validity. OS grade-separation fields are only an example for that dataset.

Check: Compare candidate junctions/endpoints, component counts, geometry validity/simplicity, length changes and new intersections before/after; inspect grade-separated cases and sample changes.

Sources: [Road network | OS National Geographic Database](https://docs.os.uk/osngd/using-os-ngd-data/os-ngd-transport/transport-networks-in-the-os-ngd/road-network), [ST_Snap](https://postgis.net/docs/ST_Snap.html)

### attributes-preserve-domain-semantics

When: Renaming, type conversion, domain normalization, classification mapping or enrichment is proposed.

Action: Profile field values and null/sentinel meanings first; preserve source values and IDs, define explicit source-to-target mappings with units/provenance, and retain unmapped or ambiguous values as reviewable rather than guessing.

Limits: No universal road schema or domain mapping. OS field names/semantics are specific to its product. Joins require explicit cardinality and treatment of unmatched/multiple references.

Check: Compare source/output null and value frequencies, key uniqueness, mapping tables and join row counts; manually inspect unmapped values and confirm the expected domain from the governing data dictionary.

Sources: [Road network | OS National Geographic Database](https://docs.os.uk/osngd/using-os-ngd-data/os-ngd-transport/transport-networks-in-the-os-ngd/road-network)

### duplicates-flag-before-delete

When: Exact/near-coincident road features or repeated attributes are detected.

Action: Create candidate pairs using stable IDs, geometry and relevant attributes; reconcile only when an authoritative identity/source policy shows they duplicate the same asset. Otherwise retain and flag. Record winner/rejected IDs and reasons for approved removal.

Limits: Overlap can represent concurrent route associations, divided roads, ramps, jurisdictions, or data errors; exact coordinate equality alone does not establish asset identity.

Check: Report exact and near-duplicate pair counts separately; inspect candidates with attributes/source lineage; reconcile retained + removed records to the baseline and verify no meaningful asset/route attribution was lost.

Sources: [Removing duplicate centerline geometry—ArcMap | Documentation](https://desktop.arcgis.com/en/arcmap/latest/guide-books/extensions/roads-and-highways/removing-duplicate-centerline-geometry.htm)

### output-roundtrip-validate

When: Writing a prepared road inventory to an interchange or operational format.

Action: Choose a format/driver from recipient requirements, validate field types and layer/geometry requirements, write to a new destination, reopen the exact layer, and compare CRS/schema/counts/geometry and key values with the intended output.

Limits: Available drivers and formats vary by GDAL/build/engine; supported field types and geometry-column behavior vary by format. Successful write is not proof of round-trip fidelity.

Check: Reopen with the intended reader/driver and compare layer/CRS, counts, schema, null/domain values, bounds, geometry types and representative geometry/length; reconcile any conversions and retain warnings.

Sources: [Reading and writing files — GeoPandas 1.0.1+0.g747d66e.dirty documentation](https://geopandas.org/en/v1.0.1/docs/user_guide/io.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Conceptual guidance only; no executable helper functions were included, so no executable checks were run.
- No independent reference suite was available/passed; compare_skill responses are advisory and do not establish correctness or improvement.
- Rules rely on documentation for particular software products/datasets; API and data-model details vary by package version, driver, source schema and jurisdiction. CRS, mappings, positional accuracy and connectivity tolerances must be determined for each dataset.
- Does not prove source completeness, legal/asset authority, routing correctness, or fitness for safety-critical use.
