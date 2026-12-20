# Python GIS spatial data integrity testing

## Purpose and boundaries

Use this skill to plan, implement, and interpret reproducible integrity checks for vector GIS layers and their attribute tables. Inputs may be GeoPackage, Shapefile, GeoJSON, GeoParquet, database exports, or similar; inspect actual driver/layer behavior instead of assuming formats expose identical fields. The caller's data contract and intended use determine what constitutes a defect.

Integrity testing can establish that data obey a stated structural or spatial rule. It cannot, by itself, establish positional accuracy, completeness, correct interpretation of the real world, or legal/domain truth. Do not invent universal tolerances, allowed-value lists, or topology rules. Raster integrity, cartographic review, authoritative surveying, and complete legal/cadastral review are outside scope.

## The geographic phenomenon determines integrity requirements

**A geometrically valid vector dataset is not automatically an accurate representation of a geographic process.** Decide what each record represents and the spatial relationships required by the scientific question before inventing constraints.

First establish whether a feature is a parcel, road, water body, habitat patch, census area, event location or network edge. Determine whether boundaries encode legal jurisdiction, physical connectivity, reporting support or an approximate extent. A polygon gap may be a legitimate waterway or an invalid hole in a required exhaustive partition; a line intersection may be an overpass rather than a network node; a zero-area intersection may be meaningful boundary contact.

Derive required checks from real geographic behavior: expected unique real-world feature identities, positional reference and survey/source scale, declared coverage completeness, topology and allowed overlaps, temporal support and attribute population/units. Distinguish source uncertainty from software failures and do not repair slivers or simplify complex shapes until their geographical role is understood.

**Decision contract:** scientific objective, feature ontology, geographic constraints, observation accuracy, acceptable errors, evidence used to define validity and which checks are merely exploratory. Geometric validity, topology, completeness and real-world accuracy must receive separate conclusions.

## Plan the tests

First gather the layer(s), source/version, intended use, authoritative schema or specification, expected CRS, geometry family/dimensionality, stable identifier, domain/reference tables, and relevant tolerances. Record unknowns rather than silently filling them in. Separate results into:

- **Contract failures:** contradicted explicit requirements; suitable for pass/fail gates.
- **Diagnostics/warnings:** unusual or potentially risky patterns without an authoritative rule.
- **Unknown/skipped:** required information is missing, so a conclusion cannot be supported.

Select checks by risk. A useful test matrix considers:

| Dimension | Example tests (only apply where justified) |
|---|---|
| File/layer | Can the expected layer be opened? Driver, layer name, count, encoding, and read/write behavior. |
| Schema | Required/extra fields, field types, nullability, geometry column/type, declared CRS. |
| Geometry presence | Null/missing, empty, unexpected geometry family, mixed dimensions/types. |
| Geometry validity | OGC/GEOS validity and reason, especially for polygons/multipolygons. |
| Coordinates/CRS | CRS is known and appropriate; coordinates fall in plausible bounds for the stated CRS/area. |
| Attributes/keys | Required nulls, key uniqueness, foreign-key orphans, domain and cross-field rules from contract. |
| Spatial relations | Containment, overlaps, gaps, adjacency, coverage, network connectivity, or cross-layer alignment when specified. |
| Plausibility | Counts, bounds, duplicates, size/distribution outliers for investigation—not automatic failure without a rule. |

For a dataset with no specification, still report descriptive checks (counts, schemas, CRS metadata, missing/empty/invalid geometries and examples), but label their interpretation as limited. A green report means only that the implemented tests passed.

## Python implementation patterns

Assume GeoPandas 1.x, Shapely 2.x, and Pyogrio/Fiona/GDAL available. Pin and report actual versions; adjust APIs for the installed versions. Use a stable source key (`id_col` below is a placeholder) and retain source data read-only. For a multi-layer container, explicitly select and record the layer. Avoid loading a spatial subset when the test concerns global counts, duplicates, coverage, or completeness.

### Inventory and basic geometry diagnostics

```python
import geopandas as gpd
import shapely

path = "input.gpkg"                 # replace with the supplied path
layer = "features"                  # use the actual layer or omit for single-layer data
id_col = "feature_id"               # replace with the authoritative stable key

gdf = gpd.read_file(path, layer=layer)
if id_col not in gdf.columns:
    raise KeyError(f"Stable ID field not available: {id_col}")

geom = gdf.geometry
# Shapely 2 vectorized predicates distinguish missing from empty without
# relying on GeoSeries.notna() behavior across GeoPandas versions.
missing = shapely.is_missing(geom.array)
empty = ~missing & shapely.is_empty(geom.array)
valid = shapely.is_valid(geom.array)
invalid = ~missing & ~valid
reasons = shapely.is_valid_reason(geom.array)

diagnostics = gdf[[id_col]].copy()
diagnostics["geometry_type"] = geom.geom_type
# A missing geometry's reason is None; empty and invalid are distinct cases.
diagnostics["is_missing"] = missing
diagnostics["is_empty"] = empty
diagnostics["is_valid"] = valid
diagnostics["validity_reason"] = reasons
bad = diagnostics[missing | empty | invalid]

print("rows:", len(gdf), "CRS:", gdf.crs)
print("fields/types:", gdf.dtypes.astype(str).to_dict())
print("bounds:", gdf.total_bounds)
print("missing/empty/invalid:", int(missing.sum()), int(empty.sum()), int(invalid.sum()))
print(bad.head(25).to_string(index=False))
```

