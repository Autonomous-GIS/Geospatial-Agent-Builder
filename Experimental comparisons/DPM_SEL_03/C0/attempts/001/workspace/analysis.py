#!/usr/bin/env python3
"""Compare recorded-geography and mapped-intersection road selections for Centre County, PA.

Inputs are read-only files in AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = os.environ.get("AGENT_DATA_DIR", "input")
OUT = os.environ.get("AGENT_WORKSPACE", ".")
ROADS_PATH = os.path.join(DATA, "roads_pa.gpkg")
COUNTIES_PATH = os.path.join(DATA, "counties.geojson")
TARGET_GEOID = "42027"  # Centre County, Pennsylvania
LENGTH_CRS = "EPSG:26918"  # UTM zone 18N; lengths reported in km


def main():
    os.makedirs(OUT, exist_ok=True)
    roads = gpd.read_file(ROADS_PATH, layer="roads")
    counties = gpd.read_file(COUNTIES_PATH)
    if roads.crs is None or counties.crs is None:
        raise ValueError("Both inputs must have a defined CRS")
    target = counties.loc[counties["GEOID"].astype(str) == TARGET_GEOID]
    if len(target) != 1:
        raise ValueError(f"Expected one county with GEOID {TARGET_GEOID}, got {len(target)}")

    # Query the spatial index first; then perform exact intersection tests on candidates.
    county_geom = target.to_crs(roads.crs).geometry.union_all()
    candidates = np.asarray(roads.sindex.query(county_geom, predicate="intersects"), dtype=int)
    mapped = np.zeros(len(roads), dtype=bool)
    if len(candidates):
        mapped[candidates] = roads.geometry.iloc[candidates].intersects(county_geom).to_numpy()
    recorded = roads["county_geoid"].astype(str).eq(TARGET_GEOID).to_numpy()
    both = recorded & mapped
    code_only = recorded & ~mapped
    mapped_only = mapped & ~recorded

    # Compute full feature and county-clipped lengths for the union of selected records.
    union_idx = np.flatnonzero(recorded | mapped)
    selected = roads.iloc[union_idx].to_crs(LENGTH_CRS)
    county_projected = target.to_crs(LENGTH_CRS).geometry.union_all()
    full_km = selected.geometry.length.to_numpy() / 1000.0
    clipped_km = selected.geometry.intersection(county_projected).length.to_numpy() / 1000.0
    pos = {int(source_i): j for j, source_i in enumerate(union_idx)}

    columns = [
        "row_type", "method", "selected_feature_count", "shared_feature_count",
        "method_only_feature_count", "code_only_feature_count", "mapped_only_feature_count",
        "total_disagreement_feature_count", "full_feature_length_km",
        "county_clipped_length_km", "exact_duplicate_geometry_feature_count",
        "exact_duplicate_geometry_groups", "excess_exact_duplicate_records",
        "one_record_per_exact_geometry_clipped_length_km", "disagreement_type", "LINEARID", "FULLNAME",
        "RTTYP", "MTFCC", "recorded_county_geoid", "recorded_code_selected",
        "mapped_intersects", "feature_full_length_km", "feature_clipped_length_km",
    ]
    rows = []
    n_code_only = int(code_only.sum())
    n_mapped_only = int(mapped_only.sum())
    for method, selection in (("recorded_county_code", recorded), ("mapped_county_intersection", mapped)):
        locs = np.flatnonzero(selection)
        selection_wkb = roads.geometry.iloc[locs].to_wkb()
        duplicate_mask = selection_wkb.duplicated(keep=False)
        duplicate_group_sizes = pd.Series(selection_wkb).value_counts()
        duplicate_groups = int((duplicate_group_sizes > 1).sum())
        dedup_clip_km = float(pd.Series(
            [clipped_km[pos[int(i)]] for i in locs], index=selection_wkb
        ).groupby(level=0).first().sum())
        rows.append({
            "row_type": "summary", "method": method,
            "selected_feature_count": int(selection.sum()),
            "shared_feature_count": int(both.sum()),
            "method_only_feature_count": int((code_only if method == "recorded_county_code" else mapped_only).sum()),
            "code_only_feature_count": n_code_only,
            "mapped_only_feature_count": n_mapped_only,
            "total_disagreement_feature_count": n_code_only + n_mapped_only,
            "full_feature_length_km": float(sum(full_km[pos[int(i)]] for i in locs)),
            "county_clipped_length_km": float(sum(clipped_km[pos[int(i)]] for i in locs)),
            "exact_duplicate_geometry_feature_count": int(duplicate_mask.sum()),
            "exact_duplicate_geometry_groups": duplicate_groups,
            "excess_exact_duplicate_records": int(len(locs) - len(duplicate_group_sizes)),
            "one_record_per_exact_geometry_clipped_length_km": dedup_clip_km,
        })

    # One detail row per mismatching source feature (not a dissolved/unique-road count).
    mismatches = np.flatnonzero(code_only | mapped_only)
    for i in mismatches:
        j = pos[int(i)]
        rows.append({
            "row_type": "disagreement",
            "method": "recorded_county_code" if code_only[i] else "mapped_county_intersection",
            "disagreement_type": "code_only" if code_only[i] else "mapped_only",
            "LINEARID": roads.iloc[i]["LINEARID"],
            "FULLNAME": roads.iloc[i]["FULLNAME"],
            "RTTYP": roads.iloc[i]["RTTYP"],
            "MTFCC": roads.iloc[i]["MTFCC"],
            "recorded_county_geoid": roads.iloc[i]["county_geoid"],
            "recorded_code_selected": bool(recorded[i]),
            "mapped_intersects": bool(mapped[i]),
            "feature_full_length_km": float(full_km[j]),
            "feature_clipped_length_km": float(clipped_km[j]),
        })
    pd.DataFrame(rows, columns=columns).to_csv(os.path.join(OUT, "results.csv"), index=False)


if __name__ == "__main__":
    main()
