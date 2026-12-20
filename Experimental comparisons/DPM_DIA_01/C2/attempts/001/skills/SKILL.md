# Python GIS road data quality assessment

## Purpose and scope

Use this guide to assess vector road layers for a stated use (mapping, routing, asset inventory, analysis), not to produce an unconditional “quality score.” It applies across schemas and data sources. Assume GeoPandas/Shapely are available; Pyogrio/PyProj are useful, and NetworkX or OSMnx may help for networks. Inspect actual inputs and installed versions: no OSM schema, CRS, feature granularity, direction model, or universal tolerance is assumed.

Separate **observed defects** (e.g., empty geometry) from **suspected defects** (e.g., an unexpected dead end) and **unknown quality** (e.g., completeness without a reference). Internal consistency is not external accuracy. Assessment is not automatic repair or safety-critical network certification.

### Start from the geographic role of the road system

**A road is a functional, time-dependent geographic connection, not only a valid polyline.** Define fitness for the intended use before flagging defects: cartographic depiction, legal/asset inventory, automobile routing, walking access, emergency response, or network-based exposure can demand different truths. Record the road universe, date, classes, permitted users, direction, access restrictions and geographic extent. A disconnected bridge approach may be critical for emergency routing but less consequential in a simplified overview map.

Construct competing explanations before making a geometric repair. A dead end might be a legitimate cul-de-sac, a closed road, a gated/private facility, a missing connection or clipping at the study border. Two near-parallel lines might be divided carriageways, reciprocal directed edges or duplicates. A 2D crossing may be a functioning junction or a bridge overpass. The correct diagnosis requires roadway attributes, grade and source evidence, not distance tolerance alone.

Audit coverage geographically: inspect missingness by urban/rural context, terrain, administrative boundaries and road class; a high overall completeness rate may conceal critical disconnected communities. Distinguish an observation that contradicts a verified source rule from an unverified possibility. State the level of confidence and what external verification is needed.

## 1. Decide what “quality” means here

First identify the purpose and required properties. Useful dimensions include:

- **Completeness:** missing or excess roads relative to a defined universe/extent and time.
- **Logical consistency:** conformance to geometry, topology, schema, and relational rules.
- **Positional accuracy:** spatial agreement with a suitable independent reference.
- **Thematic quality:** correctness/consistency of road class, access, direction, names, and other attributes.
- **Temporal quality:** currency and temporal validity, if dates or change evidence exist.

These dimensions are distinct. A layer can be geometrically valid yet incomplete or stale. A field with no nulls may still be wrong. If product specifications are unavailable, state that and perform descriptive/plausibility checks rather than inventing required domains.

## 2. Establish the data model before running checks

Read metadata and inspect all likely road layers, not just the first one. Record source, layer name, date/version, spatial extent, intended use, schema, geometry type, feature count, identifier uniqueness, and documented feature model. A feature may represent a short segment, a long road, a carriageway, a route, or a directed routable edge. Multiple features or reciprocal edges can be intentional.

```python
import geopandas as gpd

roads = gpd.read_file(path, layer=layer_name)  # use pyogrio.list_layers(path) if needed
print(roads.shape, roads.crs, roads.geom_type.value_counts(dropna=False))
print(roads.total_bounds)
print(roads.dtypes)
print(roads.isna().sum().sort_values(ascending=False).head(20))
print(roads.head())
```

Check CRS and coordinate ranges against metadata and known geography. Do not infer CRS solely from plausible-looking coordinates. `set_crs` assigns/overrides CRS metadata; `to_crs` transforms coordinates. Only set a missing CRS when evidence establishes what it is. Use an appropriate projected CRS for planar distances, lengths, buffers, and tolerances; use a projection fit to the area and extent. A local UTM estimate can be a starting point, not a universal choice. Geographic CRS coordinates are angular, not metres. Reproject both datasets consistently before metric operations and record units.

Large datasets: profile first, use spatial indexes, filter to a justified area/sample, and preserve stable feature IDs. Beware that IDs can be null or duplicated; create a temporary row key without overwriting source identifiers.

## 3. Geometry and logical consistency

### Diagnose before editing

For every feature, distinguish null from empty; test expected lineal types (usually `LineString`/`MultiLineString`, but verify the schema), validity, positive length, coordinate count, and anomalous bounds. A simple diagnostic pattern:

