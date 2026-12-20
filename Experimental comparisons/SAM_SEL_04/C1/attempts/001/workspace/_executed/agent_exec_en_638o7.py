import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Find high-poverty Centre County tracts and their contiguity components.

Inputs: tracts_pa.gpkg and acs_pa.csv in AGENT_DATA_DIR.
Outputs: results.csv and decision_note.md in AGENT_WORKSPACE.
Queen = boundary contact including point-only contacts; rook = shared boundary
length > 0. Positive-area overlaps are diagnosed and excluded from adjacency.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": str})
# County FIPS 027 is Centre County; filter both sources and join on full GEOID.
tracts = tracts.loc[tracts["STATEFP"].astype(str).str.zfill(2).eq("42") &
                    tracts["COUNTYFP"].astype(str).str.zfill(3).eq("027")].copy()
acs = acs.loc[acs["GEOID"].str.startswith("42027")].copy()
if tracts["GEOID"].duplicated().any() or acs["GEOID"].duplicated().any():
    raise ValueError("GEOID must be unique in each input")
df = tracts.merge(acs, on="GEOID", how="inner", validate="one_to_one", suffixes=("_geom", "_acs"))
if len(df) != len(tracts) or len(df) != len(acs):
    raise ValueError("Tract/ACS GEOID coverage mismatch")
if df.geometry.isna().any() or df.geometry.is_empty.any() or not df.geometry.is_valid.all():
    raise ValueError("Null, empty, or invalid tract geometry")
if not set(df.geom_type).issubset({"Polygon", "MultiPolygon"}):
    raise ValueError("Expected polygon geometries")

# Tract rate is below_poverty / poverty_universe, not below_poverty / total population.
df["poverty_rate"] = df["below_poverty_est"] / df["poverty_universe_est"].where(df["poverty_universe_est"] > 0)
median = float(df["poverty_rate"].median())  # skip the one zero-universe tract
high = df["poverty_rate"].notna() & df["poverty_rate"].ge(median)

# Use a local metric CRS for shared-boundary lengths and overlap areas.
work = df.loc[high, ["GEOID", "geometry"]].to_crs("EPSG:26918").reset_index(drop=True)
if not work.crs.is_projected:
    raise ValueError("Projected CRS required")
# Candidate pairs from spatial index; test exact boundaries and overlap area.
cand = gpd.sjoin(work[["geometry"]], work[["geometry"]], how="inner", predicate="intersects")
cand = cand.loc[cand.index < cand["index_right"], :]
queen_edges, rook_edges, overlaps = [], [], []
for i, j in cand[["index_right"]].itertuples():
    a, b = work.geometry.iloc[int(i)], work.geometry.iloc[int(j)]
    overlap = a.intersection(b).area
    if overlap > 0:
        overlaps.append((str(work.GEOID.iloc[int(i)]), str(work.GEOID.iloc[int(j)]), overlap))
        continue
    contact = a.boundary.intersection(b.boundary)
    if not contact.is_empty:
        pair = (int(i), int(j))
        queen_edges.append(pair)
        if contact.length > 0:
            rook_edges.append(pair)

# Components include every above-median tract, including isolated nodes.
def components(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b); adj[b].add(a)
    unseen = set(range(n)); groups = []
    while unseen:
        start = min(unseen, key=lambda k: str(work.GEOID.iloc[k]))
        stack, group = [start], []
        unseen.remove(start)
        while stack:
            v = stack.pop(); group.append(v)
            for u in sorted(adj[v], reverse=True):
                if u in unseen:
                    unseen.remove(u); stack.append(u)
        groups.append(sorted(group, key=lambda k: str(work.GEOID.iloc[k])))
    groups.sort(key=lambda group: str(work.GEOID.iloc[group[0]]))
    labels, sizes, degrees = {}, {}, {}
    for num, group in enumerate(groups, 1):
        gid = f"G{num:02d}"
        for v in group:
            labels[str(work.GEOID.iloc[v])] = gid
            sizes[str(work.GEOID.iloc[v])] = len(group)
    for v, neighbors in enumerate(adj):
        degrees[str(work.GEOID.iloc[v])] = len(neighbors)
    return labels, sizes, degrees, groups

