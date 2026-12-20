---
name: python-road-infrastructure-indicators
description: Methods and implementation guidance for calculating, interpreting, and validating road-infrastructure indicators with Python GIS tools.
---

# Python GIS for Road Infrastructure Indicators

## Purpose

Use this skill to design reproducible analyses of road networks and road-related infrastructure indicators. It covers data preparation, network construction, indicator selection, spatial aggregation, implementation, interpretation, and quality assurance.

Apply it when a task involves road length or density, network connectivity, accessibility, route structure, road hierarchy, or related infrastructure measures. First establish what the indicator is intended to measure: a geometric property of the road supply, a property of network structure, or access to a destination. These are different concepts and should not be treated as interchangeable.

## Core principles

1. **Define the indicator before processing data.** Specify its formula, spatial unit, time period, included road types, treatment of duplicates, and intended interpretation.
2. **Match the method to the question.** A buffer-based measure, a graph measure, and a route-time measure answer different questions.
3. **Use suitable coordinate systems and units.** Measure length and area in an appropriate projected CRS, not in longitude and latitude.
4. **Preserve provenance.** Record source, download or snapshot date, filters, CRS, software versions, and important parameters.
5. **Treat results as data-dependent.** Incomplete coverage, classification differences, and topology errors can dominate apparent geographic differences.
6. **Validate intermediate outputs.** Check geometry, topology, units, counts, and plausibility before interpreting indicators.

## 1. Define the analysis

Before writing code, document:

- **Study area:** boundary, exclusions, and whether roads crossing its edge are retained.
- **Spatial unit:** grid cell, census area, municipality, catchment, or network node.
- **Time period:** source date and whether the network is a snapshot or time series.
- **Road universe:** which classes count as roads; treatment of private, service, unpaved, pedestrian, cycle, and construction roads.
- **Indicator definition:** numerator, denominator, units, and aggregation method.
- **Network assumptions:** directionality, access restrictions, turn restrictions, speeds, and connectivity rules.
- **Intended interpretation:** supply, connectivity, potential access, or realized travel time.

Indicators should be named precisely. For example, “road length per square kilometre” is not the same as “road density near residents,” and neither by itself measures access to services.

## 2. Common data and Python tools

Typical vector inputs include road centerlines, administrative boundaries, population data, destination locations, and road attributes such as class, speed, surface, or access restrictions.

Common tools:

- **GeoPandas:** reading, filtering, reprojection, overlay, spatial joins, and aggregation.
- **Shapely:** geometry operations and validity checks.
- **NetworkX:** graph-based connectivity and shortest-path calculations.
- **OSMnx:** OpenStreetMap network retrieval and useful network operations.
- **pyproj:** CRS and coordinate transformations.
- **Rasterio / rioxarray:** raster population, travel-cost, and accessibility surfaces.
- **scikit-learn / SciPy:** spatial statistics or nearest-neighbour calculations when appropriate.

Use a suitable projected CRS for local distances and areas. For large regions, use an appropriate regional projection or geodesic methods. Do not assume a single projection is accurate everywhere.

## 3. Prepare and inspect road data

### Basic preparation

1. Read the data and inspect its CRS, columns, geometry types, row count, and source metadata.
2. Reproject roads and analysis boundaries to a suitable measurement CRS.
3. Retain the intended road classes and access types; document the filter.
4. Repair or remove invalid or empty geometries where appropriate.
5. Identify duplicate or overlapping records before calculating total length.
6. Clip only when the indicator definition requires it. Clipping linework to boundaries can create fragments and should not be confused with network simplification.

Example:

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg")
areas = gpd.read_file("areas.gpkg")

if roads.crs is None or areas.crs is None:
    raise ValueError("Assign a known CRS before spatial operations.")

# Choose a suitable local/regional projected CRS for the study area.
metric_crs = "EPSG:XXXX"  # Replace with an appropriate CRS.
roads = roads.to_crs(metric_crs)
areas = areas.to_crs(metric_crs)

roads = roads.loc[
    roads.geometry.notna()
    & ~roads.geometry.is_empty
].copy()