```python
geom = roads.geometry
present = geom.notna()
nonempty = present & ~geom.is_empty
checks = {
    "null": ~present,
    "empty": present & geom.is_empty,
    "wrong_type": nonempty & ~geom.geom_type.isin(["LineString", "MultiLineString"]),
    "zero_length": nonempty & (geom.length == 0),  # only meaningful in a suitable projected CRS
    "invalid_nonempty": nonempty & ~geom.is_valid,
}
for name, mask in checks.items():
    print(name, int(mask.fillna(False).sum()))
```

Check lengths only in an appropriate CRS and report the unit. `is_valid` primarily concerns OGC geometric validity; it does not prove that a road is in the right place or connected correctly. For invalid features, inspect reasons (e.g., Shapely `is_valid_reason` in supported versions), maps, and source records.

### Candidate duplicates and overlaps

Start with repeated source IDs and exact duplicate geometries/records. Exact WKB equality is only a candidate test: reversed coordinate order or different segmentation may encode the same road differently. For near duplicates, use a spatial index and explicit distance/overlap thresholds in CRS units, then review attributes, direction, class, names, bridge/tunnel/level, and carriageway semantics. Two parallel lines may be opposing one-way edges, divided roads, overlapping jurisdictional records, or accidental duplicates. Do not delete based on proximity alone.

### Repairs

Preserve raw input and put changes in a separate working/output layer. Apply only a targeted repair that serves a stated use. Shapely `make_valid` can return a different geometry type or a GeometryCollection; the linework and structure methods make different assumptions. Inspect result components and road-schema compatibility. Snapping and precision reduction can collapse short links or move roads; choose tolerance from source accuracy and use-case, never a generic magic value. Compare before/after validity, geometry type, components, length, endpoint movement, and map appearance. Log each edit and count rejected/changed features. A successful operation is not proof of a semantically correct repair.

### Geographic diagnosis before changing connectivity

For every suspicious gap, join or graph component, map the feature with surrounding roads and examine evidence of real-world movement. Verify whether crossings are at grade; whether turn restrictions, one-way access, barriers, private roads and seasonal closures change reachability; and whether the road graph was truncated by a data boundary. Reject automatic endpoint snapping if it would connect an overpass to a road beneath it. Reject a "keep one" duplicate rule if two road representations encode separate physical carriageways.

Use **task-sensitive counterexamples**: a bridge gap cutting off a settlement, an overpass that must remain disconnected, a legitimate cul-de-sac, a ferry/seasonal access point and a crossing at a data-tile edge. If repair improves one diagnostic but harms accessibility or invents a route, classify the issue as unresolved and preserve original geometry. Network quality is validated by plausible traversability under the stated mode and time, not simply by graph connectedness.

## 4. Network topology and connectivity

Do not equate every 2D crossing with a junction. Bridges, tunnels, ramps, grade separation, divided carriageways, and overpasses matter; where available use level/elevation, bridge/tunnel, junction, direction, and access attributes. A road endpoint may be a legitimate cul-de-sac, boundary clipping, private access, or a true gap. These are review candidates, not automatic errors.

Before constructing a graph, define what node and edge mean, whether lines are directed, how one-way/access restrictions are encoded, and how endpoints are connected or snapped. Report the coordinate system, precision/tolerance, noding rule, treatment of multi-part lines and self-loops, graph type, and any component filtering. A careless planar noding step can connect grade-separated roads; careless deduplication can erase parallel edges or reciprocal directions.

For routing-oriented data, check: dangling endpoints and small components; isolated components/weak connectivity (for directed graphs); unsplit true junctions; endpoints near but not connected to plausible continuations; duplicate or zero-length edges; direction/access contradictions; and connectedness after clipping. Use NetworkX/OSMnx only when the input model is compatible and version/documentation are understood. OSMnx, for example, models OSM street networks with a directed multigraph and topology-cleanup concepts; those assumptions should not be imposed on arbitrary road layers.

A good QA candidate workflow is: spatial-index candidate generation → attribute/grade-separation filtering → map review → authoritative verification → label as confirmed defect, accepted exception, or unresolved. Test graph logic with hand-built examples of a true junction, overpass, divided road, cul-de-sac, one-way edge, and disconnected segment before trusting it on production data.

## 5. Attributes

Profile null/blank rates, unique values, frequency distributions, field types, and ID uniqueness. If a dictionary or specification exists, validate its domains and documented cross-field rules (e.g., one-way coding against direction fields; road class against access rules) and record the exact version. Distinguish missing, unknown, not applicable, and invalid codes where the data model does. Never treat a rare value as erroneous solely because it is rare. Do not assume fields such as `highway`, `oneway`, `bridge`, or `name` exist or have OSM semantics.

