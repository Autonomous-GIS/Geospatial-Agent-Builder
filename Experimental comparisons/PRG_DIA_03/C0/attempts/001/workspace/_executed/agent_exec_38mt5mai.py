import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare direct and tiled land-cover histograms for Centre County, PA.

Inputs: landcover_pa.tif and counties.geojson in AGENT_DATA_DIR.
Outputs: results.csv and decision_note.md in AGENT_WORKSPACE.
Requires rasterio, geopandas, numpy.
"""
from __future__ import annotations
import csv
import math
import os
from collections import Counter
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds

DATA = Path(os.environ.get("AGENT_DATA_DIR", "input"))
WORK = Path(os.environ.get("AGENT_WORKSPACE", "."))
RASTER = DATA / "landcover_pa.tif"
COUNTIES = DATA / "counties.geojson"
CHUNK_SIZE = 512


def get_county_geometry(counties: Path, raster_crs):
    """Return Centre County geometry projected into the raster's CRS."""
    gdf = gpd.read_file(counties)
    selected = gdf[(gdf["NAME"].str.casefold() == "centre") &
                   (gdf["STATEFP"].astype(str).str.zfill(2) == "42")]
    if len(selected) != 1:
        raise ValueError(f"Expected one Centre County, PA feature; found {len(selected)}")
    geom = selected.to_crs(raster_crs).geometry.iloc[0]
    if geom is None or geom.is_empty or not geom.is_valid:
        raise ValueError("Centre County geometry is empty or invalid")
    return geom


def county_window(ds, geom):
    """Integer pixel window covering the county bounds, clipped to raster."""
    raw = from_bounds(*geom.bounds, transform=ds.transform)
    c0, r0 = math.floor(raw.col_off), math.floor(raw.row_off)
    c1 = math.ceil(raw.col_off + raw.width)
    r1 = math.ceil(raw.row_off + raw.height)
    c0, r0 = max(0, c0), max(0, r0)
    c1, r1 = min(ds.width, c1), min(ds.height, r1)
    if c1 <= c0 or r1 <= r0:
        raise ValueError("County does not overlap the raster")
    return Window(c0, r0, c1 - c0, r1 - r0)


def accumulate(ds, geom, window):
    """Count unmasked raster values selected by pixel-center county mask."""
    data = ds.read(1, window=window, masked=True)
    inside = geometry_mask([geom.__geo_interface__],
                           out_shape=(int(window.height), int(window.width)),
                           transform=ds.window_transform(window),
                           all_touched=False, invert=True)
    valid = inside & ~np.ma.getmaskarray(data)
    vals, counts = np.unique(np.asarray(data.data)[valid], return_counts=True)
    return Counter({int(v): int(n) for v, n in zip(vals, counts)})


def direct_histogram(ds, geom, roi):
    """One read and one mask for the entire county bounding window."""
    return accumulate(ds, geom, roi)


def windowed_histogram(ds, geom, roi, chunk_size=CHUNK_SIZE):
    """Stream the ROI in non-overlapping tiles; never load the whole ROI at once."""
    counts = Counter()
    c0, r0 = int(roi.col_off), int(roi.row_off)
    c1, r1 = c0 + int(roi.width), r0 + int(roi.height)
    for row in range(r0, r1, chunk_size):
        for col in range(c0, c1, chunk_size):
            h, w = min(chunk_size, r1 - row), min(chunk_size, c1 - col)
            tile = Window(col, row, w, h)
            counts.update(accumulate(ds, geom, tile))
    return counts


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    with rasterio.open(RASTER) as ds:
        geom = get_county_geometry(COUNTIES, ds.crs)
        roi = county_window(ds, geom)
        direct = direct_histogram(ds, geom, roi)
        tiled = windowed_histogram(ds, geom, roi)
        pixel_area_ha = abs(ds.transform.a * ds.transform.e -
                            ds.transform.b * ds.transform.d) / 10000.0
        classes = sorted(set(direct) | set(tiled))
        out_csv = WORK / "results.csv"
        with out_csv.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["class_value", "direct_pixel_count", "windowed_pixel_count",
                             "windowed_minus_direct_pixels", "direct_area_ha", "windowed_area_ha"])
            for cls in classes:
                a, b = direct.get(cls, 0), tiled.get(cls, 0)
                writer.writerow([cls, a, b, b-a, f"{a*pixel_area_ha:.4f}", f"{b*pixel_area_ha:.4f}"])

        total_direct, total_tiled = sum(direct.values()), sum(tiled.values())
        exact = direct == tiled
        note = f"""# Centre County land-cover histogram: implementation comparison

## Decision
Use the tiled/windowed implementation for routine production: it produces the same histogram while bounding working memory to one 512 × 512 tile (plus its mask). Keep the direct implementation as a simple reference/check for this county-scale job; its whole county bounding window is convenient and fast enough when memory is ample.

## Method and result
Both implementations read `landcover_pa.tif` and the unique `Centre`, Pennsylvania (`STATEFP=42`) polygon from `counties.geojson`, reproject the county to the raster CRS, and select pixels whose centers fall inside the polygon (`all_touched=False`). Raster nodata/masked cells are excluded. The direct version reads/masks the complete county bounding window once; the windowed version streams non-overlapping {CHUNK_SIZE} × {CHUNK_SIZE} tiles over that same window and accumulates class counts. A pixel area is computed from the raster affine transform ({pixel_area_ha:.4f} ha/pixel); CSV area fields are count × pixel area.

The two methods counted {total_direct:,} and {total_tiled:,} valid in-county pixels, respectively, across {len(classes)} classes. Per-class counts {"match exactly" if exact else "do not match"}; largest absolute class-count difference: {max((abs(direct.get(k, 0)-tiled.get(k, 0)) for k in set(direct)|set(tiled)), default=0):,}. `results.csv` contains class codes, counts, differences, and areas. The supplied raster has no class-name legend, so classes are reported as numeric raster values rather than guessed labels.

## Caveats
This is a raster-cell histogram, not an area-weighted vector land-cover estimate; boundary inclusion follows the stated pixel-center rule. Tiling reduces peak read/mask memory, with some additional loop overhead. Paths are resolved from `AGENT_DATA_DIR` and `AGENT_WORKSPACE`; rerun `analysis.py` to regenerate both deliverables.
"""
        (WORK / "decision_note.md").write_text(note, encoding="utf-8")
        print(f"classes={len(classes)} direct={total_direct} windowed={total_tiled} exact={exact} roi={int(roi.width)}x{int(roi.height)} tile={CHUNK_SIZE}")
        print(f"outputs: {out_csv} and {WORK / 'decision_note.md'}")

if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('wrote',os.path.getsize(os.path.join(ws,'analysis.py')))
