# Python polygon adjacency analysis

## Capability and scope

Use this guide to determine and compute relations between polygon features, then validate and communicate the resulting neighbor table or graph. It covers common planar vector workflows with GeoPandas/Shapely; it does not impose a single meaning of “adjacent.” No dataset, CRS, library version, topology standard, or output schema is assumed. Ask for the intended relation and tolerance when they change the result; otherwise state the adopted definition explicitly. Do not make legal/administrative contiguity claims without the governing rule.

## Geographic interaction defines adjacency, not geometry alone

**Polygon adjacency is a model of a real spatial relationship whose relevance depends on what the polygons represent.** Counties, watersheds, habitat patches, neighborhoods and service districts may share borders yet interact through very different geographic processes. Before selecting Queen, Rook or a graph algorithm, articulate whether the task concerns physical passage, ecological connectivity, political border sharing, diffusion or statistical neighborhood effects.

A pair of regions touching at one vertex is a valid Queen neighbor but may offer no usable route, water exchange or substantial contact. An island and its nearby mainland might interact via a bridge or ferry despite having no shared polygon boundary. Two watersheds can share a divide without connected surface flow. A network interchange can cross a mapped administrative border without meaningful road access to nearby places. For scientific interaction choose the mechanism first and decide whether topology is even the right representation rather than a functional/network or distance-based relation.

Investigate positional accuracy, official boundary versions, multipart islands, holes, slivers and boundary generalization before applying a contact-length tolerance. A tiny shared edge may be source digitization noise or an ecologically important corridor; thresholding should follow domain scale and accuracy. Decide how legitimate overlaps and disconnected parts should be handled before building the adjacency graph.

**Decision record:** geographic entities, hypothesized interaction, boundary/vertex/edge meaning, source scale, allowed cross-border relations, tolerance rationale and interpretations unsupported by purely planar adjacency.

## 1. Define the relation before coding

“Adjacent” is ambiguous. Choose and name the criterion:

- **Boundary contact / touches:** the polygons share at least one point, with no shared interior. Shapely `touches(A, B)` includes vertex-only contact as well as edge contact. It excludes overlapping interiors.
- **Edge-contiguous:** boundary contact with positive-length shared boundary. Use `touches` plus `A.boundary.intersection(B.boundary).length > 0`. To suppress sliver contacts/noise, require a user/domain-chosen minimum length; document its units and rationale. Exact positive length alone is sensitive to coordinate precision.
- **Within a distance:** include pairs whose minimum separation is at most a specified distance. This is not topological touching; use an explicitly chosen threshold in a suitable projected CRS and use a distance predicate/query when supported, then verify actual distance.
- **Other rules:** e.g. exclude water-separated contacts, count only selected administrative boundaries, or apply a domain standard. Encode that rule as an additional, testable filter rather than implying the geometry predicate handles it.

`intersects` is usually too broad when the intention is contiguity because it also accepts overlap and containment. `overlaps` is not a neighbor predicate: it misses edge contacts and identical polygons. A polygon pair touching at only a point may be adjacent under one convention and not another. Confirm with representative cases before running a full dataset.

## 2. Preflight and decide whether to alter geometry

1. Inspect input CRS, geometry column, types, stable feature IDs, missing/empty geometries, validity, and duplicate IDs. Check whether features are expected to form a non-overlapping coverage; validity alone does not establish coverage or correctness.
2. Shapely/GEOS predicates are planar. For distance thresholds and meaningful shared-boundary lengths, transform to a projected CRS appropriate to the region and whose units are understood; a geographic longitude/latitude CRS does not yield metre lengths. Topological predicates typically use coordinates as given, but bad CRS/unit assumptions still undermine distance and metric interpretation.
3. Keep originals. Report invalid/missing features and decide whether to exclude or repair them based on requirements. If repairing (for example `make_valid`), inspect the resulting types: repair may produce multipart, collection, lower-dimensional, or empty results. Do not silently discard pieces or assume repair preserves adjacency. Snapping, buffering, precision reduction, exploding, and dissolving can all alter relationships; apply only with a documented justification and compare results before/after.
4. Clarify feature identity: a multipart feature is one graph node unless the user asks to explode parts. Duplicated geometries may yield unusual contacts and should be handled explicitly, not silently deduplicated.