Attribute checks should return feature IDs and the rule that fired, not silently normalize data. If no specification exists, report distributions and plausible anomalies as exploratory flags, not failures. Verify samples against an independent source or domain expert before asserting thematic error.

## 6. Reference comparisons: positional accuracy and completeness

Use external comparison only after checking the reference’s authority, date, accuracy/scale, coverage, feature model, and independence. Match concepts and extent: a current centerline reference may not correspond one-to-one with older divided carriageways or differently segmented edges. Harmonize CRS and use the intersection of valid coverage; document time mismatch and exclusions.

For **position**, match corresponding roads (class/name/direction/region plus geometry) before summarizing offsets. Use point-to-line distances, sampled centerline distances, or another defensible measure; report median, quantiles, outliers, matching method, sample/denominator, and tolerance. Hausdorff distance can be sensitive to long unmatched portions and segmentation. Nearest-road distance without correspondence can match the wrong parallel road.

For **completeness**, define the universe first (e.g., public drivable roads in a boundary at date X). Compare matched/unmatched roads or length coverage with a stated buffer/matching rule. Buffer coverage can be useful for line layers, but tolerance can hide omissions and overstate agreement; include a sensitivity check. Report omissions and excesses separately. Do not infer that absent features are missing if the other source has a different inclusion policy.

Without an independent adequate reference, assess internal consistency, plausibility, and change signals only. Say explicitly that absolute completeness/positional accuracy was not measured. Do not turn self-agreement or an OSM-vs-reference match into truth without a fit-for-purpose independent benchmark.

## 7. Efficient Python implementation patterns

Use GeoPandas/Shapely vectorized predicates and spatial indexes rather than all-pairs comparisons. Check installed versions before relying on version-specific API signatures (Shapely 2.x differs from older workflows); keep metric operations in suitable CRS.

```python
# Generic attribute profile (inspect fields before defining validation rules)
for col in roads.columns.drop(roads.geometry.name):
    s = roads[col]
    print(col, "null%", round(100 * s.isna().mean(), 2), "unique", s.nunique(dropna=True))
    print(s.value_counts(dropna=False).head(15))

# Exact geometry candidates only; does not catch reversed line coordinates.
roads = roads.copy()
roads["_qa_row"] = range(len(roads))
nonempty = roads.geometry.notna() & ~roads.geometry.is_empty
exact_geom_candidates = roads.loc[nonempty].groupby(
    roads.loc[nonempty].geometry.map(lambda g: g.wkb), dropna=False
)["_qa_row"].agg(list)
exact_geom_candidates = exact_geom_candidates[exact_geom_candidates.map(len) > 1]
```

For spatially proximate candidates use `sindex.query`/`sjoin` with a buffer or `dwithin` predicate supported by the installed stack, then calculate the exact distance and apply a documented threshold. Avoid an O(n²) pairwise loop. Ensure each candidate pair is counted once, exclude self-pairs, and verify CRS and units.

For manually designed rule checks, keep rule metadata (ID, description, scope, predicate, severity, threshold, source/version) separate from findings. Findings should include stable input feature IDs, measured evidence, and a status (confirmed, likely, unresolved, accepted exception). Do not mutate source data during assessment.

A small optional helper is included at `road_qa.py`: `diagnose_wkt_geometries(values)` returns row positions for null, parse-error, empty, wrong-type, zero-length, and invalid nonempty geometries. It expects a list of WKT strings/`None`, uses Shapely 2.x, is non-repairing, and reports no CRS or topology conclusion. For GeoPandas, pass the active geometry's WKT values and map returned row positions back to a stable ID; keep this diagnostic separate from the source layer.

## 8. Common failure modes and their corrections

- **Treating `set_crs` as reprojection:** verify coordinate metadata; transform using `to_crs` only after source CRS is known.
- **Measuring degrees as metres:** validate projected CRS and units before length/distance/tolerance operations.
- **Interpreting every line crossing as a connection:** distinguish 2D crossing from real junction and check grade separation.
- **Using arbitrary snapping/distance thresholds:** derive and justify from accuracy, scale, intended use, and test sensitivity.
- **Calling unmatched lines omissions:** harmonize date, coverage, class filtering, topology, segmentation, and reference definitions first.
- **Declaring all duplicates bad:** consider divided/parallel carriageways, directed edges, multi-source overlap, and opposite direction representations.
- **Trusting repair because validity became true:** review type, topology, displacement, lost/collapsed lines, and semantics.
- **Reporting only a percentage or total score:** show numerator/denominator, spatial scope, quality element, method, exceptions, uncertainties, and practical impact.
- **Confusing no detected issue with no issue:** record the limitations of available fields, reference data, and sampling.