This is a diagnostic starting point, not a complete validator. `is_valid` is not a universal test of intended geometry: validity rules primarily address polygon structure, while type expectations, collapsed features, coordinate plausibility, and domain truth need independent checks. Validate nulls before interpreting validity reasons; Shapely returns `None` for missing input. Report stable feature IDs and counts, not just a percentage or a printed sample. Avoid using the GeoDataFrame row index as a durable key.
For isolated WKT fixtures (not full GIS files), the package's optional `helpers/geometry_audit.py` provides a small Shapely-only `audit_wkt_records([(feature_id, wkt_or_none), ...])` example. It classifies valid, invalid, empty, missing, and parse-error inputs while retaining input order. It does not check CRS, schema, attributes, topology, or format round-trips; integrate it only for WKT-focused tests and adapt parse-error policy to the task.

For an attribute contract, assert required fields and types explicitly, then compute the violating source IDs. Typical pandas patterns include `gdf[key].isna()`, `gdf[key].duplicated(keep=False)`, membership tests against an approved domain, and joins to reference keys to find orphans. Check field parsing/encoding and source driver metadata before diagnosing apparent type or key loss. For example, some formats (including GeoPackage) may store `fid` separately rather than expose it as an ordinary column by default. A generated integer dataframe index is not proof of a source primary key.

### CRS interpretation and measurement

A CRS gives meaning to coordinate values; coordinates without a reliable CRS are still computable as numbers but cannot safely be interpreted geographically. Compare declared CRS with the data contract and independent metadata/context (coordinate ranges, known control locations, source documentation). Plausible bounds are a warning check, not proof of the CRS.

In GeoPandas, `set_crs(...)` assigns/overrides CRS metadata and does not transform coordinates; use it only when the CRS of existing coordinates is independently known. `to_crs(...)` transforms coordinates and requires a known source CRS. Never “fix” suspect CRS merely by relabeling until coordinate meaning has been established. Prefer WKT or an authority/SRID representation over lossy CRS shorthand where preserving CRS detail matters.

For distances, areas, buffers, tolerances, and snapping, choose a projected CRS appropriate to the area and measurement; degrees are not metres. Large areas, polar regions, antimeridian crossings, Z-aware rules, and precision-sensitive work may require geodesic or specialized methods rather than ordinary planar operations. GeoPandas spatial operations are planar and ignore Z. Record chosen CRS, units, precision model, and tolerance with the result.

### Geometry repair is a transformation, not a check

First detect and explain defects (`is_valid`, `is_valid_reason`); do not automatically mutate input. If remediation is requested or explicitly allowed:

1. Copy/preserve the original and retain a stable ID-to-original-geometry link.
2. Apply a considered method to candidates only. Shapely `make_valid` may return a `GeometryCollection`, multipart result, lower-dimensional geometry, or empty geometry; `linework` tries to preserve edges/vertices and can produce complex output. The `structure` method assumes shells/holes were categorized correctly. Available options vary with Shapely version.
3. Compare before/after type, component count, emptiness, dimension, area/length and bounds in suitable units; review domain semantics and inspect material changes. Do not silently extract polygons, drop lines/points, or force a cast to the original type.
4. Write to a new output, reopen it, and rerun checks. Preserve original, method/version, and change log.

A repair that reports valid geometry can still be wrong for the intended asset. If meaning is ambiguous, report candidates for review instead of choosing a repair.

### Topology and cross-layer checks

Translate each rule into explicit geometry semantics and exclusions before coding. Distinguish `contains` from `covers`/boundary inclusion, and distinguish `intersects` from positive-area overlap. An `intersects` join can produce multiple matches and includes boundary touches. Decide how to treat intentional overlaps, multipart features, holes, slivers, and shared boundaries. Require compatible known CRSs before predicates or overlays; GeoPandas does not automatically make differing coordinate systems equivalent.

