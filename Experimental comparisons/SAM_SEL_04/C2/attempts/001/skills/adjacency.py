"""Shapely 2 polygon adjacency helper; see SKILL.md for assumptions."""
from math import isfinite
from numbers import Real

import shapely
from shapely import STRtree


def polygon_adjacency(ids, geometries, mode="edge", min_shared_length=0.0):
    """Return canonical undirected adjacency pairs.

    Parameters
    ----------
    ids : sequence
        Unique, non-null IDs parallel to geometries.
    geometries : sequence of Polygon or MultiPolygon
        Valid and non-empty; coordinates are planar. None is not accepted.
    mode : {"touches", "edge"}
        ``touches`` includes vertex-only contacts. ``edge`` requires positive
        shared-boundary length at least ``min_shared_length``.
    min_shared_length : nonnegative float
        Coordinate units. Used only in edge mode; zero means strictly positive.

    Returns
    -------
    list
        Touch mode: ``[(id_a, id_b), ...]``. Edge mode:
        ``[(id_a, id_b, shared_length), ...]``. Pair orientation follows input
        order, and output ordering is deterministic for a fixed input order.
    """
    ids = list(ids)
    geometries = list(geometries)
    if len(ids) != len(geometries):
        raise ValueError("ids and geometries must have equal length")
    if mode not in {"touches", "edge"}:
        raise ValueError("mode must be 'touches' or 'edge'")
    if not isinstance(min_shared_length, Real) or not isfinite(float(min_shared_length)) or min_shared_length < 0:
        raise ValueError("min_shared_length must be a finite nonnegative number")
    try:
        unique_ids = len(set(ids)) == len(ids)
    except TypeError as exc:
        raise ValueError("IDs must be hashable and unique") from exc
    if not unique_ids or any(x is None for x in ids):
        raise ValueError("IDs must be non-null and unique")
    for i, geom in enumerate(geometries):
        if geom is None or geom.is_empty or not shapely.is_valid(geom):
            raise ValueError(f"geometry at position {i} is missing, empty, or invalid")
        if geom.geom_type not in {"Polygon", "MultiPolygon"}:
            raise ValueError(f"geometry at position {i} is not Polygon/MultiPolygon")

    if len(geometries) < 2:
        return []
    tree = STRtree(geometries)
    pairs = tree.query(geometries, predicate="touches")
    # Array query returns a (2, n) array: query-geometry index, tree index.
    results = []
    for i, j in zip(pairs[0].tolist(), pairs[1].tolist()):
        if i >= j:
            continue
        if mode == "touches":
            results.append((ids[i], ids[j]))
        else:
            length = geometries[i].boundary.intersection(geometries[j].boundary).length
            if length > 0 and length >= min_shared_length:
                results.append((ids[i], ids[j], float(length)))
    return results