### Geographic consequence test

Before reporting severity, ask *who or what would be affected, in which places, and for which use*. Quantify not just the number of defects but whether they alter reachable destinations, route options, regional service coverage, or authoritative inventory totals when such measures are available. Stratify inspected errors and unknowns by area and road category to avoid hiding systematic rural, border or low-coverage gaps behind global averages.

For each proposed repair, document: symptom; plausible physical/collection explanations; map and metadata evidence; action or non-action; pre/post changes to source IDs, connectivity and affected geography. The same geometry can be correct for a cartographic network and insufficient for routing—state that distinction rather than assigning a universal accuracy score.

## 9. Findings, severity, and verification

Prioritize by consequence for the declared use, not just count: a short missing bridge link may matter more for routing than many harmless segmentation differences. Separate critical blockers, likely defects, review candidates, and descriptive observations; state how severity was assigned. Report counts with denominators (e.g., invalid of non-null geometries, not simply “5 errors”), geographic concentration, and representative feature IDs/maps.

A reproducible assessment records input identifiers/checksums where feasible, layer/date/version, software versions, CRS and units, filters, rule definitions, tolerances, reference properties, sampling method, and output IDs. Keep raw evidence and a change log. Verify correctness by:

1. Re-running checks on unchanged inputs and confirming stable results.
2. Hand-checking boundary cases and a stratified sample of flagged and unflagged features; inspect a map at useful scale.
3. Testing rules on synthetic counterexamples (including missing geometry, a true intersection, an overpass, parallel carriageways, duplicate segments, and legitimate dead ends).
4. Confirming count/denominator arithmetic, CRS consistency, and sensitivity to plausible parameter changes.
5. Comparing proposed fixes on a copy and re-running all affected checks; ensure no unintended type changes or network disconnections.

Report what was checked, what passed/failed, what was only flagged, what was not testable, and what evidence would resolve uncertainty. If requirements and reference evidence are missing, deliver a bounded descriptive assessment rather than abandoning useful profiling or overstating conclusions.

## Evidence and implementation notes

The decision rules accompanying this skill link specific recommendations to inspected GeoPandas CRS documentation, Shapely `make_valid` API documentation, OSMnx topology documentation, and an inspectable ISO 19157-1:2023 preview. The ISO material was obtained from a third-party standards-preview host and is used only to orient quality dimensions; this guide does not claim ISO conformance. API signatures vary by package version. No universal road schema, positional threshold, completeness threshold, or severity scale has been independently established here.

## Decision rules and supporting evidence

### inspect_crs_before_metrics

When: Before measuring length, distance, buffers, topology tolerances, or overlaying layers.

Action: Inspect CRS and coordinate ranges, establish the actual CRS from reliable metadata/control evidence, and transform with to_crs to a suitable local/projected CRS before planar metric operations. Never relabel coordinates merely to make them appear metric; record source and analysis CRS.

Limits: A CRS assignment alone does not establish coordinate truth, and a projected CRS may still distort over broad extents. The cited GeoPandas guide supports reprojection distinction, not selection of a universally best CRS.

Check: Check transformed bounds against known region/control locations and verify CRS units; run a known-distance sanity check before adopting any tolerance.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### repair_geometry_conservatively

When: When a road feature is invalid or a repair is being considered to enable a specified operation.

Action: Report validity and reasons first; retain immutable raw geometry. Apply make_valid only to a working copy when required, inspect resulting geometry type/components, and explicitly decide whether non-line components or collapsed parts meet the road schema before export.

Limits: Shapely documents alternative algorithms: linework aims to preserve input edges/vertices and can create complex results; structure assumes shell/hole classification is correct. Validity repair does not establish semantic correctness; avoid blind snapping or geometry replacement.

Check: Compare pre/post validity, type, component count, length, endpoint displacement and spatial overlay; review every changed case or a justified sample and preserve before/after outputs.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html)

### model_network_before_connectivity_claims

When: When diagnosing apparent intersections, disconnected components, duplicate edges, or dangling endpoints, especially if the output is intended for routing.