For many-to-many spatial candidate searches, use `gpd.sjoin` or a spatial index and then validate the exact predicate and expected cardinality. Confirm supported predicates using the installed spatial index/API. For polygon coverages, test overlaps and gaps only if complete coverage of a specified boundary is a requirement; otherwise uncovered space may be legitimate. For networks, define endpoint coincidence, direction, grade separation, and snapping tolerance; 2D intersection alone can falsely connect bridges/tunnels or miss intended connectivity. Avoid arbitrary `buffer(0)` or coordinate rounding as generic cleanup.

## Common errors to prevent

- Treating absent CRS as EPSG:4326, or confusing assigning a CRS (`set_crs`) with reprojection (`to_crs`).
- Applying distance/area thresholds in angular units, or comparing data in different CRS.
- Treating missing, empty, and invalid geometries as interchangeable; missing validity reason is not an explanation of a malformed polygon.
- Equating GEOS validity with correct geometry, positional accuracy, or valid business rules.
- Assuming every polygon coverage must have no gaps/overlaps, or that all adjacent boundaries must be exact.
- Assuming a spatial join is one-to-one, 3D-aware, or automatically interprets boundary behavior as the business requirement.
- Repairing source data in-place; assuming make-valid preserves original type/meaning; dropping non-polygon pieces without review.
- Using row order/index as identifier; ignoring driver/format schema behavior, encoding, or omitted feature IDs.
- Calling all findings failures despite no specification, choosing undocumented tolerances, or reporting only one aggregate pass/fail.
- Validating only the in-memory object while output serialization, read-back, CRS metadata, or field coercion may alter data.

### Geographic falsification before repair

Examine at least one boundary-touch, multipart feature, coincident edge, apparent overlap/sliver and network crossing when relevant. Determine whether each surprising case arises from real geography, digitization resolution, generalization, temporal revision or invalid processing. A make_valid or snap operation may change the number of islands, actual length, jurisdictional area or road connectivity; report that impact before accepting the repair. A passing geometry test must never be called proof of positional accuracy or landscape completeness.

## Expected results and verification

Each test should produce: rule name and version; status (`pass`, `fail`, `warning`, `unknown`, or `skipped`); requirement source or diagnostic rationale; numerator/denominator or count; stable example IDs; relevant CRS/units/tolerance; and limits. Preserve machine-readable findings (e.g. JSON/CSV) alongside a concise summary, with enough detail to reproduce each result.

Verify the checker—not merely its exit code—with a small fixture containing known valid and invalid cases: null vs empty geometry, a self-intersecting polygon, boundary-touching and truly overlapping polygons, duplicated/null keys, an allowed and disallowed domain value, and a geometry whose CRS is known versus missing. Check expected IDs/counts, including zero-error and empty-input cases. Independently recompute a sample of findings using a second path or direct inspection. For any repair/write operation, compare source and output feature counts, key sets, schema, geometry types, CRS, bounds, empties/validity, and task-specific invariants after reopening the output. Investigate discrepancies instead of weakening a test to make it pass.

## Sources and implementation basis

Core recommendations are based on the GeoPandas projections, IO, and spatial join documentation and Shapely `is_valid_reason`/`make_valid` API documentation. Their API statements are version-specific; check installed versions. The data-contract, topology, and reporting patterns above are reusable engineering guidance and must be adapted to the authoritative specification for the actual dataset. No user dataset was available for execution or validation in this build.

## Decision rules and supporting evidence

### define-contract-driven-test-plan

When: When beginning checks without complete specifications or when different intended uses imply different tolerances.

Action: Begin with the geographic entities and processes that the dataset claims to represent, including whether borders, overlaps and connections are physically or administratively meaningful. Derive only scientifically appropriate structural and topology obligations, then separate mandatory assertions, descriptive diagnostics and unresolved source uncertainties. Build checks across metadata/schema, geometry presence/type, coordinate interpretation, attributes/keys, domain rules, relationships/topology, and file/read/write integrity only as applicable; use authoritative schema/domain requirements when supplied.

Limits: No specification means no basis for universal acceptable thresholds or domain correctness. Do not classify absent metadata or unusual geometries as automatically invalid; surface the unknown and perform bounded descriptive checks.

Check: For every finding, identify whether it violates a stated requirement or is only a diagnostic. Review a test matrix against supplied specification and note untested dimensions and assumptions.

