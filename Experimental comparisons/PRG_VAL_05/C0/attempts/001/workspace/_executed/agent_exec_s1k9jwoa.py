import os
w=os.environ['AGENT_WORKSPACE']
code=r'''#!/usr/bin/env python3
"""Aggregate Washington mapped-road geodesic length by county.

The source county_geoid roll-up is the inventory/reporting calculation.  An
independent check clips each line to Census county polygons, gives each clipped
piece to its polygon, then assigns only the line length outside all county
polygons back to the source county_geoid (the only available attribution for
that residual).  Boundary-coincident lengths are normalized per feature so
that county polygons cannot count more than the feature's full length.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from pyproj import Geod

GEOD = Geod(ellps="WGS84")


def _as_wgs84(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    if gdf.crs is None:
        raise ValueError("Input geometry has no CRS")
    return gdf.to_crs("EPSG:4326")


def geodesic_lengths(geometries) -> np.ndarray:
    """WGS84 ellipsoidal length (metres) for each input geometry."""
    return np.fromiter((GEOD.geometry_length(g) if g is not None and not g.is_empty else 0.0
                        for g in geometries), dtype="float64", count=len(geometries))


def aggregate(roads: gpd.GeoDataFrame, counties: gpd.GeoDataFrame) -> pd.DataFrame:
    """Return one row per Washington county with reported and audited lengths.

    `reported_length_km` sums whole mapped features under source county_geoid.
    `spatial_within_county_km` independently clips those features against
    Washington county polygons.  `uncovered_allocated_km` is the positive
    feature remainder not covered by any county polygon, assigned to the
    feature's source county_geoid; this makes the audited roll-up comparable
    to the full mapped inventory while exposing the out-of-polygon amount.
    """
    roads = _as_wgs84(roads.copy())
    counties = _as_wgs84(counties.copy())
    counties = counties.loc[counties["STATEFP"].astype(str).str.zfill(2) == "53"].copy()
    counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
    roads["county_geoid"] = roads["county_geoid"].astype(str).str.zfill(5)
    counties = counties.sort_values("GEOID").reset_index(drop=True)
    if counties["GEOID"].duplicated().any():
        raise ValueError("Duplicate Washington county GEOID")
    county_ids = counties["GEOID"].to_numpy()
    if len(counties) != 39:
        raise ValueError(f"Expected 39 Washington counties, found {len(counties)}")
    if not set(roads["county_geoid"]).issubset(set(county_ids)):
        raise ValueError("Road county_geoid is missing or not a Washington county")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any():
        raise ValueError("Road input contains null or empty geometry")

    road_geoms = np.asarray(roads.geometry.array, dtype=object)
    county_geoms = np.asarray(counties.geometry.array, dtype=object)
    full_m = geodesic_lengths(road_geoms)
    reported = pd.Series(full_m, index=roads["county_geoid"]).groupby(level=0).sum()

    # STRtree returns only intersecting feature/polygon pairs; intersections
    # split cross-county roads at polygon boundaries without duplicating length.
    pairs = shapely.STRtree(county_geoms).query(road_geoms, predicate="intersects")
    clipped = shapely.intersection(road_geoms[pairs[0]], county_geoms[pairs[1]])
    piece_m = geodesic_lengths(clipped)
    per_road_covered = np.bincount(pairs[0], weights=piece_m, minlength=len(roads))

    # Rare geometry exactly coincident with a shared border may be returned for
    # both polygons. Normalize that feature's pieces to its full length rather
    # than double counting; otherwise keep the measured clipped lengths.
    scale = np.ones(len(roads), dtype="float64")
    over = per_road_covered > full_m
    scale[over] = np.divide(full_m[over], per_road_covered[over],
                            out=np.ones(np.count_nonzero(over)), where=per_road_covered[over] > 0)
    piece_m *= scale[pairs[0]]
    per_road_covered *= scale
    spatial = np.bincount(pairs[1], weights=piece_m, minlength=len(counties))
    residual = np.maximum(0.0, full_m - per_road_covered)
    residual_by_source = pd.Series(residual, index=roads["county_geoid"]).groupby(level=0).sum()

    result = pd.DataFrame({
        "county_geoid": county_ids,
        "county_name": counties["NAME"].astype(str).to_numpy(),
        "reported_length_km": [reported.get(g, 0.0) / 1000 for g in county_ids],
        "spatial_within_county_km": spatial / 1000,
        "uncovered_allocated_km": [residual_by_source.get(g, 0.0) / 1000 for g in county_ids],
    })
    result["independent_reconciled_km"] = (result["spatial_within_county_km"] +
                                           result["uncovered_allocated_km"])
    result["difference_km"] = result["independent_reconciled_km"] - result["reported_length_km"]
    result["difference_pct"] = np.where(
        result["reported_length_km"] != 0,
        100 * result["difference_km"] / result["reported_length_km"], 0.0)
    return result


def run(data_dir: Path, output_csv: Path) -> pd.DataFrame:
    roads = gpd.read_file(data_dir / "roads_wa.gpkg")
    counties = gpd.read_file(data_dir / "counties.geojson")
    result = aggregate(roads, counties)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_csv, index=False, float_format="%.6f")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path,
                        default=Path(os.environ.get("AGENT_DATA_DIR", "Data")))
    parser.add_argument("--output", type=Path,
                        default=Path(os.environ.get("AGENT_WORKSPACE", ".")) / "results.csv")
    args = parser.parse_args()
    result = run(args.data_dir, args.output)
    print(f"Wrote {len(result)} counties to {args.output}")
    print(f"reported total: {result.reported_length_km.sum():,.3f} km")
    print(f"independent reconciled total: {result.independent_reconciled_km.sum():,.3f} km")
    print(f"outside county polygons: {result.uncovered_allocated_km.sum():,.3f} km")

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(code)