roads["geometry_valid"] = roads.geometry.is_valid
```

`EPSG:XXXX` is a placeholder, not a usable CRS. Select the CRS from the study-area location and the measurement being made. Repair invalid geometry only with a deliberate method and inspect the result; geometry repair can change features.

### Duplicate and overlapping lines

Duplicates can inflate length and density. Compare stable feature IDs where available, and inspect identical or near-identical geometries and coincident carriageways. Do not automatically dissolve all roads: parallel carriageways may represent real infrastructure, while overlapping records may be duplicate data.

Choose and document whether the indicator counts:

- centerline distance,
- each mapped carriageway,
- unique physical road corridors, or
- road lane-kilometres, if lane counts are available and reliable.

These produce different values.

## 4. Road infrastructure indicators

### 4.1 Total road length

**Definition:** Sum of the lengths of included road features.

**Use when:** Measuring the amount of mapped road infrastructure in a region or road class.

**Implementation:**

```python
roads["length_m"] = roads.geometry.length
total_length_km = roads["length_m"].sum() / 1000
```

**Assumptions and cautions:**

- The data are in a suitable projected CRS.
- Duplicates and class filters have been handled.
- The chosen representation (centerline or carriageway) matches the intended measure.
- Length is a supply measure; it does not describe population coverage or network usability.

### 4.2 Road length density

**Definition:** Road length divided by a defined area, commonly km of road per km².

\[
D_i = \frac{\sum_j L_{ij}}{A_i}
\]

where \(L_{ij}\) is the length of road segment \(j\) assigned to area \(i\), and \(A_i\) is the area of the analysis unit.

**Use when:** Comparing road provision across areas, provided the same road definition and area convention are used.

**Implementation guidance:**

- Decide whether road segments are assigned by their centroid, clipped to polygons, or apportioned by length within each polygon.
- For a boundary-sensitive measure, intersect roads with polygons and sum the in-area portions.
- State whether \(A_i\) is total land area, habitable land area, or another denominator.
- Use consistent handling of water, uninhabited territory, and boundary roads.

### 4.3 Road length by class or surface

**Definition:** Length grouped by a road attribute such as functional class, surface, or access type.

**Use when:** Characterizing the composition of road supply or comparing road hierarchy.

Check classification consistency across sources and regions. “Primary,” “arterial,” or “paved” may not be defined consistently. Report missing or unknown classifications instead of silently dropping them.

### 4.4 Intersection density and node-based connectivity

**Definition:** Count of network intersections per unit area, or another stated measure of junction concentration.

**Use when:** Comparing street-network grain or potential route choice in environments where the source captures intersections consistently.

A raw count of line endpoints is not an intersection count. Build or clean a network graph and define what constitutes a junction. Decide whether to include cul-de-sacs, grade-separated crossings, private access, and minor paths. A bridge crossing a road should not be treated as a connected intersection unless there is an actual connection.

### 4.5 Connectivity and network structure

Common graph indicators include:

- **Connected components:** groups of mutually reachable graph nodes.
- **Degree:** number of incident edges at a node.
- **Dead-end share:** share of relevant nodes with degree one, under the chosen graph definition.
- **Cyclomatic number:** \(E - V + C\), where \(E\) is edge count, \(V\) is node count, and \(C\) is component count; describes independent cycles for an undirected graph.
- **Intersection-to-segment measures:** require an explicit rule for identifying junctions and segments.

**Use when:** Evaluating network structure, route choice potential, or fragmentation.

Graph indicators are sensitive to network simplification, study-area boundaries, grade separation, and source completeness. Report graph construction rules with results.

### 4.6 Accessibility to destinations

Accessibility indicators relate the network to destinations and, ideally, travel cost. Examples include:

- shortest network distance or travel time to the nearest destination;
- number of destinations reachable within a threshold;
- population reachable within a time threshold;
- cumulative opportunity or gravity-based accessibility.

A cumulative-opportunity measure can be written as:

\[
A_i(T) = \sum_j O_j \mathbf{1}(t_{ij} \le T)
\]

where \(O_j\) is opportunity at destination \(j\), \(t_{ij}\) is network travel time from origin \(i\), and \(T\) is a stated threshold.

**Use when:** The question concerns access to services, jobs, or facilities rather than road supply alone.

State whether origins are points, population-weighted cells, or network nodes; how origins and destinations are snapped to the network; the travel mode; speed model; time threshold; and destination selection. Straight-line buffers are not substitutes for network travel time when barriers or route structure matter.

### 4.7 Redundancy and alternative routing

Possible measures include the number of edge-disjoint or node-disjoint routes, alternate-route availability, or changes in accessibility after removing an edge or set of edges.

**Use when:** Assessing resilience or network redundancy, especially for critical links.

Define the failure scenario and routing assumptions. A graph-based redundancy score is not, by itself, an engineering assessment of asset condition, capacity, or actual emergency performance.

## 5. Spatial assignment and aggregation

Spatial assignment affects results. Choose a method that fits the indicator:

- **Line clipping / intersection:** assigns the portion of road length within each polygon. Suitable for length by area, but boundary intersections may split features.
- **Centroid assignment:** assigns a whole feature to the polygon containing its centroid. Simpler, but can misrepresent long lines that cross multiple areas.
- **Nearest-network-node assignment:** useful for connecting origins or destinations to a graph, subject to a documented snapping distance and access rule.
- **Grid aggregation:** often supports consistent comparisons, but grid size and alignment affect measured values.
- **Population-weighted aggregation:** useful when describing residents’ access or exposure; distinguish it from area-weighted averages.

Avoid interpreting administrative-area averages as equally representative of every resident. Large rural areas and dense urban areas can have very different internal patterns.

## 6. Build and use a road graph

A graph represents intersections as nodes and road sections as edges. For routing, edge attributes commonly include length, travel time, direction, access restrictions, and road class.

When constructing a graph from line data:

1. Split lines at true intersections and endpoints.
2. Avoid connecting grade-separated crossings without a physical junction.
3. Preserve one-way and restricted-access information where available.
4. Decide whether parallel carriageways remain separate.
5. Handle disconnected components and island networks explicitly.
6. Snap origins and destinations to the network with a defensible distance limit.
7. Keep edge geometry and IDs so route results can be traced back to source features.

For an edge length \(d\) in metres and assumed speed \(v\) in km/h, a simple travel-time estimate in seconds is:

\[
t = \frac{d}{1000v} \times 3600
\]

This is a model, not an observed travel time. It ignores congestion, intersections, grade, restrictions, and mode-specific conditions unless these are modelled separately. Use speed data appropriate to the travel mode and context; do not infer precise times from road class without reporting the assumptions.

## 7. Example: length density by polygon

The following pattern apportions road length by the portion of each line inside each analysis polygon. It assumes valid polygon boundaries and a projected CRS with metre units.

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg")
areas = gpd.read_file("areas.gpkg")

metric_crs = "EPSG:XXXX"  # Replace with a suitable projected CRS.
roads = roads.to_crs(metric_crs)
areas = areas.to_crs(metric_crs)

# Keep only the road types defined for this indicator.
# Example: roads = roads[roads["class"].isin(included_classes)].copy()

roads = roads.loc[
    roads.geometry.notna() & ~roads.geometry.is_empty
].copy()

# Create a stable area identifier before overlay.
areas = areas.reset_index(drop=True).copy()
areas["area_id"] = areas.index

pieces = gpd.overlay(
    roads[["geometry"]],
    areas[["area_id", "geometry"]],
    how="intersection",
    keep_geom_type=False,
)

pieces = pieces.loc[
    pieces.geometry.notna() & ~pieces.geometry.is_empty
].copy()
pieces["length_m"] = pieces.geometry.length

lengths = pieces.groupby("area_id")["length_m"].sum()

areas["road_km"] = areas["area_id"].map(lengths).fillna(0) / 1000
areas["area_km2"] = areas.geometry.area / 1_000_000
areas["road_km_per_km2"] = areas["road_km"] / areas["area_km2"]
```