## 3. Choose a computation strategy

For a few polygons, a brute-force pair loop is transparent and useful as a reference implementation. For larger data, use a spatial index (GeoPandas spatial join/index or Shapely `STRtree`) to reduce candidate pairs, then apply the exact selected predicate/measurement. An STRtree indexes 2D axis-aligned geometry bounds; its returned indices refer to the exact order used to construct the tree, not feature IDs. Map indices through a stable ID array. Multipart features with dispersed components can have loose bounds and reduce index efficiency.

For Shapely 2, `STRtree.query(geometries, predicate="touches")` can return index pairs for matching geometries. Remove self-pairs, retain one orientation (e.g. `i < j`) for an undirected edge list, and map back to original IDs. Pin/inspect installed versions: older Shapely/GeoPandas APIs and return conventions differ. For edge-contiguous neighbors, calculate shared-boundary length on predicate candidates; keep the length as an edge attribute if useful. For distance neighbors, use an index distance query if supported by the installed GEOS/Shapely version, otherwise generate safe candidates and check exact geometry distances. Never treat bounding-box hits alone as adjacency.

A Shapely 2 helper is provided in `adjacency.py`. It expects valid polygonal geometries or `None`, stable IDs, and an already selected definition. It returns canonical undirected ID pairs and, for edge mode, shared-boundary length in coordinate units. It intentionally fails on missing/empty/invalid geometry rather than repairing it invisibly. For minimum length, convert the requirement to the geometry CRS units before calling.

## 4. Reference implementation workflow

```python
import geopandas as gpd
import shapely
from adjacency import polygon_adjacency

gdf = gpd.read_file("polygons.gpkg")
id_col = "feature_id"
assert gdf[id_col].notna().all() and gdf[id_col].is_unique
assert gdf.crs is not None

# Review diagnostics first; do not automatically alter the source.
geom = gdf.geometry
print(gdf.crs, geom.geom_type.value_counts(dropna=False))
print("missing/empty:", (geom.isna() | geom.is_empty).sum())
print("invalid:", (~geom.is_valid).sum())

# This assumes the chosen meaning is positive-length shared boundary.
edges = polygon_adjacency(
    gdf[id_col].tolist(), geom.tolist(), mode="edge", min_shared_length=0.0
)
# `edges` is a list of (id_a, id_b, shared_length_in_CRS_units).
```

This is a template, not a turnkey data-cleaning policy. Choose `mode="touches"` if vertex-only contact should count. For a threshold distance, implement the distinct distance relation rather than reusing either mode. If geometry validation fails, resolve the source/repair decision first. The helper requires Shapely 2 and NumPy.

## 5. Output model and expected outcomes

Represent undirected adjacency as one edge row per pair, with columns such as `source_id`, `target_id`, relation/method, and optional shared-boundary length or distance. Sort/canonicalize IDs only when their values are comparable; otherwise use stable integer positions to orient edges and preserve original ID order. For a directed neighbor table, explicitly create reciprocal rows. A graph representation (e.g. NetworkX) is optional and should be derived from the validated edge table.

Expected properties for symmetric geometry relations: no self-links, no duplicate undirected edges, each ID belongs to the source dataset, and reversing a pair does not change its relation. A polygon with no qualifying neighbor is an isolate, not necessarily an error. Boundary-touch and edge-only counts can differ; proximity may connect separated polygons. Overlap between features is a data/topology condition, not an adjacency edge under the usual touch/edge definitions.

### Geographic adjacency counterexamples

