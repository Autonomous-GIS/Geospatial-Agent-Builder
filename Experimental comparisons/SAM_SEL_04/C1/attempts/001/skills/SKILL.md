---
name: polygon-adjacency-analysis
description: Reusable guidance for defining, computing, auditing, and validating polygon adjacency in Python GIS workflows.
---

# Polygon Adjacency Analysis

## Purpose

Use this skill to determine which polygon features are neighbors and to produce a reproducible adjacency table or graph. Apply it to administrative areas, parcels, ecological zones, planning units, and other polygon datasets.

The first task is to define what “adjacent” means. Different definitions produce different neighbor sets; never rely on an unspecified default.

## Core concepts

### Adjacency rules

- **Queen contiguity:** Two polygons are neighbors when their boundaries share any point. This includes shared edges and point-only corner contacts.
- **Rook contiguity:** Two polygons are neighbors only when their boundaries share a line segment of positive length. Point-only contacts do not count.
- **Distance-based neighbors:** Two polygons are neighbors when their boundaries or geometries are within a chosen distance. This is not the same as queen or rook contiguity.
- **Overlap:** Polygon interiors share positive area. Overlap is generally a data-quality condition to report separately, not ordinary contiguity.
- **Containment:** One polygon lies within another. This is not adjacency under boundary-contiguity definitions unless their boundaries also meet.

For polygon partitions, a useful interpretation is:

- **Queen:** boundary-boundary contact, including a point contact, with overlapping pairs excluded.
- **Rook:** shared boundary length greater than a chosen threshold, with overlapping pairs excluded.

Some tools define contiguity differently or treat overlaps as neighbors. State the chosen definition in analysis notes and outputs.

### Topological predicates

- `intersects` identifies candidate pairs. It includes touching and overlapping polygons, so it is not by itself an adjacency rule.
- `touches` identifies geometries whose boundaries meet while their interiors do not intersect. It excludes overlapping polygons, but does not distinguish queen from rook.
- Intersecting **polygon boundaries** and measuring the result distinguishes point-only contact from shared boundary length.
- Polygon intersection area is useful for identifying overlaps.

### Coordinate reference systems and units

Topology is generally independent of coordinate units, but length and area thresholds are not. Compute shared lengths, areas, and distance thresholds in an appropriate **projected CRS** for the study area. Thresholds use that CRS’s units, which may be feet or meters; projected does not automatically mean meters.

Do not measure shared lengths or distances directly in longitude/latitude degrees.

## Recommended workflow

1. **Choose and document the rule.** Specify queen, rook, or distance-based adjacency, and decide how overlaps are handled.
2. **Inspect the input.** Confirm the active geometry, CRS, feature identifiers, geometry types, null or empty geometries, and validity.
3. **Prepare geometry deliberately.** If repair or snapping is necessary, record the operation and inspect its effects. Do not silently buffer polygons to make them touch.
4. **Generate candidates efficiently.** Use a spatial index through GeoPandas spatial joins rather than testing every possible pair for large datasets.
5. **Measure exact relationships.** For each unique candidate pair, calculate boundary intersection length and polygon intersection area.
6. **Return an undirected edge table.** Store each pair once, with consistent feature IDs and useful diagnostic fields.
7. **Audit results.** Check known cases, overlaps, isolated features, counts, and symmetry before using the adjacency graph downstream.

## GeoPandas implementation

The function below returns:

- `edges`: unique undirected adjacency pairs, with shared boundary length and overlap area.
- `overlaps`: candidate pairs whose intersection area exceeds `area_tol`, whether or not they are considered adjacent.

It requires valid, non-empty Polygon or MultiPolygon geometries in a projected CRS. `length_tol` is in CRS units; `area_tol` is in squared CRS units.

