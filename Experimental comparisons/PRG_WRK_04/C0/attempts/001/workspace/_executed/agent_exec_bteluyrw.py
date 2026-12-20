import os, pathlib, textwrap
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Summarize raster land-cover classes in Centre and Allegheny counties, PA.

Run: python analysis.py
Inputs are read from AGENT_DATA_DIR (or ../input relative to this file),
and results.csv is written to AGENT_WORKSPACE (or this file's directory).
"""
from __future__ import annotations

import csv
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio
from pyproj import CRS, Transformer
from rasterio.mask import mask
from shapely.geometry import mapping, shape
from shapely.ops import transform as transform_geometry

# Standard NLCD numeric legend for codes relevant to a Pennsylvania raster.
CLASS_NAMES = {
    11: "Open Water",
    12: "Perennial Ice/Snow",
    21: "Developed, Open Space",
    22: "Developed, Low Intensity",
    23: "Developed, Medium Intensity",
    24: "Developed, High Intensity",
    31: "Barren Land (Rock/Sand/Clay)",
    41: "Deciduous Forest",
    42: "Evergreen Forest",
    43: "Mixed Forest",
    51: "Dwarf Scrub",
    52: "Shrub/Scrub",
    71: "Grassland/Herbaceous",
    72: "Sedge/Herbaceous",
    73: "Lichens",
    74: "Moss",
    81: "Pasture/Hay",
    82: "Cultivated Crops",
    90: "Woody Wetlands",
    95: "Emergent Herbaceous Wetlands",
}
TARGETS = {"42027": "Centre", "42003": "Allegheny"}


def main() -> None:
    here = Path(__file__).resolve().parent
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", here.parent / "input"))
    out_dir = Path(os.environ.get("AGENT_WORKSPACE", here))
    raster_path = data_dir / "landcover_pa.tif"
    counties_path = data_dir / "counties.geojson"
    out_dir.mkdir(parents=True, exist_ok=True)

    with counties_path.open(encoding="utf-8") as f:
        geojson = json.load(f)
    # Honor the GeoJSON CRS member where provided; RFC 7946 GeoJSON otherwise
    # uses WGS84 longitude/latitude.
    crs_info = geojson.get("crs", {}).get("properties", {}).get("name")
    source_crs = CRS.from_user_input(crs_info) if crs_info else CRS.from_epsg(4326)
    found = {}
    for feature in geojson["features"]:
        geoid = str(feature.get("properties", {}).get("GEOID", ""))
        if geoid in TARGETS:
            found[geoid] = feature
    missing = set(TARGETS) - set(found)
    if missing:
        raise ValueError(f"Missing county GEOID(s): {sorted(missing)}")

    results = []
    with rasterio.open(raster_path) as src:
        if src.count != 1:
            raise ValueError(f"Expected a single-band land-cover raster; got {src.count}")
        transformer = Transformer.from_crs(source_crs, src.crs, always_xy=True)
        counts_by_geoid = {}
        for geoid in TARGETS:  # stable requested order: Centre, then Allegheny
            geom = shape(found[geoid]["geometry"])
            projected = transform_geometry(transformer.transform, geom)
            # Default all_touched=False assigns pixels by pixel-center inclusion.
            # filled=False masks outside geometry and the raster's declared nodata.
            clipped, _ = mask(src, [mapping(projected)], crop=True, filled=False)
            values = clipped[0].compressed()
            if values.size == 0:
                raise ValueError(f"No valid raster pixels in {TARGETS[geoid]}")
            counts = Counter(int(v) for v in values)
            unknown = set(counts) - set(CLASS_NAMES)
            if unknown:
                raise ValueError(f"Unmapped raster class code(s): {sorted(unknown)}")
            counts_by_geoid[geoid] = counts

        # Include every class observed in either county; no unobserved codes.
        codes = sorted(set().union(*(set(c) for c in counts_by_geoid.values())))
        for geoid in TARGETS:
            counts = counts_by_geoid[geoid]
            total = sum(counts.values())
            for code in codes:
                n = counts.get(code, 0)
                results.append({
                    "county": TARGETS[geoid],
                    "county_geoid": geoid,
                    "class_code": code,
                    "class_name": CLASS_NAMES[code],
                    "pixel_count": n,
                    "county_valid_pixels": total,
                    "share_pct": n / total * 100.0,
                })

    output = out_dir / "results.csv"
    fields = ["county", "county_geoid", "class_code", "class_name",
              "pixel_count", "county_valid_pixels", "share_pct"]
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\\n")
        writer.writeheader()
        for row in results:
            row = dict(row)
            row["share_pct"] = f"{row['share_pct']:.6f}"
            writer.writerow(row)
    print(f"Wrote {output} ({len(results)} county-class rows)")


if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(script)
os.chmod(w/'analysis.py',0o755)
print(w/'analysis.py')