Check for zero-area polygons before division. If polygons overlap, overlay may assign a road portion to more than one area. Resolve overlaps or explicitly account for this. For very large datasets, use spatial indexing, partitioning, or an efficient database workflow; verify that performance optimizations preserve the same calculation.

## 8. Assumptions and limitations

Road indicators depend on source coverage, mapping practices, and analysis choices. Common limitations include:

- **Coverage bias:** rural, private, informal, or newly built roads may be missing.
- **Classification bias:** road classes may differ by jurisdiction or source.
- **Temporal mismatch:** road data, population, and destinations may refer to different years.
- **Geometry limitations:** mapped centerlines may not represent carriageway width, lanes, capacity, or condition.
- **Access limitations:** a mapped road may not be publicly accessible or usable by all travel modes.
- **Spatial-unit effects:** aggregation, grid size, and boundary choice can change results.
- **Model assumptions:** speeds, turn costs, and snapping rules may strongly affect accessibility outputs.
- **Topological uncertainty:** coincident or near-intersecting features, bridges, tunnels, and disconnected lines can distort graph measures.

Do not infer road safety, quality, capacity, or resilience from road length or density alone. Those require additional data and suitable methods.

## 9. Common errors and remedies

| Error | Consequence | Remedy |
|---|---|---|
| Measuring in geographic coordinates | Lengths and areas are wrong or in angular units | Reproject appropriately or use geodesic measurement |
| Treating all line crossings as connected | False routes and inflated connectivity | Use grade-separation attributes and inspect junctions |
| Counting duplicated lines | Inflated road length and density | Inspect IDs, coincident geometry, and source layers |
| Using total polygon area without explanation | Misleading comparisons across water or uninhabited areas | State denominator; consider a defensible alternative |
| Assigning whole roads by centroid | Misallocation of long roads across boundaries | Clip or apportion by in-area length when appropriate |
| Ignoring one-way/access restrictions | Unrealistic routing and travel times | Preserve direction and access rules in the graph |
| Snapping destinations too far | Artificially creates access | Set and report a maximum snap distance; flag unmatched points |
| Using straight-line distance as network accessibility | Understates barriers and route structure | Use network travel costs when network access is the question |
| Mixing years or incompatible sources | Confounds geographic differences with data differences | Align dates where possible and disclose mismatches |
| Dropping unknown road classes | Systematic undercount | Report unknown share and decide explicitly how to treat it |
| Reporting an accessibility score without its inputs | Results cannot be reproduced or interpreted | Publish thresholds, destinations, speeds, mode, and aggregation rules |
| Repairing geometry without review | Can alter topology or line shape | Compare counts, lengths, and representative geometries before and after |