```python
import numpy as np
import geopandas as gpd
import pandas as pd


def polygon_adjacency(
    gdf: gpd.GeoDataFrame,
    *,
    rule: str = "queen",
    id_col: str | None = None,
    length_tol: float = 0.0,
    area_tol: float = 0.0,
    exclude_overlaps: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Compute polygon adjacency and report positive-area overlaps.

    Parameters
    ----------
    gdf:
        GeoDataFrame containing Polygon or MultiPolygon geometries.
    rule:
        "queen" includes point-only boundary contacts;
        "rook" requires shared boundary length > length_tol.
    id_col:
        Optional column of unique, non-null feature identifiers. If omitted,
        positional integer IDs (0..n-1) are used.
    length_tol:
        Minimum shared boundary length for rook adjacency, in CRS units.
    area_tol:
        Minimum intersection area to report an overlap, in squared CRS units.
    exclude_overlaps:
        If True, pairs with overlap area > area_tol are not included in edges.
        They are still reported in the overlaps table.

    Returns
    -------
    edges, overlaps:
        Pandas DataFrames. Each pair appears once, with the lower positional
        index first. Output IDs come from id_col when provided.
    """
    if rule not in {"queen", "rook"}:
        raise ValueError("rule must be 'queen' or 'rook'")
    if length_tol < 0 or area_tol < 0:
        raise ValueError("length_tol and area_tol must be non-negative")
    if gdf.crs is None:
        raise ValueError("Input GeoDataFrame must have a CRS")
    if not gdf.crs.is_projected:
        raise ValueError(
            "Use an appropriate projected CRS for length and area measurements"
        )

    geom = gdf.geometry
    if geom.isna().any():
        raise ValueError("Input contains null geometries")
    if geom.is_empty.any():
        raise ValueError("Input contains empty geometries")
    if not geom.is_valid.all():
        raise ValueError(
            "Input contains invalid geometries; repair and inspect them before analysis"
        )

    allowed = {"Polygon", "MultiPolygon"}
    bad_types = sorted(set(geom.geom_type) - allowed)
    if bad_types:
        raise ValueError(f"Expected Polygon/MultiPolygon geometries; found {bad_types}")

    n = len(gdf)
    if id_col is None:
        ids = np.arange(n)
    else:
        if id_col not in gdf.columns:
            raise ValueError(f"id_col {id_col!r} is not a column in gdf")
        values = gdf[id_col]
        if values.isna().any():
            raise ValueError(f"id_col {id_col!r} contains null values")
        if not values.is_unique:
            raise ValueError(f"id_col {id_col!r} must contain unique values")
        ids = values.to_numpy()

    geoms = list(geom)

    edge_rows = []
    overlap_rows = []

    if n < 2:
        return (
            pd.DataFrame(columns=[
                "src", "dst", "shared_boundary_length", "overlap_area", "contact"
            ]),
            pd.DataFrame(columns=["src", "dst", "overlap_area"]),
        )

    # Separate ID columns and reset indexes to avoid dependence on the
    # GeoDataFrame's possibly duplicated or non-integer index.
    left = gpd.GeoDataFrame(
        {"src_pos": np.arange(n)},
        geometry=gpd.GeoSeries(geoms, crs=gdf.crs),
        crs=gdf.crs,
    )
    right = gpd.GeoDataFrame(
        {"dst_pos": np.arange(n)},
        geometry=gpd.GeoSeries(geoms, crs=gdf.crs),
        crs=gdf.crs,
    )

    # Spatial index generates intersecting candidates; exact rules are applied
    # below. Keep only one direction to create an undirected edge list.
    candidates = gpd.sjoin(left, right, how="inner", predicate="intersects")
    candidates = candidates.loc[
        candidates["src_pos"] < candidates["dst_pos"],
        ["src_pos", "dst_pos"],
    ].drop_duplicates()

    for src_pos, dst_pos in candidates.itertuples(index=False, name=None):
        a = geoms[int(src_pos)]
        b = geoms[int(dst_pos)]

        overlap_area = a.intersection(b).area
        boundary_contact = a.boundary.intersection(b.boundary)
        shared_length = boundary_contact.length

        src_id = ids[int(src_pos)]
        dst_id = ids[int(dst_pos)]

        is_overlap = overlap_area > area_tol
        if is_overlap:
            overlap_rows.append({
                "src": src_id,
                "dst": dst_id,
                "overlap_area": overlap_area,
            })

        if exclude_overlaps and is_overlap:
            continue

        if rule == "rook":
            adjacent = shared_length > length_tol
            contact = "rook" if adjacent else None
        else:
            # Queen means any boundary-boundary contact, including a point.
            adjacent = not boundary_contact.is_empty
            if not adjacent:
                contact = None
            elif shared_length > length_tol:
                contact = "shared_edge"
            else:
                contact = "point_or_subthreshold_contact"

        if adjacent:
            edge_rows.append({
                "src": src_id,
                "dst": dst_id,
                "shared_boundary_length": shared_length,
                "overlap_area": overlap_area,
                "contact": contact,
            })

    return (
        pd.DataFrame(edge_rows, columns=[
            "src", "dst", "shared_boundary_length", "overlap_area", "contact"
        ]),
        pd.DataFrame(overlap_rows, columns=["src", "dst", "overlap_area"]),
    )
```

