import os,textwrap
w=os.environ['AGENT_WORKSPACE']
script='''#!/usr/bin/env python3
"""Extract road features intersecting a county boundary and measure in-county length.

Usage: python analysis.py [--roads PATH] [--counties PATH] [--output PATH]
Requires Fiona, Shapely, and pyproj. Inputs are not modified.
"""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path

import fiona
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform


def get_target_county(path: Path, name: str, statefp: str):
    """Load exactly one county polygon from a Census-style GeoJSON."""
    with path.open(encoding="utf-8") as stream:
        collection = json.load(stream)
    matches = [f for f in collection.get("features", [])
               if f.get("properties", {}).get("NAME", "").casefold() == name.casefold()
               and str(f.get("properties", {}).get("STATEFP", "")).zfill(2) == statefp]
    if len(matches) != 1:
        raise ValueError(f"Expected one {name} county in state {statefp}; found {len(matches)}")
    feature = matches[0]
    geom = shape(feature["geometry"])
    if geom.is_empty or not geom.is_valid:
        raise ValueError("Target county geometry is empty or invalid")
    return geom, feature["properties"]


def run(roads_path: Path, counties_path: Path, output_path: Path,
        county_name="Centre", statefp="42", metric_crs="EPSG:26918"):
    county_ll, cp = get_target_county(counties_path, county_name, statefp)
    geoid = str(cp.get("GEOID", ""))
    # Filter candidates in the source CRS before transforming; exact intersection
    # is tested in a local projected CRS for consistent length measurement.
    project = Transformer.from_crs("EPSG:4326", metric_crs, always_xy=True).transform
    county_m = transform(project, county_ll)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code",
              "county_geoid", "target_county_geoid", "within_county_length_m",
              "within_county_length_km"]
    n = 0
    with fiona.open(roads_path, layer="roads", bbox=county_ll.bounds) as src, \\
            output_path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=fields)
        writer.writeheader()
        for feature in src:
            if not feature.get("geometry"):
                continue
            road = shape(feature["geometry"])
            if road.is_empty:
                continue
            road_m = transform(project, road)
            if not road_m.intersects(county_m):
                continue
            clipped = road_m.intersection(county_m)
            length_m = clipped.length
            props = feature["properties"]
            writer.writerow({
                "LINEARID": props.get("LINEARID"),
                "FULLNAME": props.get("FULLNAME"),
                "RTTYP": props.get("RTTYP"),
                "MTFCC": props.get("MTFCC"),
                "state_code": props.get("state_code"),
                "county_geoid": props.get("county_geoid"),
                "target_county_geoid": geoid,
                "within_county_length_m": f"{length_m:.3f}",
                "within_county_length_km": f"{length_m / 1000:.6f}",
            })
            n += 1
    return n, geoid


def main():
    default_data = Path(__file__).resolve().parent.parent / "input"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roads", type=Path, default=default_data / "roads_pa.gpkg")
    parser.add_argument("--counties", type=Path, default=default_data / "counties.geojson")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results.csv")
    parser.add_argument("--county", default="Centre")
    parser.add_argument("--statefp", default="42", help="Two-digit Census state FIPS")
    parser.add_argument("--metric-crs", default="EPSG:26918", help="Projected CRS with metres")
    args = parser.parse_args()
    count, geoid = run(args.roads, args.counties, args.output,
                       args.county, args.statefp, args.metric_crs)
    print(f"Wrote {count} intersecting road features for GEOID {geoid} to {args.output}")

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
