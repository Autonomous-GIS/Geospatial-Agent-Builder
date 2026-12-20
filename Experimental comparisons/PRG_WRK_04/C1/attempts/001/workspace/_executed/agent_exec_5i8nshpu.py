import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Windowed land-cover class summary for Centre and Allegheny Counties, PA.

Requires rasterio, geopandas, numpy. Inputs are read-only; output CSV is written
only to --output-dir (defaults to AGENT_WORKSPACE).
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask, geometry_window
from rasterio.windows import Window, window_transform

# Standard NLCD class-code descriptions. The raster itself has no date/source
# legend metadata, so these describe codes, not a verified product vintage.
CLASS_NAMES = {
    11: "Open water",
    21: "Developed, open space",
    22: "Developed, low intensity",
    23: "Developed, medium intensity",
    24: "Developed, high intensity",
    31: "Barren land (rock/sand/clay)",
    41: "Deciduous forest",
    42: "Evergreen forest",
    43: "Mixed forest",
    52: "Shrub/scrub",
    71: "Grassland/herbaceous",
    81: "Pasture/hay",
    82: "Cultivated crops",
    90: "Woody wetlands",
    95: "Emergent herbaceous wetlands",
}
TARGETS = [("Allegheny", "42003"), ("Centre", "42027")]


def summarize(raster_path: Path, counties_path: Path) -> list[dict]:
    counties = gpd.read_file(counties_path)
    if "GEOID" not in counties or "NAME" not in counties:
        raise ValueError("County file must contain GEOID and NAME fields")
    counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
    counties = counties.set_index("GEOID", drop=False)

    results = []
    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError("Land-cover raster has no CRS")
        # Project polygons to the raster's actual CRS; matching CRS alone is
        # not assumed. Raster cells are assigned by their center (all_touched=False).
        selected = counties.loc[[geoid for _, geoid in TARGETS]].to_crs(src.crs)
        for county_name, geoid in TARGETS:
            feature = selected.loc[geoid]
            if feature["NAME"] != county_name:
                raise ValueError(f"GEOID {geoid} is {feature['NAME']!r}, not {county_name!r}")
            geom = feature.geometry
            counts: dict[int, int] = {}
            valid_total = 0
            try:
                extent = geometry_window(src, [geom], boundless=False)
            except Exception as exc:
                raise ValueError(f"County {county_name} does not overlap raster") from exc
            # geometry_window yields integer offsets/size; iterate bounded tiles
            # rather than reading the (potentially large) county or raster whole.
            row0, col0 = int(extent.row_off), int(extent.col_off)
            row_end = row0 + int(extent.height)
            col_end = col0 + int(extent.width)
            for row in range(row0, row_end, 512):
                height = min(512, row_end - row)
                for col in range(col0, col_end, 512):
                    width = min(512, col_end - col)
                    win = Window(col, row, width, height)
                    arr = src.read(1, window=win)
                    valid = src.read_masks(1, window=win) != 0
                    # Also enforce numeric nodata if a driver's mask does not.
                    if src.nodata is not None:
                        valid &= arr != src.nodata
                    inside = geometry_mask(
                        [geom], out_shape=(height, width),
                        transform=window_transform(win, src.transform),
                        all_touched=False, invert=True,
                    )
                    chosen = arr[inside & valid]
                    if chosen.size:
                        values, numbers = np.unique(chosen, return_counts=True)
                        for value, number in zip(values, numbers):
                            code = int(value)
                            counts[code] = counts.get(code, 0) + int(number)
                        valid_total += int(chosen.size)
            if valid_total == 0:
                raise ValueError(f"No valid land-cover cells found for {county_name}")
            for code in sorted(counts):
                results.append({
                    "county": county_name,
                    "geoid": geoid,
                    "class_code": code,
                    "class_name": CLASS_NAMES.get(code, f"Unmapped class code {code}"),
                    "pixel_count": counts[code],
                    "share_percent": counts[code] / valid_total * 100.0,
                })
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    default_data = os.environ.get("AGENT_DATA_DIR", "Data")
    default_out = os.environ.get("AGENT_WORKSPACE", ".")
    parser.add_argument("--data-dir", type=Path, default=Path(default_data))
    parser.add_argument("--output-dir", type=Path, default=Path(default_out))
    parser.add_argument("--raster", type=Path, help="Raster path (default: data-dir/landcover_pa.tif)")
    parser.add_argument("--counties", type=Path, help="Vector path (default: data-dir/counties.geojson)")
    args = parser.parse_args()
    raster = args.raster or args.data_dir / "landcover_pa.tif"
    counties = args.counties or args.data_dir / "counties.geojson"
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = summarize(raster, counties)
    import csv
    output = args.output_dir / "results.csv"
    fields = ["county", "geoid", "class_code", "class_name", "pixel_count", "share_percent"]
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} class rows to {output}")

if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('created',os.path.join(ws,'analysis.py'))