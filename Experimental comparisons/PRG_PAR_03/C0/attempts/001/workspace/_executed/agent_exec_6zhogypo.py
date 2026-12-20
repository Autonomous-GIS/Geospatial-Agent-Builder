import os, textwrap
work=os.environ['AGENT_WORKSPACE']
code=r'''#!/usr/bin/env python3
"""Identify recorded OPEN hospitals in a county and flag boundary proximity.

Usage: python analysis.py [--data-dir PATH] [--output PATH]
The boundary distance is calculated in a local projected CRS (UTM 14N for
Travis County); review flags indicate distance <= the named threshold.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely.geometry import shape


def identify_open_hospitals(data_dir, state="TX", county="Travis",
                            review_thresholds_m=(0, 10)):
    """Return recorded OPEN hospitals and county-boundary QA fields.

    Selection is based on the hospital table's recorded state/county/status,
    not spatial containment. `boundary_review_Nm` means the point is at most
    N metres from the target county polygon boundary, on either side.
    `inside_or_on_county` and `recorded_county_mismatch` are reported separately.
    """
    data_dir = Path(data_dir)
    hospitals = pd.read_csv(data_dir / "hospitals.csv")
    with open(data_dir / "counties.geojson", encoding="utf-8") as f:
        fc = json.load(f)

    state = state.strip().upper()
    county_norm = county.strip().casefold()
    selected = hospitals[
        hospitals["state"].astype("string").str.strip().str.upper().eq(state)
        & hospitals["county"].astype("string").str.strip().str.casefold().eq(county_norm)
        & hospitals["status"].astype("string").str.strip().str.upper().eq("OPEN")
    ].copy()
    # Match both state and county name so a same-name county elsewhere cannot match.
    features = [f for f in fc["features"]
                if str(f.get("properties", {}).get("STATEFP", "")).zfill(2)
                    == ("48" if state == "TX" else str(f.get("properties", {}).get("STATEFP", "")).zfill(2))
                and str(f.get("properties", {}).get("NAME", "")).casefold() == county_norm]
    if len(features) != 1:
        raise ValueError(f"Expected one county polygon for {county}, {state}; found {len(features)}")
    county_geom = shape(features[0]["geometry"])
    # UTM zone 14N is suitable for Travis County; distances are in metres.
    target_crs = "EPSG:32614" if state == "TX" else "EPSG:5070"
    boundary = gpd.GeoSeries([county_geom], crs="EPSG:4326").to_crs(target_crs).iloc[0].boundary

    lat = pd.to_numeric(selected["latitude"], errors="coerce")
    lon = pd.to_numeric(selected["longitude"], errors="coerce")
    valid = lat.notna() & lon.notna() & lat.between(-90, 90) & lon.between(-180, 180)
    distances = pd.Series(float("nan"), index=selected.index, dtype=float)
    containment = pd.Series(pd.NA, index=selected.index, dtype="boolean")
    if valid.any():
        pts_ll = gpd.GeoSeries(gpd.points_from_xy(lon[valid], lat[valid]), index=selected.index[valid], crs="EPSG:4326")
        pts_m = pts_ll.to_crs(target_crs)
        distances.loc[valid] = pts_m.distance(boundary).to_numpy()
        containment.loc[valid] = [county_geom.covers(pt) for pt in pts_ll]
    selected["distance_to_county_boundary_m"] = distances
    selected["inside_or_on_county"] = containment
    selected["recorded_county_mismatch"] = ~containment
    for threshold in review_thresholds_m:
        if threshold < 0:
            raise ValueError("Review thresholds must be nonnegative")
        selected[f"boundary_review_{threshold}m"] = distances.le(threshold).astype("boolean")
    return selected.reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path,
                        default=Path(__file__).resolve().parent.parent / "input")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parent / "results.csv")
    args = parser.parse_args()
    result = identify_open_hospitals(args.data_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False)
    print(f"Wrote {len(result)} recorded OPEN hospitals to {args.output}")
    for col in ("boundary_review_0m", "boundary_review_10m", "recorded_county_mismatch"):
        print(f"{col}: {int(result[col].fillna(False).sum())}")

if __name__ == "__main__":
    main()
'''
open(work+'/analysis.py','w').write(code)
