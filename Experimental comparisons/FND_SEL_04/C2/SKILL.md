# Python GIS for road-infrastructure indicators

## Purpose and scope

Use this skill to turn road-centerline, boundary, population, and destination data into transparent descriptive measures of road supply, composition, network structure, or accessibility. The user’s question determines the indicator; do not assume one universal road definition. Inputs and field names vary. Start by clarifying the study area, time/reference date, travel mode, road classes to include, denominator, aggregation units, intended comparisons, and whether the target is **road supply**, **network structure**, or **accessibility**. If clarification is unavailable, state bounded assumptions and provide alternatives rather than silently fixing them.

A centerline-derived indicator is not a measure of traffic, road condition, safety, capacity, legal access, or travel time unless appropriate attributes and a method support that inference. A road dataset may be incomplete or unevenly mapped. Report source, date, coverage, filters, CRS, units, formula, boundary treatment, and material caveats alongside results.

## Geographic transportation function determines road indicators

**Road geometry alone does not establish access, connectivity, travel capacity or mobility opportunity.** Begin with the transport geography the question concerns: physical road provision, traversable network, connections between settlements, service accessibility, maintenance equity or the intensity of mapped infrastructure.

Define which road types, users and periods matter. A motorway with restricted access may supply kilometers of pavement without offering local neighborhood access; two overlapping centerlines may represent separate carriageways; a crossing under a bridge is not a graph junction. Include roadway eligibility, direction, mode restrictions, bridge/grade and road condition when required by the scientific question. A road edge at an administrative boundary may continue in the real network even if clipped from the dataset.

**Derive the metric from the transport relationship:** length per land area for eligible road supply (with meaningful land/water denominator), intersections and connected components for network form, and realistic routes/impedance to relevant destinations for accessibility. Population served may require settlement distributions, cross-boundary destinations and mode-specific route costs rather than a simple radial buffer. Define mapping support and time before choosing projection, graph simplification, clipping, denominator or shortest-path algorithm.

Diagnose extreme values geographically: high road density might reflect small urban area units, divided roads or mapping completeness; low apparent connectivity might come from truncated graphs or real terrain barriers. **Decision record:** transport use and process, eligible road inventory, topology, boundary effects, analysis support, selected metric/denominator, source quality and allowable geographic interpretation.

## 1. Decide whether inputs support the indicator

1. Inventory source, vintage, geographic coverage, attribute meaning, expected road classes, and whether roads are already clipped or split at boundaries. Inspect schema and counts before modifying anything. Preserve raw data and record each filter/repair.
2. Confirm CRS for every layer. Reproject (do not merely assign metadata with `set_crs`) to a suitable local projected CRS before planar length, area, buffer, or distance operations. Use a projection appropriate to extent and distortion; for large or multi-zone/global studies, choose a defensible geodesic or region-specific approach instead of blindly using one UTM zone. Convert projected units explicitly (e.g., metres to km, m² to km²). GeoPandas geometric length is in CRS units and warns that degrees in geographic CRS are invalid for length calculations [1].
3. Check null/empty, invalid, non-line, and zero-length geometries; duplicated records; multipart features; geometry validity; missing class/access/surface fields; and suspicious length or class values. Repair only when justified and report changes. Remove true duplicates only after deciding whether records represent duplicate geometry, separate carriageways, or distinct facility records. Do not deduplicate merely because lines overlap.
4. Inspect topology and network completeness: dangling endpoints, near misses, self-intersections, disconnected components, crossings at bridges/tunnels, and boundary cutoffs. A 2D crossing is not necessarily a junction. Keep a buffer beyond the study boundary for network construction/edge effects where feasible, then report only the chosen reporting extent.
5. Select road inclusion using a documented mapping from source classes/attributes to the purpose and mode (e.g., all public roads vs motor-vehicle roads vs all-season roads). Do not assume a generic `highway`/`class` field has the same meaning across sources. Keep an all-roads total and class-specific breakdown when useful; record excluded classes and unknowns. Do not treat missing surface/condition/access values as positive evidence.

## 2. Choose and define the measure

### Road supply / density

Let `L` be length of included road centerlines in a reporting unit, `A` its land area, and `P` its population. Common, non-interchangeable measures include:

- **Road length**: `L` (km).
- **Road density**: `L / A` (e.g., km/km² or km per 100 km²). World Bank’s WDI definition is total road-network length divided by land area and includes multiple classes [2]; a local study may use a different road subset or denominator, so name it explicitly.
- **Road length per population**: `1000 * L / P` (km per 1,000 residents). This is a supply ratio, not a direct accessibility or fairness score.
- **Class share**: `L_class / L_all` (fraction or percent), provided classes are mutually exclusive for the denominator. Do not sum overlapping classifications as if mutually exclusive.