Inspect a vertex-only contact, a narrow shared corridor, a multipart island, overlapping jurisdictions, and polygons whose borders changed with source vintage when present. Verify that edges in the computed graph correspond to the declared geographic relationship and that missing links reflect real separation rather than coordinate mismatch. Where functional movement matters, compare planar adjacency against actual network/transport connections before interpreting a cluster or access pattern. A correctly calculated shared boundary is not proof of social or ecological interaction.

## 6. Verification and failure diagnosis

- **Golden geometry fixture:** include two polygons sharing an edge, two meeting only at one vertex, overlapping polygons, a gap, and a disjoint pair. Assert touch mode includes edge and vertex contact only; edge mode includes edge contact only; self-pairs never appear. Include a multi-part or null/invalid case to confirm the selected policy.
- **Independent comparison:** on a small subset, compute every `i < j` pair by direct exact Shapely predicates/measurements and compare the pair set and metrics to the indexed result. This detects index-result mapping, filtering, and omitted-candidate mistakes.
- **Structural assertions:** IDs are non-null/unique; pairs are unique and canonical; no self-pairs; every endpoint exists; edge attributes are finite and nonnegative; directed expansion is symmetric for a symmetric relation.
- **Plausibility review:** inspect degree distribution, isolates, unusually high-degree nodes, shared lengths, spatial plots, and examples of both accepted and rejected pairs. These are diagnostic clues, not universal constraints (islands, multipart features, overlaps, holes and gaps may be legitimate).
- **Sensitivity:** where precision, repair, or a minimum length matters, compare pair sets across plausible documented settings and inspect changed pairs. Do not choose a threshold merely to force a visually pleasing graph.
- **Reproducibility:** record data identifiers/source, CRS, library versions, definition/predicate, distance or shared-length threshold and units, geometry edits, and output counts.

Common errors include confusing `touches` with edge-sharing; using `intersects` and admitting overlaps; measuring lengths in degrees; relying on a projected CRS without checking units/area of use; treating a spatial-index candidate as a final relation; mapping tree indices against reordered rows; retaining both `(A,B)` and `(B,A)` unintentionally; failing to exclude self-pairs; and repairing/snapping geometries without auditing topology changes.

## Evidence and validation status

The core predicate/index/validity behavior is based on official Shapely API documentation referenced by the recorded decision rules. The helper is an illustrative Shapely 2 implementation, not a universal GIS rule or a substitute for a domain contiguity definition. No project dataset was available. In this build, `adjacency.py` was manually executed on Shapely 2.2.0 and checked against an all-pairs predicate reference for edge, vertex, overlap, gap, disjoint, threshold, singleton, and invalid-input cases. This was a self-authored local check, not an independent evaluator suite or formal `run_checks` run; validate in the target environment before production use.

## Decision rules and supporting evidence

### define_boundary_contact

When: The task asks for polygons that meet at any point without sharing interior area, and no domain definition overrides the ordinary topological meaning.

Action: First identify whether the relevant geographic relationship is legal border sharing, physical movement, ecological exchange or statistical neighborhood interaction; verify that polygon contact represents that process. Use the topological touches predicate for candidate pair testing only when planar contact is scientifically appropriate; explain that point-only vertex contact is included. For edge-contiguity, require the length of the intersection of polygon boundaries to be positive or exceed an explicitly chosen minimum in suitable units.

Limits: Touches alone does not distinguish vertex contact from shared edge; do not infer positive shared edge from touches. A numeric minimum depends on coordinate units and precision. Overlapping polygons do not count as touching.

Check: Test hand-built polygons meeting along an edge, at one vertex, overlapping, and separated by a gap; expected results must match the explicitly named relation.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.touches.html)

### spatial_index_pairs

When: Many geometries make an all-pairs comparison too costly and the environment supports Shapely 2 STRtree.

