#!/usr/bin/env python3
"""Find connected components of Centre County tracts at/above county tract-median poverty.

Inputs (read-only): acs_pa.csv and tracts_pa.gpkg in AGENT_DATA_DIR.
Outputs: results.csv and decision_note.md in AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)


def normalize_geoid(s):
    # CSV may infer Census GEOID as an integer; preserve its 11-digit identifier.
    return s.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(11)


def components(ids, adj):
    unseen = set(ids)
    groups = []
    while unseen:
        root = min(unseen)
        unseen.remove(root)
        stack, group = [root], {root}
        while stack:
            u = stack.pop()
            for v in adj[u] & unseen:
                unseen.remove(v)
                group.add(v)
                stack.append(v)
        groups.append(sorted(group))
    return sorted(groups, key=lambda g: g[0])


def main():
    acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str})
    acs["GEOID"] = normalize_geoid(acs["GEOID"])
    tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
    tracts["GEOID"] = normalize_geoid(tracts["GEOID"])
    centre = tracts.loc[
        tracts["STATEFP"].astype(str).str.zfill(2).eq("42")
        & tracts["COUNTYFP"].astype(str).str.zfill(3).eq("027")
    ].merge(acs, on="GEOID", how="left", validate="one_to_one", suffixes=("_geo", ""))
    if len(centre) != 41 or centre["poverty_universe_est"].isna().any():
        raise ValueError("Expected complete ACS estimates for all 41 Centre County tracts")
    if (centre["poverty_universe_est"] < 0).any() or not centre.geometry.is_valid.all():
        raise ValueError("Invalid poverty denominator or invalid tract geometry")

    # A zero poverty universe has no defined rate and is omitted from the median
    # and connectivity analysis rather than being assigned an artificial zero.
    centre["poverty_rate"] = centre["below_poverty_est"].div(
        centre["poverty_universe_est"].where(centre["poverty_universe_est"] > 0)
    )
    valid = centre["poverty_rate"].notna()
    median = float(centre.loc[valid, "poverty_rate"].median())  # unweighted median
    selected = centre.loc[centre["poverty_rate"].ge(median)].copy().sort_values("GEOID")
    ids = selected["GEOID"].tolist()
    by_id = selected.set_index("GEOID")

    # Project solely to measure common-boundary length in metres. Topology is tested
    # on the source polygon boundaries; point-only contact is not an edge.
    projected = selected.set_index("GEOID").to_crs("EPSG:26918")
    geom = selected.set_index("GEOID").geometry
    edge_adj = {i: set() for i in ids}
    corner_adj = {i: set() for i in ids}
    for pos, a in enumerate(ids):
        for b in ids[pos + 1:]:
            ga, gb = geom[a], geom[b]
            if ga.boundary.intersects(gb.boundary):
                corner_adj[a].add(b); corner_adj[b].add(a)
                common_m = projected.loc[a].geometry.boundary.intersection(
                    projected.loc[b].geometry.boundary
                ).length
                if common_m > 1e-6:
                    edge_adj[a].add(b); edge_adj[b].add(a)

    rows = []
    rules = [("shared_edge", edge_adj), ("corner_inclusive", corner_adj)]
    memberships = {}
    for rule, adj in rules:
        groups = components(ids, adj)
        memberships[rule] = groups
        for n, group in enumerate(groups, 1):
            dat = by_id.loc[group]
            total_u = float(dat["poverty_universe_est"].sum())
            total_b = float(dat["below_poverty_est"].sum())
            rows.append({
                "adjacency": rule,
                "component_id": f"{rule}_{n:02d}",
                "tract_count": len(group),
                "tract_geoids": ";".join(group),
                "tract_median_poverty_rate": median,
                "min_tract_poverty_rate": float(dat["poverty_rate"].min()),
                "max_tract_poverty_rate": float(dat["poverty_rate"].max()),
                "mean_tract_poverty_rate": float(dat["poverty_rate"].mean()),
                "combined_below_poverty_est": total_b,
                "combined_poverty_universe_est": total_u,
                "combined_poverty_rate": total_b / total_u,
            })
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "results.csv", index=False, float_format="%.8f")

    edge_sizes = sorted((len(g) for g in memberships["shared_edge"]), reverse=True)
    corner_sizes = sorted((len(g) for g in memberships["corner_inclusive"]), reverse=True)
    # Explicit counts for relation added by corner-only contact.
    corner_only = sum(
        1 for a in ids for b in corner_adj[a] if a < b and b not in edge_adj[a]
    )
    note = f"""# Centre County tract poverty clusters

## Decision and method

The tract-level poverty rate is `below_poverty_est / poverty_universe_est`. The threshold is the **unweighted median across tracts with a defined rate** ({median:.4%}; {int(valid.sum())} of 41 tracts). The one tract with a zero poverty universe has an undefined rate and is omitted rather than treated as zero. A tract qualifies when its rate is greater than or equal to the median. This yields {len(ids)} qualifying tracts. Connected components are computed only among qualifying tracts.

`shared_edge` adjacency requires a positive-length common polygon boundary (measured after projection to EPSG:26918; numerical tolerance 1e-6 m). `corner_inclusive` adjacency accepts any common boundary contact, including a point. Components and their member 11-digit GEOIDs are listed in `results.csv`. Group poverty rates there are pooled estimates (sum below poverty / sum poverty universe), distinct from the mean tract rate.

## Comparison

- Shared-edge: {len(edge_sizes)} groups; component sizes (largest first): {', '.join(map(str, edge_sizes))}.
- Corner-inclusive: {len(corner_sizes)} groups; component sizes (largest first): {', '.join(map(str, corner_sizes))}.
- Qualifying tract pairs connected by a corner but not a shared edge: {corner_only}.

Corner-inclusive adjacency can only merge shared-edge components, not split them. Results depend on the supplied tract geometries and ACS estimates; no uncertainty intervals or spatial weighting are applied to the median.
"""
    (OUT / "decision_note.md").write_text(note, encoding="utf-8")
    print(f"threshold={median:.8f}; qualifying={len(ids)}; edge_groups={len(edge_sizes)} {edge_sizes}; corner_groups={len(corner_sizes)} {corner_sizes}; corner_only_pairs={corner_only}")

if __name__ == "__main__":
    main()
