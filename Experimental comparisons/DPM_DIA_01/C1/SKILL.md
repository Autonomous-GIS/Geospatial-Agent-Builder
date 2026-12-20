# Road Data Quality Assessment (Python GIS)

## Purpose

Use this skill to assess the quality of road centerline data with Python. It covers geometry, topology, attributes, network structure, positional accuracy, and completeness. It is intended for GeoPackage, GeoJSON, Shapefile, PostGIS, and similar vector data.

The goal is to produce **reproducible diagnostics and documented findings**, not to silently alter source data. Treat automated flags as candidates for review: road networks contain legitimate exceptions such as cul-de-sacs, bridges, tunnels, divided highways, and private roads.

## When to use this skill

Apply it when asked to:

- Audit or compare road datasets.
- Find invalid, empty, duplicate, disconnected, or suspicious features.
- Validate road attributes against a schema or reference data.
- Assess whether a network is suitable for routing, mapping, or analysis.
- Measure changes in quality between releases.
- Recommend or apply controlled repairs.

## Core principles

1. **Preserve the source.** Keep an immutable copy of input data. Write repairs to a separate output and retain the original feature ID.
2. **Establish the coordinate reference system (CRS) first.** Distances, lengths, buffers, and tolerances require a suitable projected CRS with known linear units.
3. **Use fit-for-purpose tolerances.** A tolerance must reflect source scale, positional accuracy, and intended use. Never assume one universal snapping distance.
4. **Separate detection from correction.** Report flags and evidence before changing geometry or attributes.
5. **Interpret topology in context.** A line crossing is not necessarily a junction; endpoints are not necessarily errors.
6. **Record decisions.** Include thresholds, software versions, input identifiers, and repair operations in the report.

## Quality dimensions

| Dimension | Examples of checks |
|---|---|
| Geometry | Null or empty geometry, wrong type, invalid geometry, zero-length lines, multipart features |
| Topology | Gaps, dangling endpoints, unintended intersections, overlaps, duplicate lines |
| Attributes | Required fields, nulls, invalid codes, inconsistent values, impossible combinations |
| Network structure | Isolated components, unreachable areas, unexpected degree patterns, directionality |
| Position and shape | Offset from a trusted reference, implausible length or sinuosity, positional outliers |
| Completeness and consistency | Missing roads, inconsistent coverage, differences from another release or reference |
| Metadata | CRS, units, source date, lineage, scale or accuracy information |

## Recommended workflow

### 1. Inspect the input

Identify the file or layer, feature count, geometry types, CRS, fields, null rates, and geometry bounds. Check for mixed or unexpected geometry types before processing.

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg", layer="roads")

print("Features:", len(roads))
print("CRS:", roads.crs)
print("Geometry types:", roads.geom_type.value_counts(dropna=False))
print("Fields:", roads.columns.tolist())
print("Bounds:", roads.total_bounds)
```

**Expected outcome:** a basic inventory that exposes missing CRS information, unexpected geometry types, empty layers, or schema differences.

Do not infer a CRS solely from coordinate values. If the CRS is missing or suspect, confirm it from authoritative metadata. `set_crs()` assigns CRS metadata; it does **not** transform coordinates. Use `to_crs()` to transform coordinates.

### 2. Establish a working CRS

Choose a projected CRS appropriate for the study area and measurement units. For regional work, select a suitable local projection; for large or multi-zone areas, assess projection distortion or use geodesic methods where appropriate.

```python
if roads.crs is None:
    raise ValueError("Input CRS is unknown; verify metadata before measuring.")

working_crs = "EPSG:32618"  # Example only; choose for the actual study area.
roads_m = roads.to_crs(working_crs)
```

A projected CRS is generally needed for lengths, endpoint distances, buffers, and snapping. Verify its units before applying thresholds. Do not assume every projected CRS uses metres.

### 3. Run geometry checks

Check for missing, empty, unexpected, and zero-length geometries before topology analysis.

```python
import pandas as pd

geom = roads_m.geometry

geometry_report = pd.DataFrame({
    "missing": geom.isna(),
    "empty": geom.is_empty.fillna(False),
    "valid": geom.is_valid.fillna(False),
    "type": roads_m.geom_type,
})

geometry_report["zero_length"] = (
    geom.length.fillna(0) == 0
)

print(geometry_report.sum(numeric_only=True))
print(geometry_report["type"].value_counts(dropna=False))
```

For a line network, expected types are usually `LineString` or `MultiLineString`. Flag other types for review. A `MultiLineString` may be valid source data, but may need to be split into parts for endpoint or graph analysis. Preserve the original feature ID when exploding multipart features.

For invalid geometries, inspect the cause before repair. `make_valid` may change geometry structure and is not a general-purpose road-line repair. Do not apply polygon-oriented validity rules blindly to linework.

```python
# Shapely 2.x example: use only after reviewing invalid features.
from shapely import make_valid

