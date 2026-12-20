"""Small, dependency-free audit helper for point-polygon match pairs."""

def summarize_match_pairs(point_ids, polygon_ids, pairs):
    """Audit a sjoin pair list as ``(point_id, polygon_id)`` values.

    ``polygon_id=None`` represents an unmatched point from a left join. Duplicate
    identical pairs are reported and counted once; unknown/null IDs are rejected.
    Input ID order is preserved in output.
    """
    point_ids = list(point_ids)
    polygon_ids = list(polygon_ids)
    if any(x is None for x in point_ids + polygon_ids):
        raise ValueError("Input IDs must be non-null")
    if len(set(point_ids)) != len(point_ids) or len(set(polygon_ids)) != len(polygon_ids):
        raise ValueError("Point and polygon IDs must each be unique")
    point_set, polygon_set = set(point_ids), set(polygon_ids)
    counts_by_point = {x: set() for x in point_ids}
    counts_by_polygon = {x: set() for x in polygon_ids}
    seen = set()
    duplicate_pair_count = 0
    for pair in pairs:
        if len(pair) != 2:
            raise ValueError("Each pair must contain point_id and polygon_id")
        pid, gid = pair
        if pid not in point_set:
            raise ValueError(f"Unknown point ID: {pid!r}")
        if gid is None:
            continue
        if gid not in polygon_set:
            raise ValueError(f"Unknown polygon ID: {gid!r}")
        key = (pid, gid)
        if key in seen:
            duplicate_pair_count += 1
            continue
        seen.add(key)
        counts_by_point[pid].add(gid)
        counts_by_polygon[gid].add(pid)
    per_point = [{"point_id": pid, "match_count": len(counts_by_point[pid])}
                 for pid in point_ids]
    per_polygon = [{"polygon_id": gid, "n_points": len(counts_by_polygon[gid])}
                   for gid in polygon_ids]
    return {
        "per_point": per_point,
        "zero_match_point_ids": [pid for pid in point_ids if not counts_by_point[pid]],
        "multiple_match_point_ids": [pid for pid in point_ids if len(counts_by_point[pid]) > 1],
        "per_polygon": per_polygon,
        "unique_match_pair_count": len(seen),
        "duplicate_pair_count": duplicate_pair_count,
    }
