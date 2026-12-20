import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""King County 2024 PM2.5 vs nearby developed land.

Reads the supplied read-only CSV, GeoJSON and categorical land-cover GeoTIFF;
writes results.csv in AGENT_WORKSPACE (or beside this script if unset).
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import rasterio
from rasterio.warp import transform
from rasterio.features import geometry_mask, geometry_window
from shapely.geometry import Point, shape

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)

# Study frame: records reported in King County, WA, in calendar 2024.
df = pd.read_csv(DATA / "pm25_daily.csv")
df["date"] = pd.to_datetime(df["date_local"], errors="coerce")
df = df[(df["state_fips"] == 53) & (df["county_fips"] == 33) &
        (df["date"].dt.year == 2024)].copy()
if df.empty:
    raise RuntimeError("No 2024 King County PM2.5 records found")

# Use daily 24-hour block averages, not the co-reported 1-hour averages (which
# would duplicate days). Select the POC with most block-average days per site.
blk = df[(df["sample_duration"] == "24-HR BLK AVG") &
         np.isfinite(df["pm25_daily_mean"])].copy()
if blk.empty:
    raise RuntimeError("No 24-HR BLK AVG records available")
counts = blk.groupby(["site_num", "poc"]).size().rename("n").reset_index()
counts = counts.sort_values(["site_num", "n", "poc"], ascending=[True, False, True])
selected_poc = counts.drop_duplicates("site_num").set_index("site_num")["poc"].to_dict()
blk = blk[blk.apply(lambda r: selected_poc[r["site_num"]] == r["poc"], axis=1)]
# One daily value per site. If records repeat within a site-date, average them.
daily = (blk.groupby(["site_num", "date"], as_index=False)
         .agg(pm25_daily_mean=("pm25_daily_mean", "mean")))
site_means = daily.groupby("site_num")["pm25_daily_mean"].mean()
wide = daily.pivot(index="date", columns="site_num", values="pm25_daily_mean")
common = wide.dropna(axis=0, how="any")
common_means = common.mean(axis=0)

# Verify monitor points fall within the supplied King County polygon.
import json
with open(DATA / "counties.geojson", encoding="utf-8") as f:
    counties = json.load(f)
king_features = [ft for ft in counties["features"]
                 if ft["properties"].get("GEOID") == "53033"]
if len(king_features) != 1:
    raise RuntimeError("Could not uniquely identify King County (GEOID 53033)")
king = shape(king_features[0]["geometry"])

# Supplied raster uses EPSG:5070, a suitable projected/equal-area CRS for fixed
# circular buffers. Codes 21-24 are treated as developed (standard NLCD codes).
radii = (500, 1000, 2000)
rows = []
with rasterio.open(DATA / "landcover_wa.tif") as src:
    if src.crs is None:
        raise RuntimeError("Land-cover raster has no CRS")
    for site in sorted(daily["site_num"].unique()):
        meta = df[df["site_num"] == site].iloc[0]
        lon, lat = float(meta["longitude"]), float(meta["latitude"])
        if not king.covers(Point(lon, lat)):
            raise RuntimeError(f"Monitor {site} is outside King County polygon")
        valid_site = df[df["site_num"] == site]
        poc = int(selected_poc[site])
        site_daily = daily[daily["site_num"] == site]
        n_days = int(site_daily["date"].nunique())
        rec = {
            "site_num": int(site), "poc_used": poc,
            "latitude": lat, "longitude": lon,
            "pm25_mean_ug_m3": float(site_means.loc[site]),
            "pm25_mean_common_dates_ug_m3": float(common_means.loc[site]),
            "daily_values_n": n_days,
            "calendar_days_supported_pct": 100.0*n_days/366,
            "common_dates_n": int(len(common)),
        }
        x, y = transform("EPSG:4326", src.crs, [lon], [lat])
        for radius in radii:
            circle = Point(x[0], y[0]).buffer(radius)
            window = geometry_window(src, [circle.__geo_interface__])
            arr = src.read(1, window=window)
            mask = geometry_mask([circle.__geo_interface__], out_shape=arr.shape,
                                 transform=src.window_transform(window), invert=True)
            vals = arr[mask]
            vals = vals[vals != src.nodata] if src.nodata is not None else vals
            if vals.size == 0:
                raise RuntimeError(f"No valid raster pixels in {radius}m buffer at {site}")
            rec[f"developed_share_pct_{radius}m"] = float(100*np.isin(vals, [21,22,23,24]).mean())
            rec[f"valid_raster_pixels_{radius}m"] = int(vals.size)
        rows.append(rec)

out = pd.DataFrame(rows).sort_values("site_num")
out.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print(f"Wrote {OUT / 'results.csv'}; {len(out)} sites; "
      f"{len(common)} dates common to all sites")
'''
open(os.path.join(W,'analysis.py'),'w').write(script)
print('wrote analysis.py',len(script))