import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(exist_ok=True,parents=True)
code='''#!/usr/bin/env python3
"""Identify recorded OPEN hospitals for Travis County and flag boundary proximity.

Usage: python analysis.py [--input-dir PATH] [--output PATH]
The reusable function accepts the hospital CSV and county polygon file paths.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd


def identify_recorded_open_hospitals(
    hospitals_csv: str | Path,
    counties_file: str | Path,
    *,
    boundary_thresholds_m: tuple[float, float] = (0.0, 10.0),
) -> pd.DataFrame:
    """Return recorded OPEN TX/Travis hospital rows with spatial review fields.

    Selection is by the source's state/county/status fields, not inferred
    geographic jurisdiction. Spatial checks compare each coordinate to the
    official-in-this-input Travis feature (GEOID 48453). Threshold flags are
    inclusive distance-to-boundary tests. A spatial mismatch is retained and
    surfaced rather than silently changing the recorded-county selection.
    """
    if len(boundary_thresholds_m) != 2 or any(float(v) < 0 for v in boundary_thresholds_m):
        raise ValueError("boundary_thresholds_m must contain two nonnegative values")
    threshold0, threshold10 = map(float, boundary_thresholds_m)
    if threshold0 != 0.0 or threshold10 != 10.0:
        raise ValueError("This deliverable defines comparison flags at exactly 0 m and 10 m")

    hospitals = pd.read_csv(hospitals_csv)
    required = {"hospital_id", "state", "county", "status", "latitude", "longitude"}
    missing = required.difference(hospitals.columns)
    if missing:
        raise ValueError(f"Hospital CSV missing required columns: {sorted(missing)}")
    county_layer = gpd.read_file(counties_file)
    if county_layer.crs is None:
        raise ValueError("County layer has no CRS; determine its CRS before analysis")
    if not {"GEOID", "geometry"}.issubset(county_layer.columns):
        raise ValueError("County layer must contain GEOID and geometry")
    county_rows = county_layer.loc[county_layer["GEOID"].astype(str).str.zfill(5) == "48453"]
    if len(county_rows) != 1:
        raise ValueError(f"Expected exactly one Travis County GEOID 48453; found {len(county_rows)}")
    county = county_rows.geometry.iloc[0]
    if county is None or county.is_empty or not county.is_valid:
        raise ValueError("Travis County geometry is missing, empty, or invalid; no repair applied")
    if county.geom_type not in ("Polygon", "MultiPolygon"):
        raise ValueError(f"Unexpected Travis County geometry type: {county.geom_type}")

    text = lambda s: s.astype("string").str.strip().str.upper()
    chosen = hospitals.loc[
        text(hospitals["state"]).eq("TX")
        & text(hospitals["county"]).eq("TRAVIS")
        & text(hospitals["status"]).eq("OPEN")
    ].copy()
    if chosen["hospital_id"].isna().any() or chosen["hospital_id"].duplicated().any():
        raise ValueError("Selected records require non-null, unique hospital_id values")
    coords = chosen[["longitude", "latitude"]].apply(pd.to_numeric, errors="coerce")
    if coords.isna().any(axis=None):
        raise ValueError("Selected records include missing or nonnumeric coordinates")
    if not coords["longitude"].between(-180, 180).all() or not coords["latitude"].between(-90, 90).all():
        raise ValueError("Selected coordinates fall outside longitude/latitude ranges")

    # CSV coordinates are longitude/latitude (WGS84); GeoJSON declares CRS84.
    points = gpd.GeoDataFrame(
        chosen.copy(),
        geometry=gpd.points_from_xy(coords["longitude"], coords["latitude"]),
        crs="EPSG:4326",
    )
    # UTM zone 14N is a local metre CRS suitable for distance near Travis County.
    metric_crs = "EPSG:32614"
    points_m = points.to_crs(metric_crs)
    county_m = gpd.GeoSeries([county], crs=county_layer.crs).to_crs(metric_crs).iloc[0]
    boundary = county_m.boundary
    result = chosen.reset_index(drop=True).copy()
    result["inside_travis_geometry"] = [county_m.covers(p) for p in points_m.geometry]
    result["boundary_distance_m"] = [float(p.distance(boundary)) for p in points_m.geometry]
    result["boundary_review_0m"] = result["boundary_distance_m"].le(threshold0)
    result["boundary_review_10m"] = result["boundary_distance_m"].le(threshold10)
    result["county_geoid"] = "48453"
    result["distance_crs"] = metric_crs
    return result.sort_values("hospital_id", kind="stable").reset_index(drop=True)


def _check_boundary_flag_logic() -> None:
    """Tiny known fixture: strict interior, exact boundary, near and far points."""
    from shapely.geometry import Point, box
    poly = box(0, 0, 100, 100)
    cases = [(Point(50, 50), True, False), (Point(0, 50), True, True),
             (Point(-5, 50), False, True), (Point(-11, 50), False, False)]
    for point, expected_0, expected_10 in cases:
        d = point.distance(poly.boundary)
        assert (d <= 0) is expected_0
        assert (d <= 10) is expected_10


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", default=os.environ.get("AGENT_DATA_DIR", "input"))
    parser.add_argument("--output", default=str(Path(os.environ.get("AGENT_WORKSPACE", ".")) / "results.csv"))
    args = parser.parse_args()
    _check_boundary_flag_logic()
    inputs = Path(args.input_dir)
    result = identify_recorded_open_hospitals(inputs / "hospitals.csv", inputs / "counties.geojson")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output, index=False)
    print(f"Wrote {len(result)} selected hospitals to {output}")
    print(f"0 m flags: {int(result['boundary_review_0m'].sum())}; 10 m flags: {int(result['boundary_review_10m'].sum())}")

if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(code)
print('created', w/'analysis.py')