## 10. Expected outcomes

A well-documented analysis should produce:

- a cleaned, projected road dataset or network with known limitations;
- an indicator table keyed to the chosen spatial units;
- units and definitions for every output field;
- maps or summaries that show geographic variation without implying unsupported precision;
- diagnostics covering missing, filtered, unmatched, or invalid data;
- a reproducible record of sources, dates, parameters, CRS, and software environment.

Output values should be plausible for the study area and consistent with the stated road definition. Large differences between areas should be investigated rather than assumed to be substantive.

## 11. Verification checklist

### Data and geometry

- [ ] All inputs have a known and appropriate CRS.
- [ ] Measurement CRS units are understood and suitable for the region.
- [ ] Geometry types, nulls, empties, and invalid features are checked.
- [ ] Feature counts and road-class distributions are recorded before and after filtering.
- [ ] Duplicate and overlapping records are investigated.
- [ ] Source dates and spatial coverage are documented.

### Indicator calculations

- [ ] Formula, numerator, denominator, and units are explicit.
- [ ] Boundary assignment and clipping rules are stated.
- [ ] Road classes and access types are handled consistently.
- [ ] Zero denominators, missing classifications, and unmatched features are handled explicitly.
- [ ] Length and area totals are independently spot-checked.
- [ ] Aggregation does not silently double-count overlapping polygons or lines.

### Network and accessibility calculations

- [ ] Known bridges, tunnels, grade-separated crossings, and barriers are checked.
- [ ] Directionality and access restrictions are represented or explicitly omitted.
- [ ] Disconnected components and isolated origins/destinations are reported.
- [ ] Snapping distances and unmatched points are reviewed.
- [ ] Travel speeds, thresholds, mode, and destination rules are documented.
- [ ] A few routes or travel times are manually inspected for plausibility.

### Sensitivity and reproducibility

- [ ] Key choices are tested where feasible, such as road-class filters, grid size, or speed assumptions.
- [ ] Results are compared with a simple independent calculation or known benchmark.
- [ ] Representative features and areas are visually inspected on a map.
- [ ] Intermediate outputs and parameters can be reproduced from source data.
- [ ] The interpretation matches the indicator and acknowledges data limitations.

## 12. Reporting template

For each indicator, report:

- **Name and definition**
- **Formula and units**
- **Spatial unit and denominator**
- **Road classes and access rules included**
- **Data source and date**
- **CRS and measurement method**
- **Network or routing assumptions, if applicable**
- **Known limitations and missing-data share**
- **Validation checks performed**
- **Interpretation boundaries**—what the indicator does and does not measure

A concise, precise definition is more valuable than an elaborate indicator label. State the calculation plainly so another analyst can reproduce it.