import os, textwrap, subprocess, sys
workspace=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare developed land near S1100/S1200 roads in Centre County, PA.

Inputs are read-only under AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
Uses pixel-center inclusion for county and 1-km road buffers.
"""
import os
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
from shapely.geometry import mapping
from shapely.ops import unary_union
import csv

DATA = os.environ["AGENT_DATA_DIR"]
OUT = os.environ["AGENT_WORKSPACE"]
COUNTY_ID = "42027"  # Centre County, Pennsylvania
ROAD_CLASSES = {"S1100", "S1200"}
BUFFER_M = 1000.0
# Standard NLCD categorical codes for developed land (open space through high intensity).
DEVELOPED_CODES = {21, 22, 23, 24}

county = gpd.read_file(os.path.join(DATA, "counties.geojson"))
county = county.loc[county["GEOID"].astype(str) == COUNTY_ID]
if len(county) != 1:
    raise ValueError(f"Expected one county GEOID {COUNTY_ID}; found {len(county)}")
with rasterio.open(os.path.join(DATA, "landcover_pa.tif")) as src:
    if src.crs is None or src.crs.to_epsg() != 5070:
        raise ValueError(f"Expected landcover in EPSG:5070; got {src.crs}")
    county_geom = county.to_crs(src.crs).geometry.iloc[0]
    # Attribute filter avoids loading all Pennsylvania road features.
    roads = gpd.read_file(os.path.join(DATA, "roads_pa.gpkg"), where=f"county_geoid = '{COUNTY_ID}'")
    roads = roads.loc[roads["MTFCC"].isin(ROAD_CLASSES)].to_crs(src.crs)
    if roads.empty:
        raise ValueError("No S1100/S1200 road features found for Centre County")
    road_buffer = unary_union([g.buffer(BUFFER_M) for g in roads.geometry
                               if g is not None and not g.is_empty])

    # Read only the county's raster window (inputs can be large).
    win = from_bounds(*county_geom.bounds, transform=src.transform).round_offsets().round_lengths()
    win = win.intersection(Window(0, 0, src.width, src.height))
    transform = src.window_transform(win)
    landcover = src.read(1, window=win)
    county_pixels = geometry_mask([mapping(county_geom)], out_shape=landcover.shape,
                                  transform=transform, invert=True, all_touched=False)
    near_pixels = geometry_mask([mapping(road_buffer)], out_shape=landcover.shape,
                                 transform=transform, invert=True, all_touched=False)
    valid = county_pixels & (landcover != src.nodata)
    developed = np.isin(landcover, list(DEVELOPED_CODES))
    groups = [("within_1km", valid & near_pixels),
              ("elsewhere", valid & ~near_pixels)]
    pixel_area_m2 = abs(transform.a * transform.e - transform.b * transform.d)

    rows = []
    for name, mask in groups:
        n = int(mask.sum())
        d = int((mask & developed).sum())
        if n == 0:
            raise ValueError(f"No valid pixels for group {name}")
        rows.append({
            "group": name,
            "valid_pixel_count": n,
            "area_km2": n * pixel_area_m2 / 1_000_000,
            "developed_pixel_count": d,
            "developed_area_km2": d * pixel_area_m2 / 1_000_000,
            "developed_share_pct": d / n * 100,
        })

outpath = os.path.join(OUT, "results.csv")
with open(outpath, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {outpath}")
for r in rows:
    print(r)
'''
open(os.path.join(workspace,'analysis.py'),'w').write(script)
res=subprocess.run([sys.executable,os.path.join(workspace,'analysis.py')],capture_output=True,text=True)
print('exit',res.returncode,'stdout',res.stdout,'stderr',res.stderr)