q_label, q_size, q_degree, q_groups = components(len(work), queen_edges)
r_label, r_size, r_degree, r_groups = components(len(work), rook_edges)
if not set(rook_edges).issubset(set(queen_edges)):
    raise AssertionError("Rook edges must be a subset of queen edges")

out = df[["GEOID", "NAME_acs", "poverty_universe_est", "below_poverty_est", "poverty_rate"]].copy()
out["county_tract_median_rate"] = median
out["at_or_above_median"] = high.to_numpy()
out["queen_group"] = out.GEOID.map(q_label)
out["queen_group_size"] = out.GEOID.map(q_size).astype("Int64")
out["queen_degree_within_high"] = out.GEOID.map(q_degree).astype("Int64")
out["rook_group"] = out.GEOID.map(r_label)
out["rook_group_size"] = out.GEOID.map(r_size).astype("Int64")
out["rook_degree_within_high"] = out.GEOID.map(r_degree).astype("Int64")
out = out.sort_values("GEOID")
out.to_csv(OUT / "results.csv", index=False, float_format="%.8f")

# Human-readable group memberships to make component comparison auditable.
def describe(groups, prefix):
    return [f"{prefix}{i:02d} (n={len(g)}): " + ", ".join(str(work.GEOID.iloc[k]) for k in g)
            for i, g in enumerate(groups, 1)]
q_lines, r_lines = describe(q_groups, "Q"), describe(r_groups, "R")

note = f"""# Centre County high-poverty tract connectivity

## Decision and method

A tract is selected when its ACS estimated population below poverty divided by its poverty-universe estimate is at or above the **unweighted median of tract rates**. The median is **{median:.4%}** ({df.poverty_rate.notna().sum()} tracts with a defined rate); the zero-universe tract has no calculable rate and is excluded from the median and selection. This yields **{int(high.sum())} selected tracts** out of {len(df)}.

Geometries were checked for null/empty/invalid shapes and reprojected from {df.crs} to EPSG:26918 (metres) for topology diagnostics. No geometry repair or snapping was applied. Positive-area overlaps were excluded from adjacency and are separately counted. Rook adjacency requires shared boundary length greater than zero; queen adjacency accepts any boundary-boundary contact, including a point. Connected components include isolated selected tracts. Group labels are deterministic, ordered by minimum GEOID. Results.csv contains all Centre County tracts; group fields are blank for unselected tracts.

## Comparison

- **Shared-edge (rook): {len(r_groups)} groups**, sizes: {', '.join(map(str, sorted(map(len, r_groups), reverse=True)))}.
- **Corner-inclusive (queen): {len(q_groups)} groups**, sizes: {', '.join(map(str, sorted(map(len, q_groups), reverse=True)))}.
- High-tract adjacency edges: {len(rook_edges)} rook; {len(queen_edges)} queen. Positive-area candidate overlaps excluded: {len(overlaps)}.

Rook groups:
""" + "\n".join("- " + x for x in r_lines) + "\n\nQueen groups:\n" + "\n".join("- " + x for x in q_lines) + "\n\n## Interpretation\n\nQueen groups can only combine rook-connected components through point contacts; these are topological connections, not shared-border connections. Rates are ACS estimates and the median is tract-unweighted, so each tract contributes equally regardless of population or estimate uncertainty. Exact coordinate contact is used; near-misses are not treated as neighbors.\n"
if len(note.split()) > 400:
    raise ValueError(f"Decision note exceeds 400 words ({len(note.split())})")
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"wrote {OUT / 'results.csv'} and decision_note.md; median={median:.8f}; selected={int(high.sum())}; groups rook={len(r_groups)} queen={len(q_groups)}; edges={len(rook_edges)}/{len(queen_edges)}; overlaps={len(overlaps)}; note words={len(note.split())}")
'''
open(w+'/analysis.py','w').write(script)
print('script bytes',len(script))