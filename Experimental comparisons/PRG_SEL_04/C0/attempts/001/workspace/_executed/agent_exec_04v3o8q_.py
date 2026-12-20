from pathlib import Path
import os
out=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Count land-cover raster pixels by class within a selected county.

Requires rasterio, numpy, shapely, and pyproj. GeoJSON CRS is read from its
CRS member; absent CRS defaults to RFC 7946 longitude/latitude (OGC:CRS84).
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import rasterio
from pyproj import CRS, Transformer
from rasterio.mask import mask
from shapely.geometry import shape, mapping
from shapely.ops import transform as transform_geometry


def report_landcover_counts(
    raster_path,
    counties_path,
    output_csv=None,
    county_name="Centre",
    state_fp="42",
):
    """Return class count and percentage rows for a county; optionally save CSV.

    Pixels are included when their cell center falls within the county polygon
    (rasterio's default all_touched=False). Raster nodata/outside pixels are
    excluded from the percentage denominator. Percentages sum to 100, subject
    to rounding. Rows contain class_value, pixel_count, percentage.
    """
    counties_path = Path(counties_path)
    with counties_path.open(encoding="utf-8") as f:
        geojson = json.load(f)
    crs_obj = geojson.get("crs")
    if crs_obj:
        props = crs_obj.get("properties", {})
        county_crs = CRS.from_user_input(props.get("name") or props.get("href"))
    else:
        county_crs = CRS.from_user_input("OGC:CRS84")

    matches = [feature for feature in geojson.get("features", [])
               if feature.get("properties", {}).get("NAME", "").casefold()
               == county_name.casefold()
               and str(feature.get("properties", {}).get("STATEFP", "")).zfill(2)
               == str(state_fp).zfill(2)]
    if len(matches) != 1:
        raise ValueError(f"Expected one {county_name}, STATEFP {state_fp} feature; found {len(matches)}")
    geom = shape(matches[0]["geometry"])
    if geom.is_empty or not geom.is_valid:
        raise ValueError("County geometry is empty or invalid")

    with rasterio.open(raster_path) as src:
        if src.count != 1:
            raise ValueError(f"Expected a single-band categorical raster; found {src.count} bands")
        transformer = Transformer.from_crs(county_crs, src.crs, always_xy=True)
        geom_raster = transform_geometry(transformer.transform, geom)
        try:
            cropped, _ = mask(src, [mapping(geom_raster)], crop=True,
                              all_touched=False, filled=False)
        except ValueError as exc:
            raise ValueError("County geometry does not overlap the raster") from exc

    values = cropped[0].compressed()
    if values.size == 0:
        raise ValueError("No valid raster pixels found within the county")
    classes, counts = np.unique(values, return_counts=True)
    total = int(counts.sum())
    rows = [
        {"class_value": int(value), "pixel_count": int(count),
         "percentage": round(100.0 * int(count) / total, 6)}
        for value, count in zip(classes, counts)
    ]
    if output_csv is not None:
        output_csv = Path(output_csv)
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        with output_csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["class_value", "pixel_count", "percentage"])
            writer.writeheader()
            writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raster", help="single-band categorical land-cover GeoTIFF")
    parser.add_argument("counties", help="county boundary GeoJSON")
    parser.add_argument("--output", default="results.csv", help="output CSV path (default: results.csv)")
    parser.add_argument("--county", default="Centre")
    parser.add_argument("--state-fp", default="42", help="two-digit Census state FIPS (default: PA, 42)")
    args = parser.parse_args()
    rows = report_landcover_counts(args.raster, args.counties, args.output,
                                   args.county, args.state_fp)
    print(f"Wrote {len(rows)} classes to {args.output}; total valid pixels: {sum(r['pixel_count'] for r in rows)}")


if __name__ == "__main__":
    main()
'''
(out/'analysis.py').write_text(script)
print(out/'analysis.py')