Action: Build an STRtree on the same ordered geometry sequence, query candidate pairs, apply an exact predicate/metric as needed, map returned indices through a stable ID array, discard self-pairs, and canonicalize undirected pairs. For edge-only adjacency, query touches then compute boundary intersection length.

Limits: STRtree indexes axis-aligned 2D bounds; candidates may include false positives unless a predicate is supplied. STRtree indices refer to construction-order geometries, not source feature IDs. API and return shapes differ in older Shapely versions; verify installed version. Large multipart envelopes can reduce index efficiency.

Check: On a small fixture compare indexed pairs to brute force exact tests. Confirm all indices map to the original ordered IDs, and test both a one-query and array-query return shape against the installed API.

Sources: [STRtree — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/strtree.html), [STRtree — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/strtree.html)

### geometry_preflight

When: Input polygons may contain missing, empty, invalid, nonpolygonal, duplicate, overlapping, or precision-related issues.

Action: Inspect CRS, geometry types, empties, validity, and IDs before analysis. Preserve a source copy; report invalid/missing features. Repair only with a stated method and review output types and changes; retain polygon components deliberately and never silently buffer/snap/dissolve. Recompute adjacency after edits and compare changed pair sets.

Limits: Validity means well-formedness, not fitness as a non-overlapping coverage. Repair can change dimension/type or topology. Geometry engines use planar coordinates; proximity thresholds and shared boundary lengths require an appropriate projected CRS with understood units; no universal tolerance is implied.

Check: Record counts of missing/empty/invalid and geometry types before and after edits; inspect representative changes and run the adjacency suite again on edited data.

Sources: [Shapely 2.0.2 documentation](https://shapely.readthedocs.io/en/2.0.2/reference/shapely.is_valid.html), [Shapely 2.0.2 documentation](https://shapely.readthedocs.io/en/2.0.2/reference/shapely.is_valid.html)

### relationship_integrity

When: Adjacency will be stored or summarized as an edge list, neighbor table, or graph.

Action: Use stable unique feature IDs and store each undirected pair once in canonical order. For a directed neighbor table, include reciprocal rows intentionally. Exclude self-links, retain requested edge attributes such as contact length, and document predicate/tolerance/CRS and preprocessing.

Limits: Degree distributions, symmetry, and Euler-style intuitions are diagnostics, not proof of completeness; real datasets may contain islands, multipart features, gaps, holes, or overlaps. Keep separate concepts for shared edge, point touch, and distance-based neighbor.

Check: Assert unique non-null IDs, no self-pairs, no duplicate canonical pairs, symmetry when expanded to directed edges, valid referenced IDs, and compare selected edges/nonedges with exact geometry tests.

Sources: [STRtree — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/strtree.html)

### planar_units

When: The chosen relation depends on a distance or shared-boundary length, or input contains Z coordinates that might be mistaken as 3D adjacency.

Action: Treat Shapely operations and measurements as planar XY; select a suitable projected CRS and inspect units before applying distance or length thresholds. Explicitly state that Z is ignored for topology/indexing. For merely topological exact coordinate contact, retain awareness that coordinate precision and CRS transformation may affect alignment.

Limits: A projected CRS is not automatically appropriate everywhere and does not imply distortion-free measurements. This rule does not select a projection or tolerance for the user; those depend on region, units, and task scale.

Check: Record the CRS and units; confirm distances/lengths use intended units and include a test where XY is identical but Z differs to ensure no 3D interpretation was assumed.

Sources: [The Shapely User Manual — Shapely 2.2.0 documentation](https://shapely.readthedocs.io/en/stable/manual.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional: no formal run_checks execution was available in this build; helper received only self-authored local manual fixture checks on Shapely 2.2.0.
- No independently supplied reference suite or project dataset was evaluated; semantic correctness for unseen data is not established.
- Helper requires Shapely 2 and valid Polygon/MultiPolygon geometries; repair policy, CRS selection, tolerance, and domain-specific contiguity remain caller decisions.
