import os, pathlib, json, textwrap
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(exist_ok=True,parents=True)
code=r'''#!/usr/bin/env python3
"""Identify Queen-contiguous Centre County tracts in the upper poverty-rate quartile.

Inputs are read-only files in AGENT_DATA_DIR. Outputs are written beside this script.
Poverty rate = estimated below-poverty count / estimated poverty-universe count.
The 75th percentile uses linear interpolation over valid tract rates; zero-denominator
tracts are undefined and excluded. Contiguity is Queen (edge or vertex touch).
"""
from __future__ import annotations
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from libpysal.weights import Queen, Rook

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
CSV = DATA / "acs_pa.csv"
GPKG = DATA / "tracts_pa.gpkg"


def geoid11(values):
    return pd.Series(values).astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(11)


def components(eligible_positions, neighbors, geoids):
    """Connected components of induced graph, returned in deterministic order."""
    remaining = set(eligible_positions)
    groups = []
    while remaining:
        start = min(remaining, key=lambda i: geoids[i])
        stack, found = [start], set()
        while stack:
            i = stack.pop()
            if i in found:
                continue
            found.add(i)
            stack.extend(j for j in neighbors[i] if j in remaining and j not in found)
        remaining -= found
        groups.append(sorted(found, key=lambda i: geoids[i]))
    return sorted(groups, key=lambda comp: geoids[comp[0]])


def main():
    acs = pd.read_csv(CSV)
    acs["GEOID"] = geoid11(acs["GEOID"]).to_numpy()
    acs = acs[(acs["state"] == 42) & (acs["county"] == 27)].copy()
    if acs.GEOID.duplicated().any():
        raise ValueError("Duplicate Centre County GEOID in ACS input")
    for col in ["total_population_est", "poverty_universe_est", "below_poverty_est"]:
        acs[col] = pd.to_numeric(acs[col], errors="coerce")
    acs["poverty_rate"] = acs["below_poverty_est"] / acs["poverty_universe_est"].where(acs["poverty_universe_est"] > 0)
    valid = acs["poverty_rate"].notna() & np.isfinite(acs["poverty_rate"])
    if not valid.any():
        raise ValueError("No Centre County tracts with valid poverty rates")
    cutoff = float(acs.loc[valid, "poverty_rate"].quantile(.75, interpolation="linear"))
    acs["at_or_above_p75"] = valid & (acs["poverty_rate"] >= cutoff)

    tracts = gpd.read_file(GPKG)
    tracts["GEOID"] = geoid11(tracts["GEOID"]).to_numpy()
    county = tracts[(tracts["STATEFP"].astype(str).str.zfill(2) == "42") &
                    (tracts["COUNTYFP"].astype(str).str.zfill(3) == "027")].copy()
    if county.GEOID.duplicated().any() or acs.GEOID.duplicated().any():
        raise ValueError("Duplicate tract IDs")
    if set(acs.GEOID) != set(county.GEOID):
        raise ValueError(f"ACS/geometry GEOID mismatch: ACS-only={set(acs.GEOID)-set(county.GEOID)}, geometry-only={set(county.GEOID)-set(acs.GEOID)}")
    if county.crs is None or county.geometry.isna().any() or county.geometry.is_empty.any() or (~county.geometry.is_valid).any():
        raise ValueError("Missing CRS or unusable tract geometry")
    # Stable order makes weights, records, and IDs align explicitly.
    acs = acs.sort_values("GEOID").reset_index(drop=True)
    county = county.set_index("GEOID").loc[acs.GEOID].reset_index()
    if not np.array_equal(acs.GEOID.to_numpy(), county.GEOID.to_numpy()):
        raise AssertionError("ACS and geometry order mismatch")

    queen = Queen.from_dataframe(county, use_index=False)
    selected = np.flatnonzero(acs.at_or_above_p75.to_numpy())
    groups = components(selected, queen.neighbors, acs.GEOID.tolist())
    group_id = {}
    for k, group in enumerate(groups, start=1):
        for pos in group:
            group_id[pos] = f"G{k:02d}"
    acs["group_id"] = [group_id.get(i, "") for i in range(len(acs))]
    group_population = {gid: float(acs.loc[acs.group_id == gid, "total_population_est"].sum())
                        for gid in sorted(set(group_id.values()))}
    priority = max(group_population, key=lambda gid: (group_population[gid], gid)) if group_population else ""
    acs["covered_population_est"] = acs.group_id.map(group_population).fillna(0)
    acs["recommended_for_field_review"] = (acs.group_id == priority) & (acs.group_id != "")
    acs["p75_cutoff_rate"] = cutoff
    acs["p75_valid_tract_count"] = int(valid.sum())
    acs["analysis_contiguity"] = "Queen (shared edge or vertex)"
    acs["priority_group_id"] = priority

    # Sensitivity check: compare induced Queen and Rook components.
    rook = Rook.from_dataframe(county, use_index=False)
    rook_groups = components(selected, rook.neighbors, acs.GEOID.tolist())
    queen_sets = {frozenset(acs.GEOID.iloc[c]) for c in groups}
    rook_sets = {frozenset(acs.GEOID.iloc[c]) for c in rook_groups}
    if queen_sets != rook_sets:
        print("WARNING: Rook and Queen grouping differ")
    else:
        print("Sensitivity: Rook and Queen produce identical qualifying components")

    cols = ["GEOID", "NAME", "total_population_est", "poverty_universe_est", "below_poverty_est",
            "poverty_rate", "p75_cutoff_rate", "p75_valid_tract_count", "at_or_above_p75",
            "group_id", "covered_population_est", "recommended_for_field_review",
            "priority_group_id", "analysis_contiguity"]
    result = acs[cols].copy()
    result.to_csv(OUT / "results.csv", index=False, float_format="%.8f")
    print(f"Centre County tracts={len(acs)}; valid rates={valid.sum()}; cutoff={cutoff:.8f}; qualifying={len(selected)}")
    print("Groups:", "; ".join(f"{gid} n={int((acs.group_id==gid).sum())}, covered_population={pop:.0f}" for gid,pop in group_population.items()))
    print("Priority:", priority)
    print("Results:", OUT / "results.csv")

if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(code)
print(w/'analysis.py')