Choose land area, total area, built-up area, rural area, or population denominator to match the question; document exclusions (water, uninhabited land) and avoid cross-study comparisons where definitions differ. For polygon comparisons, calculate the numerator and denominator at the same geography and date.

### Composition

Sum road length by source class, surface, jurisdiction, access status, or other defensible attributes, then derive shares with explicit unknown/unclassified categories. If a road is represented by separate one-way carriageways, centerline length measures mapped physical line length; it may be closer to lane/corridor length than a count of named routes. Avoid counting the same geometry twice from conflated sources or interpreting route IDs as unique physical roads without source-specific semantics.

### Connectivity and network form

Use graph metrics only when the task concerns graph structure or routing. A graph normally has intersections/endpoints as nodes and traversable segments as edges. OSMnx models street networks as directed multigraphs; reciprocal directed edges can represent the two directions of a bidirectional street, parallel edges are possible, and grade-separated crossings need not be connected [3]. Simplification can turn shape vertices into street-segment edges and consolidate complex intersections; these choices change counts and degree measures [3].

Potential measures (define the exact implementation): intersection density (intersections per area), node degree / streets per node, dead-end share, connected-component structure, edge density, circuity, or centrality. Use an undirected street representation for measures intended to count physical streets rather than directed traversals; OSMnx documents that its network statistics use undirected edges to avoid double-counting bidirectional edges [3]. Divided roads may still yield separate centerlines. For routability, preserve direction, access restrictions, turn restrictions, and parallel edges where supported. Check graph construction, simplification/consolidation, retained components, boundary treatment, and metric denominator. Do not compare graphs built with different modes, filters, or topology rules as if equivalent.

Do not infer a meaningful route from geometric line intersections alone. Do not create graph nodes at every 2D crossing when bridge/tunnel/elevation or junction semantics indicate grade separation. Node snapping tolerance is source- and scale-dependent; do not apply an arbitrary global tolerance. Report graph version/build rules and inspect questionable junctions.

### Accessibility

Choose among at least three distinct questions:

- **Proximity**: Euclidean distance/buffer from people or places to qualifying roads. This is not routed travel distance.
- **Network reachability**: shortest network distance/time to a road or destination, requiring a connected, mode-appropriate routable graph and defensible edge impedance.
- **Population access share**: fraction of a target population meeting a defined access criterion. A familiar example, the Rural Access Index, measures rural population within 2 km of an all-season road; implementation requires defensible rural/population/all-season-road inputs, and global implementations identify road condition and rural definition as important data limitations [4]. It is not a universal road accessibility threshold.

Use a distance buffer only when straight-line proximity is the intended operational definition. For population rasters, use area/coverage-aware or raster methods consistent with cell semantics; do not count whole cells merely because a boundary touches them. For population points, avoid treating points as exact people unless they are individual-level or weighted representative observations. For network accessibility, snap origins/destinations to valid network locations, handle disconnected nodes, choose distance/time/cost weights, and state whether access is directed and mode-specific. Do not invent travel times from lengths without a sourced speed or impedance model.

## 3. Spatial assignment and aggregation

For length-by-polygon measures, decide whether a road lying on a shared boundary is assigned once, split/allocated by geometry, or counted in both adjacent units. These answer different questions. A simple spatial join using `intersects` can duplicate a segment across polygons; assigning by centroid avoids duplication but misrepresents long boundary-crossing lines. For line length genuinely within each unit, clip/intersect roads with polygons in a suitable projected CRS, calculate resulting piece lengths, and group by stable polygon ID. GeoPandas overlay is a set operation for overlapping datasets [5]. Confirm no unintended overlaps/gaps in polygons and avoid double-counting from overlapping reporting areas. If boundaries partition a study area, expect the sum of within-area clipped lengths to match the study-area length (within numerical tolerance), subject to explicit boundary convention.

Use spatial joins for point-to-polygon assignment only after choosing boundary behavior (`within`, `covered_by`, etc.) and resolving points matching multiple polygons. Use stable keys, not row order. For areal density, divide by an appropriate area in matching units. For aggregate rates across areas, compute `sum(numerator)/sum(denominator)`, not the unweighted mean of local rates unless the estimand is the average area. Report both when each is meaningful.

## 4. Python implementation pattern

Adapt field names and inspect package versions. Illustrative GeoPandas workflow:

```python
import geopandas as gpd

roads = gpd.read_file(roads_path)
areas = gpd.read_file(areas_path)
assert roads.crs is not None and areas.crs is not None
# Select an appropriate local projected CRS based on study extent and purpose.
metric_crs = areas.estimate_utm_crs()  # only a starting point for compact local extents
roads = roads.to_crs(metric_crs)
areas = areas.to_crs(metric_crs)

# Apply a documented, source-specific class/mode filter before measuring.
# Keep stable area IDs and relevant class/quality fields.
roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy()
# For exact within-polygon length allocation:
pieces = gpd.overlay(
    roads[["road_class", "geometry"]],
    areas[["area_id", "geometry"]],
    how="intersection",
    keep_geom_type=False,
)
pieces = pieces.loc[pieces.geom_type.isin(["LineString", "MultiLineString"])].copy()
pieces["length_km"] = pieces.length / 1000  # only if projected CRS units are metres
lengths = pieces.groupby(["area_id", "road_class"])["length_km"].sum()
```

