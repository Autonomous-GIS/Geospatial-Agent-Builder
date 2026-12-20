#!/usr/bin/env python3
"""Site-level King County 2024 PM2.5 / developed-cover comparison.
Inputs are read-only files in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import from_bounds, Window
import math
from pyproj import Transformer
from shapely.geometry import shape, Point

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
CSV = DATA / "pm25_daily.csv"
RASTER = DATA / "landcover_wa.tif"
COUNTIES = DATA / "counties.geojson"
RADII_M = (500, 1000, 2000, 5000)
DEVELOPED = (21, 22, 23, 24)  # NLCD-style developed classes; all intensities

# Restrict to King County, 2024, and comparable daily (24-hour block-average) records.
chunks = []
for chunk in pd.read_csv(CSV, chunksize=500_000):
    keep = ((chunk["state_fips"] == 53) & (chunk["county_fips"] == 33)
            & chunk["date_local"].astype(str).str.startswith("2024")
            & (chunk["sample_duration"] == "24-HR BLK AVG"))
    if keep.any():
        chunks.append(chunk.loc[keep, ["site_num", "poc", "latitude", "longitude",
                                      "date_local", "pm25_daily_mean", "units",
                                      "sample_duration"]])
if not chunks:
    raise ValueError("No matching King County 2024 24-HR BLK AVG records")
obs = pd.concat(chunks, ignore_index=True)
if obs["units"].nunique() != 1 or obs["units"].iloc[0] != "Micrograms/cubic meter (LC)":
    raise ValueError("Unexpected or inconsistent concentration units")
if obs["sample_duration"].nunique() != 1:
    raise ValueError("Unexpected sample duration mix")
# A site-day is the geographic inferential unit; guard against duplicate rows.
if obs.duplicated(["site_num", "date_local"]).any():
    raise ValueError("Duplicate site-day among selected daily block averages")
obs["date_local"] = pd.to_datetime(obs["date_local"])
expected = 366
site = (obs.groupby("site_num", as_index=False)
        .agg(latitude=("latitude", "first"), longitude=("longitude", "first"),
             monitor_days=("date_local", "nunique"), pm25_mean_ug_m3=("pm25_daily_mean", "mean"),
             pm25_sd_daily_ug_m3=("pm25_daily_mean", "std"),
             first_date=("date_local", "min"), last_date=("date_local", "max"),
             pocs=("poc", lambda s: ";".join(map(str, sorted(set(s)))))))
site["coverage_fraction"] = site["monitor_days"] / expected
common_dates = set.intersection(*(set(g["date_local"]) for _, g in obs.groupby("site_num")))
common = (obs[obs["date_local"].isin(common_dates)].groupby("site_num")["pm25_daily_mean"].mean())
site["all_site_common_days"] = len(common_dates)
site["pm25_mean_common_days_ug_m3"] = site["site_num"].map(common)

# Verify coordinates lie in the supplied King County boundary (GeoJSON is lon/lat).
import json
with open(COUNTIES, encoding="utf-8") as f:
    geo = json.load(f)
feature = next(x for x in geo["features"] if x["properties"].get("GEOID") == "53033")
king = shape(feature["geometry"])
if not all(king.covers(Point(float(r.longitude), float(r.latitude))) for r in site.itertuples()):
    raise ValueError("A selected monitor coordinate is outside supplied King County geometry")

# Project monitor coordinates into the land-cover raster's equal-area metre CRS.
with rasterio.open(RASTER) as ds:
    if ds.crs is None or ds.crs.to_epsg() != 5070:
        raise ValueError(f"Expected EPSG:5070 raster, found {ds.crs}")
    to_raster = Transformer.from_crs("EPSG:4326", ds.crs, always_xy=True)
    recs = []
    for r in site.itertuples():
        x, y = to_raster.transform(float(r.longitude), float(r.latitude))
        for radius in RADII_M:
            raw = from_bounds(x-radius, y-radius, x+radius, y+radius, ds.transform)
            # Expand to full integer-cell bounds so rounding cannot clip circle-edge pixels.
            c0, r0 = math.floor(raw.col_off), math.floor(raw.row_off)
            c1 = math.ceil(raw.col_off + raw.width)
            r1 = math.ceil(raw.row_off + raw.height)
            win = Window(c0, r0, c1-c0, r1-r0)
            a = ds.read(1, window=win, boundless=True, fill_value=0)
            t = ds.window_transform(win)
            rows, cols = np.indices(a.shape)
            # Pixel-center inclusion within a circular neighborhood; class 0 is NoData.
            xx = t.c + (cols + 0.5) * t.a + (rows + 0.5) * t.b
            yy = t.f + (cols + 0.5) * t.d + (rows + 0.5) * t.e
            inside = (xx-x)**2 + (yy-y)**2 <= radius**2
            vals = a[inside]
            vals = vals[vals != 0]
            if vals.size == 0:
                raise ValueError(f"No valid raster cells for site {r.site_num}, {radius}m")
            dev = np.isin(vals, DEVELOPED)
            recs.append({"site_num": int(r.site_num), "radius_m": radius,
                         "developed_share": float(dev.mean()), "developed_cells": int(dev.sum()),
                         "valid_landcover_cells": int(vals.size),
                         "landcover_nodata_cells_in_circle": int(inside.sum()-vals.size)})
land = pd.DataFrame(recs)
res = land.merge(site, on="site_num", validate="many_to_one")
# Site-level descriptive associations; four sites are the N, not daily records.
for radius, ix in res.groupby("radius_m").groups.items():
    z = res.loc[ix].sort_values("site_num")
    x = z["developed_share"].to_numpy()
    y = z["pm25_mean_ug_m3"].to_numpy()
    r = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else np.nan
    xc = z["developed_share"].to_numpy()
    yc = z["pm25_mean_common_days_ug_m3"].to_numpy()
    rc = float(np.corrcoef(xc, yc)[0, 1]) if np.std(xc) > 0 and np.std(yc) > 0 else np.nan
    rs = float(pd.Series(x).rank().corr(pd.Series(y).rank()))
    res.loc[ix, "pearson_r_across_4_sites"] = r
    res.loc[ix, "spearman_rho_across_4_sites"] = rs
    res.loc[ix, "pearson_r_common_days_across_4_sites"] = rc
res = res.sort_values(["radius_m", "site_num"])
res.to_csv(OUT / "results.csv", index=False, float_format="%.6f", date_format="%Y-%m-%d")
print(f"Wrote {OUT / 'results.csv'}: {len(res)} rows; {len(site)} sites; {len(obs)} daily records; {len(common_dates)} shared dates")