Action: State how lines become graph nodes/edges and what snapping/noding tolerance and direction rules are used. Treat crossings as candidate intersections only; use bridge/tunnel/level and direction/access semantics where known, and investigate candidates before asserting a defect. Preserve parallel edges and reciprocal directed edges where the data model requires them.

Limits: OSMnx is a specific OSM modeling example, not a universal schema; 2D geometry alone cannot resolve grade separation. Dangling ends can be genuine termini, boundaries, ramps, private roads, or extraction artifacts.

Check: Test a small hand-constructed network containing a true junction, a grade-separated crossing, a divided carriageway, and a cul-de-sac; inspect the graph and compare flagged locations against authoritative evidence.

Sources: [Getting Started - OSMnx 2.1.1 documentation](https://osmnx.readthedocs.io/en/stable/getting-started.html), [Getting Started - OSMnx 2.1.1 documentation](https://osmnx.readthedocs.io/en/stable/getting-started.html)

### validate_attributes_against_spec

When: When assessing nulls, invalid codes, domain values, cross-field contradictions, or attribute quality.

Action: Profile each field and validate only against a supplied data dictionary, product specification, or explicitly agreed use-specific rule set. Separate missingness from invalid values; report counts and applicable denominators, retain unknown/other values as unresolved rather than automatically invalid.

Limits: Field names and allowed values vary across road products. Presence or frequency of a value is not proof of correctness; requirements and ground truth are necessary for accuracy claims.

Check: For each flagged attribute rule, show its source specification/version, a reproducible predicate, counts, denominator, and examples; manually or independently confirm a sample.

Sources: [ISO 19157-1:2023 - ISO 19157-1:2023](https://cdn.standards.iteh.ai/samples/78900/96ad08103cea4bb7bf4cac7990c7dd38/ISO-19157-1-2023.pdf)

### reference_comparison_fit_for_purpose

When: When making claims about positional agreement, road completeness, or thematic correctness using another dataset.

Action: Before comparison, establish reference authority, capture date, spatial coverage, feature model, scale/accuracy, and independence; align CRS and area of interest; define matching units and tolerances; report positional and completeness results separately. If no adequate independent reference exists, limit output to internal consistency/plausibility and state that external accuracy is unmeasured.

Limits: Nearest-neighbor distance alone does not identify corresponding road segments; offset divided carriageways and different segmentation can inflate apparent disagreement. A reference can itself be wrong, stale, or conceptually different. Do not call agreement accuracy unless reference is fit for that claim.

Check: Inspect a stratified sample of matches, omissions, and apparent positional outliers against independent authoritative imagery or field/control data; rerun metrics across a justified tolerance range and report sensitivity.

Sources: [ISO 19157-1:2023 - ISO 19157-1:2023](https://cdn.standards.iteh.ai/samples/78900/96ad08103cea4bb7bf4cac7990c7dd38/ISO-19157-1-2023.pdf)

### report_method_and_limits

When: At the end of any assessment or when summarizing results for a data user.

Action: Organize findings by quality dimension and state scope, data versions/dates, software versions, CRS, assumptions, method/parameters/tolerance, counts with denominators, severity rationale, examples, and limitations. Separate observations, inferred likely causes, and recommended fixes; report measures individually rather than collapsing to a score unless aggregation is explicitly defined and justified.

Limits: ISO 19157-1:2023 offers a data-quality reporting framework, but this assessment does not assert formal conformance. Do not imply a precision or confidence level not measured by the method.

Check: A reviewer should be able to reproduce a sample of every reported metric from preserved inputs and parameters; confirm totals reconcile with denominators and all caveats are visible.

Sources: [ISO 19157-1:2023 - ISO 19157-1:2023](https://cdn.standards.iteh.ai/samples/78900/96ad08103cea4bb7bf4cac7990c7dd38/ISO-19157-1-2023.pdf)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The helper was checked only with builder-authored WKT test cases; no independently supplied test/reference suite was available.
- No road-data benchmark or external evaluator verified the skill's semantic accuracy or improvement over a baseline.
- No universal road schema, tolerance, accuracy/completeness threshold, or severity scale is prescribed; reference assessments remain dataset- and purpose-dependent.
- The cited ISO 19157-1:2023 text came from a third-party preview host and is used as orientation only; this package does not claim ISO conformance.
- The helper is a narrow non-repairing geometry diagnostic for WKT with Shapely 2.x; it does not assess CRS, road-network topology, attributes, reference matching, or positional accuracy.