`estimate_utm_crs()` is not suitable by default for broad multi-zone/global extents; choose CRS explicitly. Geometry repair, snapping, dissolve, and deduplication are not automatic cleaning steps: make them only when the data model warrants them. For large data, spatial indexing, filtering to candidate extents, chunked processing, or spatial SQL can improve performance without changing definitions. Save analysis-ready data separately from raw data and record code, environment, CRS, data vintage, filters, and parameters.

For a graph workflow, prefer a well-maintained NetworkX/OSMnx graph where appropriate to source and travel mode; do not assume OSMnx can fix errors in another network source. Use official API signatures for the installed version. Build an adequately buffered graph, apply mode and access filters, project for metric calculations when needed, simplify only for metrics whose interpretation requires it, and keep a separate routable graph if topology simplification would remove useful detail. For time-based routing, use observed or defensible speed/cost data, and distinguish measured from imputed values.

### Tested pure-Python ratio helper

`road_metrics.py` (beside this skill) contains dependency-free helpers for area density, length per 1,000 people, and class share. Inputs must already be clipped/aggregated and expressed in the documented units; the helpers do not inspect geometry or decide road inclusion. They return `None` for missing inputs or zero denominators, and reject invalid negative/non-finite values. For overlapping classes, do not interpret `class_share` as a compositional share; it rejects a class length larger than the supplied denominator. Tests cover ordinary values and denominator/missing-data boundaries; they do not validate GIS overlays or source data.

## 5. Common errors and expected outcomes

- **Degrees treated as metres**: lengths/areas/distances are wildly wrong. Reproject and verify CRS axis units before calculation.
- **`set_crs` mistaken for reprojection**: coordinates remain unchanged but metadata lie. Use `to_crs` for transformations.
- **Counting all source rows as unique streets**: duplicate imports, opposite directions, or separate carriageways distort totals. Define whether indicator counts centerlines, directed edges, corridors, or routes.
- **Spatial join used to allocate full line length**: a line intersecting multiple areas may be counted in full more than once. Clip/split or state a different allocation rule.
- **Graph built from geometry alone**: grade-separated crossings become false junctions or small endpoint gaps disconnect valid roads. Check attribution, topology, and route examples.
- **Comparing centrality or intersection counts without matching topology rules**: graph simplification, boundary truncation, road filters, and directedness alter scores.
- **Mean of polygon rates called overall rate**: unweighted average differs from pooled numerator/denominator. Match aggregation to the intended estimand.
- **Proximity called access**: Euclidean buffers ignore barriers, network layout, mode, and actual route restrictions. Label as straight-line proximity unless a routing method was used.
- **More roads assumed better access or quality**: road density can be high without suitable destinations, public access, or passable conditions; low density can occur in sparsely settled areas.

Expected output is a reproducible table or layer with a clear indicator name, value, unit, denominator, geometry/population basis, source date, road filter, method, and uncertainty notes. Maps are useful diagnostics, not proof of accuracy.

### Transport-geography counterexamples

Inspect a divided arterial, bridge or grade-separated crossing, road at the AOI boundary, isolated network fragment and sparsely settled region when present. Check whether the road classes and graph connectivity match actual feasible travel for the target mode. Test whether high density is mainly duplicated carriageways or tiny polygon area, and whether low access results from road inventory gaps or actual barriers. A mathematically exact centerline density cannot be interpreted as realized accessibility without a transport process model.

## 6. Verification and interpretation

Before accepting results:

1. **Input QA:** report CRS, feature counts, geometry types/validity, null and duplicate counts, class counts, extent, and data date. Compare total length by class before and after cleaning/filtering; investigate material changes.
2. **Numerical QA:** independently hand-calculate a toy case. Check units and ranges (e.g., class shares 0–1 or 0–100%; nonnegative lengths; positive denominators). Zero/missing denominators should yield missing/undefined, not infinity or fabricated zero. Check `sum(class lengths)` against all-road length only if classes are exhaustive and mutually exclusive.
3. **Spatial QA:** map roads and areas together; inspect clipped pieces, study boundaries, unusual high/low values, islands, disconnected patches, and selected boundary roads. Compare spatial totals before/after clipping and verify conservation where expected.
4. **Graph QA:** inspect node/edge counts and degree distribution, isolated nodes, component sizes, edge lengths and costs, directionality, and representative routes. Check known bridges/interchanges and near-miss endpoints. A visually connected line map does not prove graph connectivity; a connected graph does not prove legal or real-world routability.
5. **Sensitivity and context:** where defensible, compare reasonable alternative road filters, denominator choices, boundary conventions, CRS, or access assumptions. Explain why values change. Compare indicators only when definitions, coverage, dates, spatial units, and methods align.
6. **Interpretation:** separate descriptive evidence from causal or normative claims. A high density is more mapped road length per chosen area, not necessarily better service. Document missing condition, traffic, speed, accessibility, and population uncertainties rather than filling them with assumptions.