### Example use

```python
# gdf is a GeoDataFrame in a suitable projected CRS.
queen_edges, overlaps = polygon_adjacency(
    gdf,
    rule="queen",
    id_col="feature_id",
    area_tol=0.01,  # squared CRS units; choose based on data precision
)

rook_edges, _ = polygon_adjacency(
    gdf,
    rule="rook",
    id_col="feature_id",
    length_tol=0.01,  # CRS units
    area_tol=0.01,
)

print(f"Queen edges: {len(queen_edges)}")
print(f"Rook edges: {len(rook_edges)}")
print(f"Overlapping candidate pairs: {len(overlaps)}")
```

A zero tolerance is exact in the coordinates supplied. Set nonzero tolerances based on the source data’s precision and the analysis scale; do not choose a threshold merely to make results look cleaner.

## Other methods and when to use them

### Distance-based adjacency

Use distance-based neighbors when features are separated by small gaps, when proximity rather than shared borders is the intended relationship, or when studying near-neighbor effects. Define whether distance means polygon-to-polygon distance, boundary-to-boundary distance, or centroid distance.

Use an appropriate projected CRS. In supported GeoPandas/Shapely versions, a spatial join with a `dwithin` predicate can efficiently find candidates; otherwise use a spatial index and calculate exact geometry distances. A distance threshold can connect polygons that do not share boundaries, so label the result as proximity-based rather than queen or rook contiguity.

### Centroid-based neighbors

Use centroid distance or nearest-neighbor methods only when the analytical question concerns representative locations. Centroids can lie outside concave polygons or in multipart gaps and do not measure border contact.

### Adjacency graphs

An edge table is a convenient, auditable representation of an undirected graph:

- each feature is a node;
- each adjacency pair is an edge;
- isolated features are nodes with degree zero.

Build a graph with a library such as NetworkX if graph algorithms are needed. Ensure all input features are added as nodes before adding edges, or isolated polygons may disappear from the graph. Use shared boundary length as an edge weight only when that is meaningful for the analysis.

## Geometry preparation and precision

- Check validity before analysis. Invalid polygons can cause errors or unreliable intersections.
- If repair is required, use an explicit repair operation such as `shapely.make_valid`, then inspect output types and areas. Repair may produce GeometryCollections or multipart results and may change the geometry.
- Reproject with GeoPandas `to_crs` when accurate length or area is needed. `set_crs` assigns CRS metadata; it does **not** transform coordinates.
- Snapping or precision reduction can resolve coordinate mismatches, but can also create or remove contacts. Apply it deliberately, document the precision grid, and compare before-and-after results.
- Do not use buffering as a general fix for polygon adjacency. Buffers change topology and may create artificial neighbors.
- For datasets intended to form a complete partition, investigate gaps, overlaps, duplicate polygons, and boundary misalignment before interpreting adjacency.

## Assumptions and limitations

