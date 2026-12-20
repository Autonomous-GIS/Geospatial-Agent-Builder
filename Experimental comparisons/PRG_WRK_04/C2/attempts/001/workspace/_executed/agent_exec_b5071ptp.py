import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Summarize valid raster class pixels within Centre and Allegheny counties.

Default inputs: ../input relative to this script; default outputs: this script's
folder. Override with --data-dir and --output-dir. Pixel membership is determined
by pixel center (rasterio all_touched=False); nodata is omitted.
"""
import argparse
import csv
import math
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds, transform as window_transform
from rasterio.warp import transform_geom

TARGETS = {"42027": "Centre", "42003": "Allegheny"}


def county_window(geom, src):
    # Cover all pixels whose footprints may contain the geometry. Exact inclusion
    # is subsequently handled by the pixel-center geometry mask.
    raw = from_bounds(*rasterio.warp.transform_bounds(src.crs, src.crs, *src.bounds), transform=src.transform) if False else None
    left, bottom, right, top = rasterio.features.bounds(geom)
    raw = from_bounds(left, bottom, right, top, transform=src.transform)
    c0 = max(0, math.floor(raw.col_off))
    r0 = max(0, math.floor(raw.row_off))
    c1 = min(src.width, math.ceil(raw.col_off + raw.width))
    r1 = min(src.height, math.ceil(raw.row_off + raw.height))
    if c1 <= c0 or r1 <= r0:
        return None
    return Window(c0, r0, c1 - c0, r1 - r0)


def summarize(data_dir: Path, output_dir: Path):
    raster_path = data_dir / "landcover_pa.tif"
    vector_path = data_dir / "counties.geojson"
    output_dir.mkdir(parents=True, exist_ok=True)
    with rasterio.open(raster_path) as src:
        if src.count != 1:
            raise ValueError(f"Expected one categorical band, found {src.count}")
        if src.crs is None:
            raise ValueError("Raster CRS is missing; cannot align county polygons")
        import json
        fc = json.loads(vector_path.read_text(encoding="utf-8"))
        found = {}
        for feature in fc.get("features", []):
            props = feature.get("properties", {})
            geoid = str(props.get("GEOID", ""))
            if geoid in TARGETS and props.get("NAME") == TARGETS[geoid] and props.get("STATEFP") == "42":
                if geoid in found:
                    raise ValueError(f"Duplicate county feature {geoid}")
                geom = transform_geom("OGC:CRS84", src.crs, feature["geometry"], precision=-1)
                found[geoid] = (props["NAME"], geom)
        if set(found) != set(TARGETS):
            raise ValueError(f"Missing requested county feature(s): {set(TARGETS)-set(found)}")

        rows = []
        audit = {}
        # Traverse native blocks and read only intersections with each county bbox.
        for geoid, (name, geom) in found.items():
            bbox = county_window(geom, src)
            if bbox is None:
                raise ValueError(f"{name} does not overlap raster")
            counts = Counter()
            inside_pixels = valid_pixels = 0
            for _, block in src.block_windows(1):
                try:
                    win = block.intersection(bbox)
                except Exception:  # disjoint windows raise WindowError
                    continue
                if win.width <= 0 or win.height <= 0:
                    continue
                arr = src.read(1, window=win, masked=True)
                inside = geometry_mask([geom], out_shape=(int(win.height), int(win.width)),
                                       transform=window_transform(win, src.transform),
                                       all_touched=False, invert=True)
                inside_pixels += int(inside.sum())
                valid = inside & ~np.ma.getmaskarray(arr)
                valid_pixels += int(valid.sum())
                if valid.any():
                    vals, nums = np.unique(np.asarray(arr.data)[valid], return_counts=True)
                    counts.update({int(v): int(n) for v, n in zip(vals, nums)})
            if sum(counts.values()) != valid_pixels:
                raise AssertionError(f"Count mismatch for {name}")
            if valid_pixels == 0:
                raise ValueError(f"No valid raster pixels within {name}")
            for code in sorted(counts):
                rows.append({"county": name, "geoid": geoid, "class_code": code,
                             "pixel_count": counts[code],
                             "share": counts[code] / valid_pixels})
            # County bbox containment is a conservative check that no county portion
            # falls beyond the rectangular raster footprint.
            l, b, r, t = rasterio.features.bounds(geom)
            in_extent = (l >= src.bounds.left and b >= src.bounds.bottom and
                         r <= src.bounds.right and t <= src.bounds.top)
            audit[name] = {"geoid": geoid, "inside_raster_pixel_centers": inside_pixels,
                           "valid_pixel_count": valid_pixels,
                           "nodata_or_invalid_inside_count": inside_pixels-valid_pixels,
                           "county_bbox_within_raster_extent": in_extent,
                           "class_count_sum": sum(counts.values()),
                           "class_codes": sorted(counts)}

    out = output_dir / "results.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["county", "geoid", "class_code", "pixel_count", "share"])
        writer.writeheader()
        writer.writerows(rows)
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    parser.add_argument("--data-dir", type=Path, default=here.parent / "input")
    parser.add_argument("--output-dir", type=Path, default=here)
    args = parser.parse_args()
    audit = summarize(args.data_dir, args.output_dir)
    for county, record in audit.items():
        print(county, record)

if __name__ == "__main__":
    main()
'''
# remove unnecessary dead raw assignment cleanly
script=script.replace('    raw = from_bounds(*rasterio.warp.transform_bounds(src.crs, src.crs, *src.bounds), transform=src.transform) if False else None\n','')
(w/'analysis.py').write_text(script,encoding='utf-8')
print('written',w/'analysis.py')