## References

1. GeoPandas, `GeoSeries.length` API: https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html
2. World Bank WDI metadata, Road density: https://databank.worldbank.org/metadataglossary/world-development-indicators/series/IS.ROD.DNST.K2
3. OSMnx documentation, Getting Started (graph semantics, simplification, statistics): https://osmnx.readthedocs.io/en/stable/getting-started.html
4. A global implementation of the rural access index, *Frontiers in Remote Sensing* (2024): https://www.frontiersin.org/articles/10.3389/frsen.2024.1375476/full
5. GeoPandas, Set operations with overlay: https://geopandas.org/en/stable/docs/user_guide/set_operations.html

## Decision rules and supporting evidence

### project-before-planar-measure

When: Calculating road length, polygon area, buffers, or Euclidean distance from coordinates in a geographic CRS or uncertain coordinate units.

Action: Transform all relevant layers to a justified projected CRS for the analysis extent; confirm units and convert output units explicitly. For broad/global extents, choose a geodesic or region-specific design rather than one local projection.

Limits: Projection suitability is extent- and purpose-dependent. Do not infer CRS from coordinate magnitude or use set_crs as transformation.

Check: Check CRS metadata and axis units, inspect plausible known distances/areas, and hand-calculate a simple projected line length.

Sources: [https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.length.html)

### define-road-density

When: User requests road density or comparison of road supply per area.

Action: Determine whether the geographic question actually asks about mapped road-centerline supply, traversable movement or access to destinations. If road density fits, establish eligible route classes and whether divided carriageways count, meaningful area support/land-water denominator and source completeness; only then calculate clipped eligible road length per declared area, with units and boundary allocation explicitly stated.

Limits: World Bank WDI definition is a reference example, not a mandatory local definition. Density is not an access, quality, or adequacy measure.

Check: Recompute numerator and denominator independently, verify dimensional units, and compare the pooled ratio to the weighted combination of area-level totals.

Sources: [Glossary | DataBank](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/IS.ROD.DNST.K2)

### use-graph-for-network-questions

When: The requested outcome depends on intersections, route connectivity, shortest paths, or network-based access rather than only mapped road length or straight-line proximity.

Action: Construct and validate a mode-appropriate graph preserving direction, parallel edges, and grade-separated topology as supported by the source; choose simplification/consolidation and undirected vs directed representation to match the metric, and document these choices.

Limits: OSMnx semantics describe OSM-derived graphs and do not repair arbitrary source data. Graph topology alone does not establish legal access, condition, or travel time.

Check: Inspect component structure, node degree, isolated nodes, road direction and edge costs; test representative routes and grade-separated crossings against source attributes.

Sources: [Getting Started - OSMnx 2.1.1 documentation](https://osmnx.readthedocs.io/en/stable/getting-started.html)

### aggregate-access-population-transparently

When: Aggregating road lengths, density, or a population access share across reporting polygons or interpreting access patterns.

Action: Specify clipping/assignment and boundary conventions; aggregate numerators and denominators separately before deriving pooled rates. Keep Euclidean proximity distinct from network access. When using an RAI-style measure, identify population, rural classification, qualifying all-season roads and the 2 km criterion explicitly.

Limits: The RAI threshold is an operational index definition, not a universal measure of accessibility; it depends on road condition, rural classification, population resolution, and Euclidean-buffer assumptions.

Check: Check population numerator against the target population denominator, test boundary cells/points and clipping cases, and compare pooled ratios with hand calculations and map inspection.

Sources: [A global implementation of the rural access index](https://frontiersin.org/articles/10.3389/frsen.2024.1375476/full), [Set operations with overlay — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/set_operations.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Only the dependency-free ratio helper was executed against self-authored numerical and boundary cases; GeoPandas overlay, CRS selection, graph construction, routing, and raster population methods are guidance examples and were not integration-tested on real geospatial inputs.
- No independently supplied reference suite or independent expert review was available; passing helper tests do not validate the conceptual GIS guidance or data fitness.
- Indicator definitions remain source-, jurisdiction-, purpose-, geography-, and date-dependent; no universal road-class filter, access threshold, or topology policy is established.
- The package does not establish universal correctness or prove improvement over an unassisted agent.