invalid = ~roads_m.geometry.is_valid
roads_repaired = roads_m.copy()
roads_repaired.loc[invalid, "geometry"] = (
    roads_repaired.loc[invalid, "geometry"].map(make_valid)
)
```

Keep repaired output separate and compare feature counts, types, lengths, and locations against the original.

### 4. Check required attributes and domain rules

Define a schema from the data specification or intended use. Check missing fields, nulls, invalid codes, and cross-field rules.

```python
required_fields = ["road_id", "road_class"]
missing_fields = [c for c in required_fields if c not in roads.columns]
if missing_fields:
    raise ValueError(f"Missing required fields: {missing_fields}")

null_counts = roads[required_fields].isna().sum()

allowed_classes = {"motorway", "primary", "secondary", "local"}
bad_class = ~roads["road_class"].isin(allowed_classes) & roads["road_class"].notna()

print("Null counts:\n", null_counts)
print("Invalid road_class rows:", int(bad_class.sum()))
```

Common rules include:

- Unique, non-null identifiers.
- Enumerated values restricted to documented domains.
- Speed limits within plausible, jurisdiction-specific ranges.
- One-way values restricted to known codes.
- Required attributes present for specified road classes.
- Consistent combinations, such as access restrictions matching road type.

Do not classify values as incorrect based only on generic assumptions. Document the authoritative domain and exceptions.

### 5. Check lengths and shape plausibility

Compute length in a suitable projected CRS. Flag unusually short or long features for review; thresholds depend on segmentation rules and data scale.

```python
roads_m = roads_m.copy()
roads_m["length_m"] = roads_m.geometry.length

short_threshold_m = 1.0  # Example only; choose and document a fit-for-purpose value.
short = roads_m["length_m"] < short_threshold_m
```

A useful diagnostic is sinuosity, the ratio of line length to endpoint distance. It can identify unusual shapes but is not a correctness test: switchbacks, ramps, and curved roads can be legitimate.

```python
import numpy as np

def endpoint_distance(line):
    if line is None or line.is_empty or line.geom_type != "LineString":
        return np.nan
    coords = list(line.coords)
    if len(coords) < 2:
        return 0.0
    return line.project(line.boundary.geoms[0]) if False else (
        line.coords[0][0] * 0  # placeholder avoided below
    )
```

For practical use, calculate endpoint distance directly from the first and last coordinate, and handle multipart lines explicitly:

```python
from math import hypot

def line_endpoint_distance(line):
    if line is None or line.is_empty or line.geom_type != "LineString":
        return float("nan")
    coords = line.coords
    if len(coords) < 2:
        return 0.0
    x1, y1 = coords[0][:2]
    x2, y2 = coords[-1][:2]
    return hypot(x2 - x1, y2 - y1)

