from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
code='''#!/usr/bin/env python3
"""Measure distance from King County census-tract internal points to WA roads.

Requires geopandas, shapely >= 2, pandas, numpy. Writes a flat CSV; distances
are planar shortest distances in the projected CRS (EPSG:26910, metres).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

TARGET_STATE = "53"
TARGET_COUNTY = "033"
PROJECTED_CRS = "EPSG:26910"  # NAD83 / UTM zone 10N; units are metres.
REFERENCE_SEED = 20250608
REFERENCE_COUNT = 12


def compute_proximity(tracts: gpd.GeoDataFrame, roads: gpd.GeoDataFrame,
                      *, validate: bool = True,
                      reference_count: int = REFERENCE_COUNT) -> tuple[pd.DataFrame, dict]:
    """Return one row per King County tract and reproducible brute-force QA.

    Tract locations come from the Census INTPTLAT/INTPTLON internal-point
    attributes, not polygon centroids. The index contains every supplied WA
    road so a road just across the county boundary can be the nearest feature.
    """
    required_t = {"STATEFP", "COUNTYFP", "GEOID", "NAME", "INTPTLAT", "INTPTLON"}
    required_r = {"LINEARID", "FULLNAME", "RTTYP", "county_geoid", "geometry"}
    if not required_t.issubset(tracts.columns):
        raise ValueError(f"Tract data missing columns: {sorted(required_t - set(tracts.columns))}")
    if not required_r.issubset(roads.columns):
        raise ValueError(f"Road data missing columns: {sorted(required_r - set(roads.columns))}")
    if tracts.crs is None or roads.crs is None:
        raise ValueError("Both input layers must declare a coordinate reference system")

    target = tracts.loc[(tracts.STATEFP.astype(str) == TARGET_STATE) &
                        (tracts.COUNTYFP.astype(str).str.zfill(3) == TARGET_COUNTY)].copy()
    if target.empty:
        raise ValueError("No King County (WA, county FIPS 033) tracts found")
    if target.GEOID.astype(str).duplicated().any():
        raise ValueError("Tract GEOID values must be unique")
    lat = pd.to_numeric(target.INTPTLAT, errors="coerce")
    lon = pd.to_numeric(target.INTPTLON, errors="coerce")
    if lat.isna().any() or lon.isna().any() or (~lat.between(-90, 90)).any() or (~lon.between(-180, 180)).any():
        raise ValueError("Invalid Census internal-point coordinates")

    road_data = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy()
    if road_data.empty:
        raise ValueError("Road layer contains no non-empty geometries")
    # Convert coordinates and features to the same local, metre-based plane.
    points = gpd.GeoSeries(gpd.points_from_xy(lon, lat, crs="EPSG:4326"),
                           index=target.index).to_crs(PROJECTED_CRS)
    projected_roads = road_data.to_crs(PROJECTED_CRS)
    road_geoms = projected_roads.geometry.to_numpy()
    tree = shapely.STRtree(road_geoms)
    pairs, distances = tree.query_nearest(points.to_numpy(), all_matches=False,
                                           return_distance=True)
    # With one query per point and all_matches=False, result order is query order.
    if pairs.shape != (2, len(target)) or len(distances) != len(target):
        raise RuntimeError("Spatial index did not return one nearest road per tract")
    if not np.array_equal(pairs[0], np.arange(len(target))):
        # Explicitly reorder defensively in case a backend returns query rows out of order.
        order = np.argsort(pairs[0])
        pairs, distances = pairs[:, order], distances[order]
    road_pos = pairs[1].astype(int)

    selected = projected_roads.iloc[road_pos]
    result = pd.DataFrame({
        "GEOID": target.GEOID.astype(str).to_numpy(),
        "tract_name": target.NAME.astype(str).to_numpy(),
        "location_latitude": lat.to_numpy(dtype=float),
        "location_longitude": lon.to_numpy(dtype=float),
        "location_method": "Census tract internal point (INTPTLAT/INTPTLON)",
        "nearest_road_distance_m": distances.astype(float),
        "nearest_road_distance_km": distances.astype(float) / 1000.0,
        "nearest_road_name": selected.FULLNAME.fillna("").astype(str).to_numpy(),
        "nearest_road_type": selected.RTTYP.fillna("").astype(str).to_numpy(),
        "nearest_road_county_geoid": selected.county_geoid.fillna("").astype(str).to_numpy(),
        "nearest_road_linearid": selected.LINEARID.fillna("").astype(str).to_numpy(),
        "distance_crs": PROJECTED_CRS,
    })
    result = result.sort_values("GEOID", kind="stable").reset_index(drop=True)

    qa = {"checked": 0, "max_absolute_error_m": 0.0, "mean_absolute_error_m": 0.0,
          "reference_geoids": []}
    if validate:
        n = min(max(0, int(reference_count)), len(target))
        if n:
            sample = np.sort(np.random.default_rng(REFERENCE_SEED).choice(len(target), n, replace=False))
            errors = []
            for point_i in sample:
                # Exhaustive exact planar distance against every supplied road;
                # independent of STRtree's nearest-search path.
                brute_min = float(np.min(shapely.distance(road_geoms, points.iloc[point_i])))
                errors.append(abs(brute_min - float(distances[point_i])))
            qa = {"checked": n, "max_absolute_error_m": float(max(errors)),
                  "mean_absolute_error_m": float(np.mean(errors)),
                  "reference_geoids": target.GEOID.iloc[sample].astype(str).tolist()}
            if qa["max_absolute_error_m"] > 1e-6:
                raise AssertionError(f"STRtree differs from exhaustive reference: {qa}")
    return result, qa


def run(data_dir: Path, output_dir: Path) -> tuple[Path, dict]:
    tracts_path, roads_path = data_dir / "tracts_wa.gpkg", data_dir / "roads_wa.gpkg"
    if not tracts_path.is_file() or not roads_path.is_file():
        raise FileNotFoundError(f"Expected tracts_wa.gpkg and roads_wa.gpkg in {data_dir}")
    # Attribute filter substantially reduces tract I/O; all statewide road lines
    # are retained for correct edge-of-county nearest-road selection.
    tracts = gpd.read_file(tracts_path, layer="tracts", where="STATEFP='53' AND COUNTYFP='033'")
    roads = gpd.read_file(roads_path, layer="roads")
    result, qa = compute_proximity(tracts, roads)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "results.csv"
    result.to_csv(output_path, index=False, float_format="%.6f")
    return output_path, qa


def main() -> None:
    default_data = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parent.parent / "input"))
    default_output = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=default_data,
                        help="directory containing tracts_wa.gpkg and roads_wa.gpkg")
    parser.add_argument("--output-dir", type=Path, default=default_output)
    args = parser.parse_args()
    path, qa = run(args.data_dir, args.output_dir)
    print(f"Wrote {path}")
    print(f"Reference check: {qa['checked']} tracts; max absolute error "
          f"{qa['max_absolute_error_m']:.9f} m")


if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(code)
print(w/'analysis.py')