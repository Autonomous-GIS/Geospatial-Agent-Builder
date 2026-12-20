import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script='''#!/usr/bin/env python3
"""Identify recorded OPEN Travis County, Texas hospitals and flag boundary proximity.

Usage: python analysis.py [input_dir] [output_dir]
The CSV result retains source attributes and adds metric boundary distance,
strict-interior membership, and review flags at 0 m and 10 m.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd
import geopandas as gpd

TRAVIS_GEOID = "48453"
# UTM zone 14N is a metre-based projected CRS appropriate for Travis County.
WORK_CRS = "EPSG:32614"


def identify_open_travis_hospitals(
    hospitals_csv: str | Path,
    counties_geojson: str | Path,
    *,
    review_distances_m: tuple[float, ...] = (0.0, 10.0),
    chunksize: int = 100_000,
) -> pd.DataFrame:
    """Return OPEN hospital records labeled Travis County, Texas, with boundary flags.

    Flags are True when the point-to-county-boundary distance is less than or
    equal to the corresponding threshold. Thus 0 m means exactly on the
    represented boundary; 10 m includes points on either side. Distances use
    a projected CRS in metres. The input county/state/status attributes define
    the records selected; the county polygon is used for boundary measurements
    and the additional strict-interior check, not to silently discard records.

    Raises ValueError for missing/ambiguous Travis geometry or unusable selected
    coordinates. Input files are only read, never modified.
    """
    if not review_distances_m or any(float(x) < 0 for x in review_distances_m):
        raise ValueError("review_distances_m must contain non-negative thresholds")
    if chunksize <= 0:
        raise ValueError("chunksize must be positive")

    # Chunked reading keeps memory bounded for larger source CSVs.
    selected = []
    for chunk in pd.read_csv(hospitals_csv, chunksize=chunksize):
        required = {"state", "county", "status", "latitude", "longitude"}
        missing = required.difference(chunk.columns)
        if missing:
            raise ValueError(f"Hospitals CSV is missing required columns: {sorted(missing)}")
        keep = (
            chunk["state"].astype("string").str.strip().str.upper().eq("TX")
            & chunk["county"].astype("string").str.strip().str.upper().eq("TRAVIS")
            & chunk["status"].astype("string").str.strip().str.upper().eq("OPEN")
        )
        if keep.any():
            selected.append(chunk.loc[keep].copy())
    if not selected:
        # Preserve a useful, well-defined empty output schema.
        cols = list(pd.read_csv(hospitals_csv, nrows=0).columns)
        out = pd.DataFrame(columns=cols)
        out["boundary_distance_m"] = pd.Series(dtype="float64")
        out["within_travis_polygon"] = pd.Series(dtype="bool")
        for threshold in review_distances_m:
            out[f"boundary_review_{threshold:g}m"] = pd.Series(dtype="bool")
        return out

    records = pd.concat(selected, ignore_index=True)
    coords = records[["longitude", "latitude"]].apply(pd.to_numeric, errors="coerce")
    if coords.isna().any().any():
        raise ValueError("Selected hospital records have missing/non-numeric coordinates")
    if not coords["longitude"].between(-180, 180).all() or not coords["latitude"].between(-90, 90).all():
        raise ValueError("Selected hospital records have coordinates outside longitude/latitude ranges")

    counties = gpd.read_file(counties_geojson)
    if "GEOID" not in counties.columns:
        raise ValueError("County layer must contain a GEOID field")
    matches = counties[counties["GEOID"].astype(str).str.zfill(5) == TRAVIS_GEOID]
    if len(matches) != 1:
        raise ValueError(f"Expected one county polygon for GEOID {TRAVIS_GEOID}; found {len(matches)}")
    if counties.crs is None:
        raise ValueError("County layer CRS is undefined; refusing to guess")
    polygon = matches.to_crs(WORK_CRS).geometry.iloc[0]
    if polygon is None or polygon.is_empty or not polygon.is_valid:
        raise ValueError("Travis County polygon is empty or invalid")

    points = gpd.GeoDataFrame(
        records.reset_index(drop=True).copy(),
        geometry=gpd.points_from_xy(coords["longitude"].to_numpy(), coords["latitude"].to_numpy()),
        crs="EPSG:4326",
    ).to_crs(WORK_CRS)
    distances = points.geometry.distance(polygon.boundary)
    result = pd.DataFrame(records.reset_index(drop=True))
    result["boundary_distance_m"] = distances.to_numpy()
    result["within_travis_polygon"] = points.geometry.within(polygon).to_numpy()
    for threshold in review_distances_m:
        threshold = float(threshold)
        result[f"boundary_review_{threshold:g}m"] = distances.le(threshold).to_numpy()
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    default_input = Path(__file__).resolve().parent.parent / "input"
    parser.add_argument("input_dir", nargs="?", type=Path, default=default_input)
    parser.add_argument("output_dir", nargs="?", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result = identify_open_travis_hospitals(
        args.input_dir / "hospitals.csv", args.input_dir / "counties.geojson"
    )
    result.to_csv(args.output_dir / "results.csv", index=False)
    print(f"Wrote {len(result)} records to {args.output_dir / 'results.csv'}")
    print(f"0 m review flags: {int(result['boundary_review_0m'].sum())}; "
          f"10 m review flags: {int(result['boundary_review_10m'].sum())}")


if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('created',os.path.join(ws,'analysis.py'))