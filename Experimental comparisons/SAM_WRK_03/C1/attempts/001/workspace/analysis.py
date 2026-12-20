#!/usr/bin/env python3
"""Identify connected high-poverty-rate Centre County tracts.

Inputs: acs_pa.csv and tracts_pa.gpkg (layer `tracts`) in --data-dir.
Outputs: results.csv and decision_note.md in --output-dir.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

STATE_FIPS = 42
COUNTY_FIPS = 27  # Centre County, Pennsylvania
COUNTY_GEOID_PREFIX = "42027"
LOCAL_PROJECTED_CRS = "EPSG:32618"  # UTM zone 18N; metres, suitable for Centre County
SHARED_EDGE_MIN_METRES = 0.01  # Excludes point-only contact and numerical slivers


def normalize_geoid(values: pd.Series) -> pd.Series:
    """Normalize integer or zero-padded Census GEOIDs to 11-character strings."""
    numeric = pd.to_numeric(values, errors="raise")
    if not np.isfinite(numeric).all() or not np.equal(numeric, np.floor(numeric)).all():
        raise ValueError("GEOID values must be finite integers")
    return numeric.astype("int64").astype(str).str.zfill(11)


def connected_components(geoms):
    """Rook-contiguity components: adjacent polygons share a line segment."""
    n = len(geoms)
    neighbors = [set() for _ in range(n)]
    boundaries = [geom.boundary for geom in geoms]
    for i in range(n):
        for j in range(i + 1, n):
            shared_length = boundaries[i].intersection(boundaries[j]).length
            if shared_length > SHARED_EDGE_MIN_METRES:
                neighbors[i].add(j)
                neighbors[j].add(i)
    seen, components = set(), []
    for start in range(n):
        if start in seen:
            continue
        stack, component = [start], []
        seen.add(start)
        while stack:
            current = stack.pop()
            component.append(current)
            for neighbor in neighbors[current]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        components.append(component)
    return components


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path,
                        default=Path(os.environ.get("AGENT_DATA_DIR", "Data")))
    parser.add_argument("--output-dir", type=Path,
                        default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    args = parser.parse_args()
    csv_path = args.data_dir / "acs_pa.csv"
    gpkg_path = args.data_dir / "tracts_pa.gpkg"
    args.output_dir.mkdir(parents=True, exist_ok=True)

    attrs = pd.read_csv(csv_path)
    required = {"GEOID", "NAME", "state", "county", "total_population_est",
                "poverty_universe_est", "below_poverty_est"}
    missing = required.difference(attrs.columns)
    if missing:
        raise ValueError(f"ACS input missing required columns: {sorted(missing)}")
    attrs["GEOID"] = normalize_geoid(attrs["GEOID"])
    county = attrs.loc[(attrs["state"] == STATE_FIPS) &
                       (attrs["county"] == COUNTY_FIPS)].copy()
    if county.empty or county["GEOID"].duplicated().any():
        raise ValueError("Centre County attribute rows are empty or GEOIDs are duplicated")
    numeric_cols = ["total_population_est", "poverty_universe_est", "below_poverty_est"]
    for col in numeric_cols:
        county[col] = pd.to_numeric(county[col], errors="coerce")
    if not np.isfinite(county[numeric_cols].to_numpy(dtype=float)).all():
        raise ValueError("Population/poverty estimates contain missing or non-finite values")
    if (county[numeric_cols] < 0).any().any():
        raise ValueError("Population/poverty estimates contain negative values")
    county["rate_available"] = county["poverty_universe_est"] > 0
    county["estimated_poverty_rate"] = np.nan
    county.loc[county["rate_available"], "estimated_poverty_rate"] = (
        county.loc[county["rate_available"], "below_poverty_est"] /
        county.loc[county["rate_available"], "poverty_universe_est"])
    if (county.loc[county["rate_available"], "estimated_poverty_rate"] > 1).any():
        raise ValueError("Below-poverty estimate exceeds poverty universe")

    # A zero denominator gives an undefined rate, so omit it from percentile calculation.
    valid_rates = county.loc[county["rate_available"], "estimated_poverty_rate"]
    if valid_rates.empty:
        raise ValueError("No Centre County tracts have a positive poverty universe")
    # Standard pandas linear-interpolated 75th percentile over calculable rates.
    cutoff = float(valid_rates.quantile(0.75, interpolation="linear"))
    county["qualifies"] = county["rate_available"] & (county["estimated_poverty_rate"] >= cutoff)

    shapes = gpd.read_file(gpkg_path, layer="tracts")
    if shapes.crs is None:
        raise ValueError("Tract geometries have no CRS")
    shapes["GEOID"] = shapes["GEOID"].astype(str).str.zfill(11)
    shapes = shapes.loc[shapes["GEOID"].str.startswith(COUNTY_GEOID_PREFIX)].copy()
    if shapes["GEOID"].duplicated().any():
        raise ValueError("Centre County tract geometries contain duplicate GEOIDs")
    if set(county["GEOID"]) != set(shapes["GEOID"]):
        raise ValueError("Attribute and geometry GEOID sets do not match exactly")
    if shapes.geometry.is_empty.any() or (~shapes.geometry.is_valid).any():
        raise ValueError("Centre County contains empty or invalid tract geometries")

    # Stable order is used throughout to keep identifiers and geometry aligned.
    county = county.sort_values("GEOID").reset_index(drop=True)
    geometry_by_id = shapes.set_index("GEOID").geometry
    county_gdf = gpd.GeoDataFrame(
        county.copy(), geometry=county["GEOID"].map(geometry_by_id), crs=shapes.crs)
    selected = county_gdf.loc[county_gdf["qualifies"]].copy()
    projected = selected.to_crs(LOCAL_PROJECTED_CRS).reset_index(drop=True)
    components = connected_components(list(projected.geometry))
    components.sort(key=lambda comp: min(projected.loc[comp, "GEOID"]))

    # Component identifiers are deterministic in order of their smallest GEOID.
    records = county.copy()
    records["poverty_rate_75th_percentile_cutoff"] = cutoff
    records["contiguous_group_id"] = ""
    records["group_tract_count"] = pd.Series(pd.NA, index=records.index, dtype="Int64")
    records["group_population_est"] = np.nan
    records["recommended_group"] = False
    group_populations = {}
    for number, component in enumerate(components, start=1):
        member_ids = projected.loc[component, "GEOID"].tolist()
        group_id = f"G{number:02d}"
        mask = records["GEOID"].isin(member_ids)
        group_population = float(records.loc[mask, "total_population_est"].sum())
        records.loc[mask, "contiguous_group_id"] = group_id
        records.loc[mask, "group_tract_count"] = len(member_ids)
        records.loc[mask, "group_population_est"] = group_population
        group_populations[group_id] = group_population
    if group_populations:
        # Deterministic tie-break: first (smallest-GEOID) group wins equal populations.
        recommended = max(group_populations, key=lambda g: (group_populations[g], -int(g[1:])))
        records.loc[records["contiguous_group_id"] == recommended, "recommended_group"] = True
    else:
        recommended = None

    columns = ["GEOID", "NAME", "total_population_est", "poverty_universe_est",
               "below_poverty_est", "rate_available", "estimated_poverty_rate",
               "poverty_rate_75th_percentile_cutoff", "qualifies",
               "contiguous_group_id", "group_tract_count", "group_population_est",
               "recommended_group"]
    records[columns].to_csv(args.output_dir / "results.csv", index=False,
                            float_format="%.8f")

    if recommended is None:
        recommendation_text = "No qualifying tracts/groups were found; no group is recommended."
    else:
        mem = records.loc[records["contiguous_group_id"] == recommended]
        members = ", ".join(mem["GEOID"].tolist())
        population = int(round(group_populations[recommended]))
        recommendation_text = (f"Recommend **{recommended}** for field review: it covers an "
            f"estimated total population of **{population:,}** across {len(mem)} tracts "
            f"(GEOIDs: {members}).")
    note = f"""# Centre County tract poverty clusters — field-review recommendation

