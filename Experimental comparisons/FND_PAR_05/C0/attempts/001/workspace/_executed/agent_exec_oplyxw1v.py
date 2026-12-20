import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Estimate developed land on steep terrain in King County, WA.

Inputs are read-only GeoJSON county boundaries, an elevation GeoTIFF and a
land-cover GeoTIFF under AGENT_DATA_DIR. Outputs results.csv beside this file.
"""
import os, json, csv
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import from_bounds, Window
from rasterio.warp import reproject, Resampling
from rasterio.features import geometry_mask
from scipy.ndimage import convolve
from shapely.geometry import shape, mapping, box
from shapely.ops import transform as geom_transform
from pyproj import Transformer

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
COUNTY_FILE = DATA / "counties.geojson"
DEM_FILE = DATA / "elevation_wa.tif"
LC_FILE = DATA / "landcover_wa.tif"
THRESHOLDS = (15.0, 30.0)  # percent rise; 100*tan(angle)
DEVELOPED_CODES = (21, 22, 23, 24)  # developed open space through high intensity
PIXEL_KM2 = 30.0 * 30.0 / 1_000_000.0  # EPSG:5070 equal-area grid

with COUNTY_FILE.open() as f:
    features = json.load(f)["features"]
king = next(ft for ft in features if ft["properties"].get("GEOID") == "53033")
county_ll = shape(king["geometry"])
to_grid = Transformer.from_crs("EPSG:4326", "EPSG:5070", always_xy=True).transform
county = geom_transform(to_grid, county_ll)

with rasterio.open(LC_FILE) as lc:
    raw = from_bounds(*county.bounds, transform=lc.transform)
    raw = raw.round_offsets().round_lengths()
    c0, r0 = max(0, int(raw.col_off)), max(0, int(raw.row_off))
    c1 = min(lc.width, int(raw.col_off + raw.width))
    r1 = min(lc.height, int(raw.row_off + raw.height))
    win = Window(c0, r0, c1-c0, r1-r0)
    cover = lc.read(1, window=win)
    grid_transform = lc.window_transform(win)
    county_mask = geometry_mask([mapping(county)], out_shape=cover.shape,
                                transform=grid_transform, invert=True,
                                all_touched=False)

    # Resample DEM to the land-cover pixel grid before computing terrain slope.
    nodata = -9999.0
    elev = np.full(cover.shape, nodata, dtype=np.float32)
    with rasterio.open(DEM_FILE) as dem:
        reproject(source=rasterio.band(dem, 1), destination=elev,
                  src_transform=dem.transform, src_crs=dem.crs,
                  src_nodata=dem.nodata, dst_transform=grid_transform,
                  dst_crs=lc.crs, dst_nodata=nodata,
                  resampling=Resampling.bilinear)

    elev_valid = elev != nodata
    # Horn 3x3 finite-difference slope; require a full valid elevation stencil.
    stencil = convolve(elev_valid.astype(np.uint8), np.ones((3, 3), np.uint8),
                       mode="constant", cval=0)
    z = np.where(elev_valid, elev, 0.0)
    dx_kernel = np.array([[-1,0,1],[-2,0,2],[-1,0,1]], dtype=np.float32) / 240.0
    dy_kernel = np.array([[1,2,1],[0,0,0],[-1,-2,-1]], dtype=np.float32) / 240.0
    dzdx = convolve(z, dx_kernel, mode="nearest")
    dzdy = convolve(z, dy_kernel, mode="nearest")
    slope_pct = np.hypot(dzdx, dzdy) * 100.0
    slope_valid = (stencil == 9)

    lc_valid = county_mask & (cover != 0)
    terrain_valid = county_mask & elev_valid
    usable = county_mask & (cover != 0) & slope_valid
    developed = usable & np.isin(cover, DEVELOPED_CODES)
    county_n = int(county_mask.sum())
    lc_n = int(lc_valid.sum())
    elev_n = int(terrain_valid.sum())
    slope_n = int(usable.sum())
    developed_all_lc = county_mask & (cover != 0) & np.isin(cover, DEVELOPED_CODES)
    dev_lc_n = int(developed_all_lc.sum())
    west_geom = county_ll.intersection(box(-125, 40, -121.8, 50))
    east_geom = county_ll.intersection(box(-121.8, 40, -116, 50))
    west = geometry_mask([mapping(geom_transform(to_grid, west_geom))],
                         out_shape=cover.shape, transform=grid_transform,
                         invert=True, all_touched=False) & developed
    east = geometry_mask([mapping(geom_transform(to_grid, east_geom))],
                         out_shape=cover.shape, transform=grid_transform,
                         invert=True, all_touched=False) & developed

    rows = []
    for threshold in THRESHOLDS:
        steep = developed & (slope_pct >= threshold)
        west_steep = west & (slope_pct >= threshold)
        east_steep = east & (slope_pct >= threshold)
        ndev = int(developed.sum())
        nsteep = int(steep.sum())
        rows.append({
            "slope_threshold_percent_rise": threshold,
            "equivalent_slope_degrees": float(np.degrees(np.arctan(threshold/100.0))),
            "county_area_km2_rasterized": county_n * PIXEL_KM2,
            "landcover_usable_county_pct": 100.0 * lc_n / county_n if county_n else 0,
            "elevation_usable_county_pct": 100.0 * elev_n / county_n if county_n else 0,
            "slope_usable_county_pct": 100.0 * slope_n / county_n if county_n else 0,
            "developed_land_area_km2_joint_usable": ndev * PIXEL_KM2,
            "developed_coverage_by_slope_pct": 100.0 * ndev / dev_lc_n if dev_lc_n else 0,
            "developed_on_steep_area_km2": nsteep * PIXEL_KM2,
            "developed_share_on_steep_pct": 100.0 * nsteep / ndev if ndev else 0,
            "steep_developed_area_west_of_lon_121_8W_km2": int(west_steep.sum()) * PIXEL_KM2,
            "steep_developed_area_east_of_lon_121_8W_km2": int(east_steep.sum()) * PIXEL_KM2,
            "share_steep_development_east_of_lon_121_8W_pct":
                100.0 * int(east_steep.sum()) / nsteep if nsteep else 0,
            "county_pixels": county_n,
            "landcover_usable_pixels": lc_n,
            "elevation_usable_pixels": elev_n,
            "slope_usable_pixels": slope_n,
            "developed_pixels_joint_usable": ndev,
            "developed_pixels_landcover_only": dev_lc_n,
        })

out_file = OUT / "results.csv"
with out_file.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {out_file}")
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('saved')