roads_m["endpoint_dist_m"] = roads_m.geometry.map(line_endpoint_distance)
roads_m["sinuosity"] = roads_m["length_m"] / roads_m["endpoint_dist_m"].replace(0, np.nan)
```

Do not use this function directly on `MultiLineString` features. Explode them or calculate per-part measures first.

### 6. Assess duplicates and overlaps

Exact duplicate detection should account for reversed coordinate order. With Shapely 2.x, normalized geometry can help identify identical linework:

```python
# Shapely 2.x
roads_m["geom_key"] = roads_m.geometry.map(
    lambda g: g.normalize().wkb_hex if g is not None and not g.is_empty else None
)
duplicate_geometry = roads_m["geom_key"].duplicated(keep=False)
```

A duplicate geometry is not automatically an error: records may represent separate carriageways, overlapping route designations, or different valid attribution. Compare IDs, attributes, direction, and source rules before removal.

Partial overlaps and near-duplicates require spatial analysis. Use spatial indexes to limit candidate pairs, then calculate intersection or distance. Establish a meaningful overlap length or proximity threshold, and avoid comparing every feature to every other feature on large datasets.

### 7. Assess endpoint connectivity

Endpoint gaps are often useful indicators of digitizing or segmentation issues. Build an endpoint dataset and find nearby endpoints within a documented tolerance. A pair closer than the tolerance is a **candidate connection**, not proof that the roads should connect.

Important exceptions include:

- Cul-de-sacs and legitimate dead ends.
- Bridges or tunnels crossing other roads without connecting.
- Divided highways and ramps.
- Roads meeting at grade but not yet noded in the source.
- Intentional disconnected features such as ferry links or access roads.

For large datasets, use a spatial index or `scipy.spatial.cKDTree` rather than nested pairwise loops. Compare endpoints in a projected CRS. Record endpoint feature ID, end position, nearest other endpoint, distance, and relevant road attributes.

A topology tolerance should be small relative to positional accuracy and should not bridge known grade-separated features. Consider using bridge, tunnel, layer, level, and junction attributes to suppress false connections.

### 8. Assess intersections and network topology

A 2D line intersection does not establish a traversable junction. Before noding crossings, account for vertical separation and access rules.

Useful topology diagnostics include:

- Endpoint degree: number of incident segments at a node.
- Dangling endpoints: degree-one nodes, reviewed against expected dead ends.
- Isolated components: connected road groups separated from the main network.
- Unintended intersections: crossings without a junction or grade separation explanation.
- Unnoded intersections: line crossings that should connect but are not split at the intersection.
- Duplicate or overlapping edges.
- One-way or access restrictions inconsistent with routing attributes.

For routing analysis, construct nodes using an explicit snapping or coordinate-precision policy, and preserve edge identifiers and direction attributes. Do not create a graph by rounding coordinates without testing the effect: rounding can merge nearby but separate roads or fail to merge intended connections. For complex networks, use a suitable network-building tool or a documented noding workflow and validate the result against the source geometry.

### 9. Assess positional accuracy

If a trusted reference is available, compare road geometry to it in an appropriate CRS. Possible measures include:

- Distance from sampled source points to the nearest reference line.
- Hausdorff distance for paired features.
- Mean, median, percentile, and maximum offsets.
- Percentage of length within a specified buffer.

Pair features carefully before comparing them. Nearest-neighbor matches can pair the wrong carriageway or parallel road. Restrict comparisons by location, road class, name, or stable identifiers where available. Report the reference dataset, its date, and known accuracy.

### 10. Assess completeness and change

Completeness cannot be inferred from the road layer alone. Compare against authoritative reference data, imagery, expected coverage, or a previous release. Distinguish:

- Missing roads.
- Extra roads.
- Changed geometry.
- Changed attributes.
- Legitimate additions or removals between data dates.

Use stable IDs when available; otherwise use spatial and attribute matching. Avoid interpreting every unmatched feature as an error. Differences may reflect different dates, access policies, or mapping specifications.

## Implementation guidance

### Prefer a staged, report-first workflow

1. Load and inventory the dataset.
2. Confirm CRS and schema.
3. Create diagnostic flags without changing source geometry.
4. Export flagged features and summary statistics.
5. Review exceptions with domain context.
6. Apply only approved repairs to a separate output.
7. Re-run the same checks and compare before/after results.

Use `geopandas`, `shapely`, `pyproj`, `pandas`, and optionally `scipy` or `networkx`. For large datasets, use spatial indexes, database-side processing, chunking, and efficient formats such as GeoPackage or Parquet. Avoid unnecessary full pairwise comparisons.

### Report design

A useful report contains:

- Input path, layer, date, and feature count.
- CRS and measurement units.
- Software and library versions.
- Rules and tolerances, including rationale.
- Count and percentage flagged for each check.
- Feature IDs and evidence for each flag.
- Known limitations and manual-review status.
- Repairs applied, if any, with before/after metrics.

Export flagged features to a separate layer or table. Do not rely on console output alone for operational QA.

## Common errors and how to avoid them

- **Measuring in geographic coordinates:** lengths and distances are in angular units. Reproject or use geodesic methods.
- **Confusing `set_crs` and `to_crs`:** one assigns metadata; the other transforms coordinates.
- **Using arbitrary snapping tolerances:** can close real gaps incorrectly or merge distinct roads. Justify and test thresholds.
- **Treating every dangling endpoint as a defect:** dead ends and access roads are often valid.
- **Treating every crossing as a junction:** bridges, tunnels, and grade-separated roads require vertical context.
- **Repairing geometry automatically:** repairs can alter shapes, types, or feature counts. Preserve originals and compare results.
- **Ignoring multipart features:** endpoint and graph logic can behave incorrectly unless parts are handled explicitly.
- **Comparing all feature pairs:** this is slow and can exhaust memory. Use spatial indexes and candidate filters.
- **Dropping duplicates automatically:** identical geometry may encode different valid routes or attributes.
- **Using a reference without checking its date and accuracy:** disagreement may reflect source differences rather than a defect.
- **Assuming a passed check means the data is correct:** automated checks detect specified conditions only; they do not establish completeness or semantic correctness.

## Verification and acceptance

Verify results at both the data and operational levels:

1. **Reproducibility:** rerunning the workflow with the same inputs, parameters, and software produces the same counts and flags.
2. **CRS and units:** confirm the working CRS is appropriate and that thresholds are in the intended units.
3. **Spot checks:** inspect flagged and unflagged features on a map, including known bridges, cul-de-sacs, and complex interchanges.
4. **Boundary checks:** test features near the dataset edge, where missing connections may be caused by clipping.
5. **Before/after comparison:** if repairs were made, compare feature counts, geometry types, lengths, and affected IDs.
6. **Routing tests:** if the network is intended for routing, test known origin-destination pairs, direction restrictions, and connectivity.
7. **Independent evidence:** where possible, compare against trusted imagery, field data, authoritative records, or a separate quality process.

A check is verified when its rule is explicit, its flagged cases are inspectable, its assumptions are documented, and representative results have been reviewed. Report unresolved flags rather than treating them as confirmed errors.

## Assumptions and limitations

- The input is intended to represent road centerlines, but its specification may differ by source.
- A road centerline dataset may not include driveways, private roads, trails, or ramps unless specified.
- 2D geometry may omit elevation and cannot by itself resolve grade-separated crossings.
- Attribute codes and acceptable accuracy thresholds must come from the data provider or project requirements.
- Automated QA can identify anomalies, but completeness and semantic correctness generally require external evidence or expert review.