## Finding

The tract-level estimated poverty rate is `below_poverty_est / poverty_universe_est`. Among {int(county['rate_available'].sum())} Centre County tracts with a positive poverty universe (out of {len(county)} total), the 75th-percentile cutoff is **{cutoff:.4%}** (pandas linear-interpolated quantile); tracts at or above the cutoff qualify. This yields **{int(county['qualifies'].sum())} qualifying tracts** in **{len(components)} contiguous group(s)**.

{recommendation_text}

## Method and interpretation

Centre County was selected using Pennsylvania state/county FIPS 42/027, and tract attributes were matched to `tracts_pa.gpkg` by 11-digit GEOID. Contiguity means sharing a boundary segment longer than 1 cm (rook adjacency); point-only contacts do not connect groups. Length was evaluated after projecting to UTM zone 18N (EPSG:32618, metres). Group coverage is the sum of `total_population_est` for member tracts, not the sum of the poverty universe. `results.csv` includes all county tracts; nonqualifying tracts have no group ID. A tract with a zero poverty-universe estimate has an undefined rate and is excluded from the percentile and qualification. The recommended group is the qualifying component with the greatest estimated total population; ties resolve to the component with the smallest GEOID.

These are estimates and tract-level screening results, not evidence of individual poverty or a causal explanation. Field review should verify current conditions and access. The input files do not identify the estimate vintage or uncertainty, and no uncertainty intervals were available for ranking.
"""
    (args.output_dir / "decision_note.md").write_text(note, encoding="utf-8")
    print(f"Wrote results.csv ({len(records)} tracts), decision_note.md; "
          f"cutoff={cutoff:.8f}, qualifying={int(county['qualifies'].sum())}, "
          f"groups={len(components)}, recommendation={recommended}")

if __name__ == "__main__":
    main()
