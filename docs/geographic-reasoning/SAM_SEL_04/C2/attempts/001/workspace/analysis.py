#!/usr/bin/env python3
"""Centre County high-poverty tract components under edge/Queen adjacency.
Inputs: acs_pa.csv and tracts_pa.gpkg in AGENT_DATA_DIR.
Outputs: results.csv in AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from shapely.strtree import STRtree

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_GEOID = "42027"


def components(ids, edges):
    """Connected components over IDs, including isolates; stable component labels."""
    parent = {x: x for x in ids}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            # Deterministic roots, although final labels are computed separately.
            if ra > rb: ra, rb = rb, ra
            parent[rb] = ra
    for a, b in edges:
        union(a, b)
    groups = {}
    for x in ids:
        groups.setdefault(find(x), []).append(x)
    return {x: sorted(members)[0] for members in groups.values() for x in members}, groups


def main():
    acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str, "state": str, "county": str})
    acs = acs[(acs["state"] == "42") & (acs["county"] == "027")].copy()
    for col in ["poverty_universe_est", "below_poverty_est"]:
        acs[col] = pd.to_numeric(acs[col], errors="coerce")
    if acs.GEOID.isna().any() or acs.GEOID.duplicated().any():
        raise ValueError("ACS Centre County GEOIDs must be present and unique")
    acs["poverty_rate"] = acs["below_poverty_est"] / acs["poverty_universe_est"].where(acs["poverty_universe_est"] > 0)
    # Missing/undefined rates do not contribute to the tract-level median or eligibility.
    rate_rows = acs.loc[acs.poverty_rate.notna()].copy()
    median = float(rate_rows.poverty_rate.median())
    eligible = rate_rows.loc[rate_rows.poverty_rate >= median].copy()

    all_geo = gpd.read_file(DATA / "tracts_pa.gpkg")
    geo = all_geo[(all_geo.STATEFP == "42") & (all_geo.COUNTYFP == "027")].copy()
    if geo.GEOID.isna().any() or geo.GEOID.duplicated().any():
        raise ValueError("Centre County geometry GEOIDs must be present and unique")
    if geo.crs is None or geo.geometry.isna().any() or geo.geometry.is_empty.any() or (~geo.geometry.is_valid).any():
        raise ValueError("CRS and nonempty valid geometries required; no automatic repair is applied")
    if set(geo.GEOID) != set(acs.GEOID):
        raise ValueError("ACS and geometry tract GEOID sets do not match")
    # Geometry operations are planar. For contact topology exact input coordinates are used;
    # boundary length is used only as a zero-vs-positive test, not a metric threshold.
    geo = geo.set_index("GEOID").loc[eligible.GEOID].reset_index()
    ids = geo.GEOID.tolist()
    geoms = geo.geometry.tolist()
    tree = STRtree(geoms)
    ij = tree.query(geoms, predicate="touches")
    touch_edges = {(ids[int(i)], ids[int(j)]) for i, j in zip(ij[0], ij[1]) if i < j}
    edge_edges = set()
    for a, b in touch_edges:
        i, j = ids.index(a), ids.index(b)
        if geoms[i].boundary.intersection(geoms[j].boundary).length > 0:
            edge_edges.add((a, b))

    # Independent all-pairs reference on the selected subset; catches indexing/mapping omissions.
    ref_touch, ref_edge = set(), set()
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            if geoms[i].touches(geoms[j]):
                ref_touch.add((ids[i], ids[j]))
                if geoms[i].boundary.intersection(geoms[j].boundary).length > 0:
                    ref_edge.add((ids[i], ids[j]))
    assert touch_edges == ref_touch and edge_edges == ref_edge
    assert edge_edges <= touch_edges
    assert all(a != b for a, b in touch_edges | edge_edges)

    # Golden topology fixture: edge, vertex, overlap and gap.
    from shapely.geometry import box
    fixture = [box(0,0,1,1), box(1,0,2,1), box(2,1,3,2), box(.5,0,1.5,1), box(5,0,6,1)]
    fixture_touch = {(i,j) for i in range(5) for j in range(i+1,5) if fixture[i].touches(fixture[j])}
    fixture_edge = {(i,j) for i,j in fixture_touch if fixture[i].boundary.intersection(fixture[j].boundary).length > 0}
    assert fixture_touch == {(0,1),(1,2)} and fixture_edge == {(0,1)}

    rows = []
    for method, edge_set, prefix in [("shared_edge", edge_edges, "E"), ("corner_inclusive", touch_edges, "Q")]:
        label_by_id, groups = components(ids, edge_set)
        for row in eligible.itertuples(index=False):
            geoid = row.GEOID
            members = sorted(groups[label_by_id[geoid]])
            rows.append({
                "adjacency": method,
                "group_id": f"{prefix}-{members[0]}",
                "group_size": len(members),
                "tract_geoid": geoid,
                "tract_name": row.NAME,
                "poverty_universe_est": int(row.poverty_universe_est),
                "below_poverty_est": int(row.below_poverty_est),
                "poverty_rate": float(row.poverty_rate),
                "tract_rate_median_cutoff": median,
                "group_member_geoids": ";".join(members),
            })
    result = pd.DataFrame(rows).sort_values(["adjacency", "group_id", "tract_geoid"])
    result.to_csv(OUT / "results.csv", index=False, float_format="%.12f")
    print(f"tracts={len(acs)} valid_rates={len(rate_rows)} undefined_rates={len(acs)-len(rate_rows)} median={median:.10f} selected={len(eligible)}")
    for method, edge_set in [("shared_edge", edge_edges), ("corner_inclusive", touch_edges)]:
        labels, groups = components(ids, edge_set)
        sizes = sorted((len(m) for m in groups.values()), reverse=True)
        print(f"{method}: qualifying_edges={len(edge_set)} groups={len(groups)} sizes_desc={sizes}")
        for members in sorted((sorted(m) for m in groups.values()), key=lambda m:(-len(m),m[0])):
            print(method, len(members), ";".join(members))
    print("CRS", geo.crs, "shapely", shapely.__version__, "geopandas", gpd.__version__)

if __name__ == "__main__":
    main()