- The input features represent the polygon units of interest and have meaningful, stable identifiers.
- A planar projected CRS is appropriate for the study area and its measurement needs.
- The intended adjacency definition and overlap policy are known.
- The code uses an R-tree/spatial index through GeoPandas. A compatible spatial-index backend is required.
- The implementation tests exact boundary contact in the stored coordinates. Nearly coincident boundaries are not automatically treated as touching.
- For global, polar, or very large-area datasets, a single planar projection may be unsuitable; choose a suitable regional projection or a geodesic-aware workflow.

## Common errors and how to avoid them

| Problem | Why it matters | Recommended action |
|---|---|---|
| Treating `intersects` as the final adjacency test | It includes overlaps and other non-contiguity cases | Use it to generate candidates, then inspect boundary contact and overlap area |
| Using an undefined queen/rook rule | Results differ, especially at corners | State the rule and overlap policy in the analysis |
| Measuring lengths or distances in degrees | Results are not meaningful linear distances | Reproject to a suitable projected CRS |
| Confusing `set_crs` with `to_crs` | Coordinates remain unchanged when only metadata is assigned | Use `to_crs` to transform coordinates |
| Ignoring overlaps | Overlapping units can create misleading relationships | Return and inspect overlap pairs separately |
| Assuming tiny gaps count as contact | Exact topological adjacency requires contact | Use a documented distance rule or controlled precision workflow |
| Using arbitrary tolerances | Thresholds can add or remove edges | Tie tolerances to coordinate precision, units, and study scale |
| Relying on row indexes as permanent IDs | Indexes may be duplicated, reordered, or reset | Use a stable unique identifier or explicitly document positional IDs |
| Repairing geometry without review | Repair can change geometry type, area, or topology | Audit repaired outputs and compare relevant summaries |
| Dropping isolated features from graph construction | Their absence can be mistaken for missing data | Add every polygon as a graph node before adding edges |

## Expected outcomes

A successful run should produce:

- one row per undirected adjacency pair;
- no self-pairs;
- a consistent pair ordering;
- a shared boundary length for each edge;
- a separate overlap report where requested;
- no unreported assumption about the adjacency rule or units.

An adjacency table alone does not include isolated features. Retain the source feature table when constructing graphs or reporting degree statistics.

## Verification and quality checks

### Structural checks

```python
# No self-edges.
assert (queen_edges["src"] != queen_edges["dst"]).all()

# Each undirected pair appears only once.
pairs = queen_edges.apply(
    lambda row: tuple(sorted((row["src"], row["dst"]))),
    axis=1,
)
assert pairs.is_unique
```

For rook adjacency, verify that every accepted edge exceeds the configured length threshold:

```python
assert (rook_edges["shared_boundary_length"] > 0).all()
```

### Hand-check known cases

Create or identify examples of:

1. polygons sharing a segment — expected queen and rook neighbors;
2. polygons meeting only at a corner — expected queen, not rook;
3. polygons separated by a gap — not contiguous neighbors;
4. overlapping polygons — expected in the overlap report and, by default, excluded from edges;
5. an isolated polygon — absent from the edge table but present in the original feature set.

Compare algorithm output with these known cases before processing a large dataset.

### Count and inspect

- Compare edge counts for queen and rook: under the same overlap policy and thresholds, rook edges should be a subset of queen edges.
- Inspect unusually high-degree polygons, unexpected isolated polygons, and unexpectedly large overlap areas.
- Map edges or highlight candidate pairs in GIS software. Visual inspection is especially helpful for slivers, precision issues, and complex multipart geometries.
- If results change after reprojection, geometry repair, snapping, or tolerance changes, identify which pairs changed and document why.

## Reporting checklist

Record at least:

- source dataset and feature identifier;
- CRS and measurement units;
- adjacency rule and overlap policy;
- any length, area, distance, or precision tolerances;
- geometry validation, repair, snapping, or filtering performed;
- number of input polygons, adjacency edges, isolated polygons, and overlap pairs;
- software versions when results must be reproducible.