import os, textwrap
workspace=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Extract Pennsylvania road features with positive-length intersection in Centre County.

Reads roads_pa.gpkg (roads layer) and counties.geojson. Output is one CSV row
per source road feature, retaining the source LINEARID and the source-recorded
state_code/county_geoid. Length is the clipped lineal length in metres.
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd
import pyogrio

COUNTY_STATEFP = "42"
COUNTY_NAME = "Centre"
METRIC_CRS = "EPSG:26918"  # UTM zone 18N; metre units, suitable for central PA
ROAD_COLUMNS = ["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code", "county_geoid"]


def extract(roads_path: Path, counties_path: Path) -> pd.DataFrame:
    counties = gpd.read_file(counties_path)
    if counties.crs is None:
        raise ValueError("County dataset has no CRS")
    match = counties.loc[
        counties["STATEFP"].astype(str).str.zfill(2).eq(COUNTY_STATEFP)
        & counties["NAME"].astype(str).str.casefold().eq(COUNTY_NAME.casefold())
    ]
    if len(match) != 1:
        raise ValueError(f"Expected one {COUNTY_NAME} County, PA feature; found {len(match)}")
    county = match.to_crs(METRIC_CRS).geometry.iloc[0]
    if county is None or county.is_empty or not county.is_valid:
        raise ValueError("Selected county geometry is empty or invalid")

    # Use county's bounds in the roads' declared CRS as an efficient coarse
    # filter. Transform the boundary first; bbox filtering is only a prefilter.
    road_info = pyogrio.read_info(roads_path, layer="roads")
    roads_crs = road_info.get("crs")
    if not roads_crs:
        raise ValueError("Road dataset has no CRS")
    county_in_roads_crs = gpd.GeoSeries([county], crs=METRIC_CRS).to_crs(roads_crs).iloc[0]
    candidates = pyogrio.read_dataframe(
        roads_path, layer="roads", columns=ROAD_COLUMNS,
        bbox=county_in_roads_crs.bounds,
    )
    if candidates.crs is None:
        raise ValueError("Road dataset has no CRS")
    candidates = candidates.loc[candidates.geometry.notna() & ~candidates.geometry.is_empty].copy()
    if candidates.empty:
        return pd.DataFrame(columns=[*ROAD_COLUMNS, "county_name", "county_geoid", "within_county_length_m"])

    # Exact geometric test and cut in a projected CRS, avoiding degree-based
    # lengths. Intersection includes county-boundary portions; point-only
    # contacts have zero line length and are excluded from this road-length table.
    projected = candidates.to_crs(METRIC_CRS)
    exact = projected.geometry.intersects(county)
    projected = projected.loc[exact].copy()
    if projected.empty:
        return pd.DataFrame(columns=[*ROAD_COLUMNS, "county_name", "county_geoid", "within_county_length_m"])
    clipped = projected.geometry.intersection(county)
    lengths = clipped.length
    keep = lengths.gt(0)
    out = projected.loc[keep, ROAD_COLUMNS].copy().reset_index(drop=True)
    out["county_name"] = COUNTY_NAME
    out["intersected_county_geoid"] = COUNTY_STATEFP + "027"
    out["within_county_length_m"] = lengths.loc[keep].to_numpy()
    return pd.DataFrame(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", "input")))
    parser.add_argument("--output", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")) / "results.csv")
    args = parser.parse_args()
    result = extract(args.data_dir / "roads_pa.gpkg", args.data_dir / "counties.geojson")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, float_format="%.3f")
    print(f"Wrote {len(result):,} road features to {args.output}")
    print(f"Total within-county road length: {result['within_county_length_m'].sum():,.1f} m")

if __name__ == "__main__":
    main()
'''
open(os.path.join(workspace,'analysis.py'),'w').write(script)
print('saved',os.path.getsize(os.path.join(workspace,'analysis.py')))