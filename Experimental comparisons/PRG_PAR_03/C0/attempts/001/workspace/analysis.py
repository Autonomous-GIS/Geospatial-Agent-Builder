#!/usr/bin/env python3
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
    # FIPS state codes disambiguate counties with repeated names (e.g., Washington).
    state_codes = {"AL":"01","AK":"02","AZ":"04","AR":"05","CA":"06","CO":"08","CT":"09","DE":"10","DC":"11","FL":"12","GA":"13","HI":"15","ID":"16","IL":"17","IN":"18","IA":"19","KS":"20","KY":"21","LA":"22","ME":"23","MD":"24","MA":"25","MI":"26","MN":"27","MS":"28","MO":"29","MT":"30","NE":"31","NV":"32","NH":"33","NJ":"34","NM":"35","NY":"36","NC":"37","ND":"38","OH":"39","OK":"40","OR":"41","PA":"42","RI":"44","SC":"45","SD":"46","TN":"47","TX":"48","UT":"49","VT":"50","VA":"51","WA":"53","WV":"54","WI":"55","WY":"56"}
    if state not in state_codes:
        raise ValueError(f"No county FIPS state mapping for {state!r}")
    features = [f for f in fc["features"]
                if str(f.get("properties", {}).get("STATEFP", "")).zfill(2) == state_codes[state]
                and str(f.get("properties", {}).get("NAME", "")).casefold() == county_norm]
    if len(features) != 1:
        raise ValueError(f"Expected one county polygon for {county}, {state}; found {len(features)}")
    county_geom = shape(features[0]["geometry"])
    # Use the county's local UTM zone so planar boundary distances are metres.
    lon0, lat0 = county_geom.representative_point().coords[0]
    zone = max(1, min(60, int((lon0 + 180) // 6) + 1))
    target_crs = f"EPSG:{32600 + zone if lat0 >= 0 else 32700 + zone}"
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