Sources: [Projections — GeoPandas 1.1.2.dev147+g9e58ea141.d20260919 documentation](https://geopandas.org/en/latest/docs/user_guide/projections.html)

### geometry-validity-and-repair

When: When checking vector geometry validity, missing/empty geometry, CRS metadata, or an invalid-geometry remediation proposal.

Action: Preserve the source; inspect CRS and geometry summaries; distinguish missing from empty and invalid; use `shapely.is_valid` plus `shapely.is_valid_reason` and report feature IDs. Treat `make_valid` as a candidate transformation only: inspect output type, components, dimension, area/length, empties, and semantic plausibility before accepting or exporting. Reproject using `to_crs` only when source CRS is known; do not use `set_crs` to transform coordinates.

Limits: Shapely/GEOS validity is a geometric model, not evidence of positional accuracy, business correctness, or suitability. Shapely 2.1+ documents `structure` and `keep_collapsed`; older installed versions may lack these arguments. Repair can change type/dimension or return collections; never silently coerce/drop pieces.

Check: Run diagnostics on a copy and compare pre/post count, missing/empty/invalid counts, geometry types, multipart component counts, dimensions, and appropriate area/length/bounds in a justified projected CRS. Re-run validity; inspect all nontrivial repairs by map/table or independent review; preserve rejected repairs and original geometry.

Sources: [Shapely 2.1.0 documentation](https://shapely.readthedocs.io/en/2.1.0/reference/shapely.is_valid_reason.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html), [Projections — GeoPandas 1.1.2.dev147+g9e58ea141.d20260919 documentation](https://geopandas.org/en/latest/docs/user_guide/projections.html)

### attribute-and-key-contracts

When: When validating feature tables, keys, or business/domain attributes against an expected dataset contract.

Action: Compare actual columns, data types, nullability, geometry column/type, and CRS to requirements. Check primary-key nulls and duplicates; foreign-key orphans against reference tables; allowed values, numeric bounds, date ordering, and cross-field conditions only when contractually specified. Use stable source IDs, not row order or generated dataframe indexes; inspect format/driver behavior before claiming an ID is missing.

Limits: A field with nulls, duplicate values, or values outside a guessed domain is not a defect unless rule/specification establishes it. GeoPackage `fid` may be stored separately and omitted from dataframe columns by default; indexes are not automatically durable identifiers.

Check: Reconcile feature totals and key counts with source metadata where possible; emit offending stable IDs and counts by failure class; independently check a sample and any high-severity failures against source rows and documented domains.

Sources: [Reading and writing files — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/io.html)

### topology-model-and-spatial-relations

When: When expected spatial relationships matter, such as polygon coverage, containment, non-overlap, adjacency, point-in-area, or network connectivity.

Action: Translate the requirement into explicit predicates and exclusions (e.g. boundary touch, multipart, slivers, intentional overlap, disconnected components). Require compatible known CRS and use a suitable projected coordinate system and tolerance for metric distances/areas. Use spatial indexes/joins for candidate matching, then evaluate exact predicates; for coverage test gaps/overlaps only against a known boundary/complete-coverage contract, and for networks test endpoint snapping/connectivity under a declared tolerance.

Limits: A spatial join is planar and ignores Z; `intersects` includes touches and may produce multiple matches. No universal topology rule applies to every layer. Floating precision, invalid geometries, and geographic coordinate units can change outcomes; geometry predicates do not establish real-world adjacency or completeness.

Check: Use synthetic known-good/known-bad fixtures for each rule, verify counts and edge-touch behavior, and independently inspect flagged pairs. Compare topology results after justified projection/precision choices and document where 2D analysis is insufficient.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### reproducible-nondestructive-reporting

When: For any validation run intended for repeatable review, automated gating, or proposed correction.

Action: Run checks read-only on a verified input snapshot; record file/layer, feature counts, stable identifiers, hashes or input version, library and GDAL/GEOS versions, CRS, test definitions, tolerances, and status. Emit machine-readable per-check result plus actionable IDs/examples; separate failed assertions from warnings, skipped checks, and unknowns. Make repairs in a new output and re-read/re-test it rather than overwriting source.

Limits: No helper library's pass status establishes semantic validity unless checks encode authoritative requirements. Driver conversions may coerce schema or omit implementation-specific IDs; test the actual read/write path and compare round-trip counts, schema, CRS and geometry properties. Record tool versions because APIs vary.

Check: Re-run on an unchanged input and compare outcomes; independently recompute high-impact checks; round-trip a copy through the target format and compare feature counts, fields/types, CRS, identifiers and geometry diagnostics. Verify exact affected IDs and test edge cases, not just overall exit status.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html), [Projections — GeoPandas 1.1.2.dev147+g9e58ea141.d20260919 documentation](https://geopandas.org/en/latest/docs/user_guide/projections.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Validation scope is vector-focused; raster integrity and specialized legal, cadastral, survey-accuracy, and domain-specific authoritative checks are not covered.
- No real user dataset or external specification was available, so checks and examples are general and must be adapted to the supplied contract and task.
- Executable tests are self-authored Shapely WKT fixtures for valid, invalid, empty, missing, parse-error, and empty-input cases; they do not independently validate schema, CRS interpretation, topology, driver round-trips, or semantic correctness.
- No independently supplied reference suite or unseen-task evaluation was available. Source references support specific API and method claims, not universal conclusions.
