import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Summarize and map 2024 Pennsylvania PM2.5 daily monitor observations.

Inputs: pm25_daily.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: map.png and map_data.csv in AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from shapely.geometry import shape, Point

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

# Stream the large source; retain only rows needed for PA in calendar 2024.
chunks = []
for chunk in pd.read_csv(DATA / "pm25_daily.csv", chunksize=100_000):
    dates = pd.to_datetime(chunk["date_local"], errors="coerce")
    keep = (chunk["state_fips"].eq(42) & dates.dt.year.eq(2024))
    if keep.any():
        x = chunk.loc[keep].copy()
        x["date_local"] = dates.loc[keep].dt.strftime("%Y-%m-%d")
        chunks.append(x)
if not chunks:
    raise ValueError("No Pennsylvania 2024 records found")
raw = pd.concat(chunks, ignore_index=True)
raw["county_fips"] = raw["county_fips"].astype(int).astype(str).str.zfill(3)
raw["site_num"] = raw["site_num"].astype(int).astype(str).str.zfill(4)
raw["poc"] = raw["poc"].astype(int)
raw["site_id"] = raw["county_fips"] + "-" + raw["site_num"]
raw["daily_mean"] = pd.to_numeric(raw["pm25_daily_mean"], errors="coerce")
raw = raw.dropna(subset=["daily_mean", "latitude", "longitude"])

# For identical site/POC/date records, 1-HOUR is the less-rounded reported
# daily mean; retain it instead of its paired 24-HR BLK AVG. Keep all other
# monitor-day records (including independent POCs and 24 HOUR samples).
priority = {"1 HOUR": 0, "24 HOUR": 1, "24-HR BLK AVG": 2}
raw["duration_priority"] = raw["sample_duration"].map(priority).fillna(3)
key = ["site_id", "poc", "date_local"]
raw = raw.sort_values([*key, "duration_priority"])
monitor_day = raw.drop_duplicates(key, keep="first").copy()

# Average distinct monitor readings within each location-day first, then give
# each observed calendar day equal weight in its site's annual summary.
site_day = (monitor_day.groupby(["site_id", "date_local"], as_index=False)
            .agg(site_day_pm25=("daily_mean", "mean"),
                 monitor_day_readings=("daily_mean", "size")))

# County polygons are supplied as GeoJSON in longitude/latitude coordinates.
with open(DATA / "counties.geojson", encoding="utf-8") as f:
    gj = json.load(f)
pa_features = [ft for ft in gj["features"]
               if str(ft["properties"].get("STATEFP", "")).zfill(2) == "42"]
if len(pa_features) != 67:
    raise AssertionError(f"Expected 67 Pennsylvania counties, found {len(pa_features)}")
counties = {str(ft["properties"]["COUNTYFP"]).zfill(3): ft for ft in pa_features}
county_shapes = {code: shape(ft["geometry"]) for code, ft in counties.items()}

# The daily source repeats site coordinates; require one stable coordinate per
# reported site and audit the reported county against geometric containment.
locs = raw.groupby("site_id", as_index=False).agg(
    county_fips=("county_fips", "first"), site_num=("site_num", "first"),
    latitude=("latitude", "first"), longitude=("longitude", "first"),
    coord_lat_n=("latitude", "nunique"), coord_lon_n=("longitude", "nunique"))
if ((locs.coord_lat_n != 1) | (locs.coord_lon_n != 1)).any():
    raise AssertionError("A site has inconsistent reported coordinates")
locs["county_name"] = locs.county_fips.map(lambda c: counties.get(c, {}).get("properties", {}).get("NAME", "UNKNOWN"))
def spatial_county(row):
    pt = Point(float(row.longitude), float(row.latitude))
    hits = [code for code, geom in county_shapes.items() if geom.covers(pt)]
    # If a point lies exactly on a boundary, record all containing counties;
    # none in this input are expected to be ambiguous.
    return "|".join(sorted(hits))
locs["spatial_county_fips"] = locs.apply(spatial_county, axis=1)
locs["county_match"] = locs.apply(lambda r: r.county_fips in r.spatial_county_fips.split("|"), axis=1)

summ = site_day.groupby("site_id", as_index=False).agg(
    daily_mean_pm25=("site_day_pm25", "mean"),
    median_site_day_pm25=("site_day_pm25", "median"),
    min_site_day_pm25=("site_day_pm25", "min"),
    max_site_day_pm25=("site_day_pm25", "max"),
    observed_days=("date_local", "nunique"),
    site_day_readings=("monitor_day_readings", "sum"))
summ = summ.merge(locs.drop(columns=["coord_lat_n", "coord_lon_n"]), on="site_id", validate="one_to_one")
pocs = monitor_day.groupby("site_id").poc.nunique().rename("poc_count")
summ = summ.merge(pocs, on="site_id", validate="one_to_one")
# Annual mean is computed over unique observed site-days, not all raw rows.
# File order, site coordinates and county codes are preserved in output.
cols = ["site_id", "county_fips", "county_name", "spatial_county_fips", "county_match",
        "site_num", "latitude", "longitude", "daily_mean_pm25", "median_site_day_pm25",
        "min_site_day_pm25", "max_site_day_pm25", "observed_days", "poc_count", "site_day_readings"]
summ = summ[cols].sort_values(["county_fips", "site_num"])
summ.to_csv(OUT / "map_data.csv", index=False, float_format="%.6f")

# High-quality state county choropleth backdrop (administrative outline only),
# with one graduated-color point for each distinct county/site identifier.
fig = plt.figure(figsize=(14, 10), facecolor="white")
ax = fig.add_axes([0.04, 0.08, 0.68, 0.84])
for ft in pa_features:
    geom = shape(ft["geometry"])
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    for poly in polys:
        x, y = poly.exterior.xy
        ax.fill(x, y, color="#f2f4f6", zorder=0)
        ax.plot(x, y, color="#9aa6b2", linewidth=0.48, zorder=1)
        for ring in poly.interiors:
            ix, iy = ring.xy
            ax.fill(ix, iy, color="white", zorder=0)

norm = Normalize(vmin=0, vmax=max(15, float(np.ceil(summ.daily_mean_pm25.max()))))
cmap = plt.get_cmap("YlOrRd")
pts = ax.scatter(summ.longitude, summ.latitude, c=summ.daily_mean_pm25,
                 cmap=cmap, norm=norm, s=62, edgecolors="#202b35", linewidths=0.65,
                 zorder=3, alpha=0.96)
minx = min(shape(ft["geometry"]).bounds[0] for ft in pa_features)
miny = min(shape(ft["geometry"]).bounds[1] for ft in pa_features)
maxx = max(shape(ft["geometry"]).bounds[2] for ft in pa_features)
maxy = max(shape(ft["geometry"]).bounds[3] for ft in pa_features)
ax.set_xlim(minx - .12, maxx + .12); ax.set_ylim(miny - .10, maxy + .10)
ax.set_aspect("equal", adjustable="box")
ax.set_axis_off()
ax.set_title("Pennsylvania PM₂.₅ monitoring-site summaries | 2024",
             loc="left", fontsize=18, fontweight="bold", pad=14)
ax.text(0.01, 0.985, "One point per reported county + site number; color = mean daily PM₂.₅ (µg/m³)",
        transform=ax.transAxes, va="top", ha="left", fontsize=10, color="#344454")

# Legend and coverage summary in right rail.
rail = fig.add_axes([0.755, 0.61, 0.22, 0.28]); rail.axis("off")
rail.text(0, 1.00, f"{len(summ)} sites  |  {summ.county_fips.nunique()} counties",
          fontsize=13, fontweight="bold", va="top", color="#23313d")
rail.text(0, .82, f"{len(raw):,} source rows → {len(monitor_day):,} unique site/POC-days\n"
          f"{len(site_day):,} site-days after averaging POCs\n"
          f"Observed days/site: {summ.observed_days.min()}–{summ.observed_days.max()} of 366",
          fontsize=10, va="top", linespacing=1.55, color="#344454")
cbax = fig.add_axes([0.77, 0.50, 0.19, 0.035])
cb = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), cax=cbax, orientation="horizontal")
cb.set_label("Mean daily concentration (µg/m³)", fontsize=9, labelpad=5)
cb.ax.tick_params(labelsize=8)

# Insets make two dense metropolitan clusters easier to see; same scale and
# points, not additional site counts.
for bounds, title, rect in [((-80.65, 39.75, -78.85, 41.05), "Southwest", [0.755, 0.30, 0.22, 0.15]),
                            ((-76.05, 39.55, -74.55, 40.55), "Southeast", [0.755, 0.105, 0.22, 0.15])]:
    iax = fig.add_axes(rect)
    for ft in pa_features:
        geom = shape(ft["geometry"])
        if geom.intersects(__import__("shapely.geometry", fromlist=["box"]).box(*bounds)):
            polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
            for poly in polys:
                x, y = poly.exterior.xy
                iax.fill(x, y, color="#f2f4f6", zorder=0)
                iax.plot(x, y, color="#9aa6b2", linewidth=.4, zorder=1)
    iax.scatter(summ.longitude, summ.latitude, c=summ.daily_mean_pm25, cmap=cmap, norm=norm,
                s=31, edgecolors="#202b35", linewidths=.45, zorder=3)
    iax.set_xlim(bounds[0], bounds[2]); iax.set_ylim(bounds[1], bounds[3])
    iax.set_aspect("equal", adjustable="box"); iax.set_xticks([]); iax.set_yticks([])
    iax.set_title(title, fontsize=9, loc="left", pad=2)
    for sp in iax.spines.values(): sp.set_color("#8795a1"); sp.set_linewidth(.7)

fig.text(.04, .025,
         "County boundaries are for orientation, not exposure surfaces. No interpolation; site means are not county or population averages.\n"
         "Source: supplied 2024 daily observations and county GeoJSON. Annual means use observed days only; see decision_note.md.",
         fontsize=8.5, color="#465461", va="bottom")
fig.savefig(OUT / "map.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close(fig)

# Validation: source IDs/coordinates stable; all coordinates fall in Pennsylvania
# and within the county asserted in the daily source; output is one row per site.
assert len(summ) == raw.site_id.nunique() == 50, (len(summ), raw.site_id.nunique())
assert summ.site_id.is_unique
assert summ.county_match.all(), summ.loc[~summ.county_match, ["site_id", "county_fips", "spatial_county_fips"]]
assert summ.spatial_county_fips.str.len().gt(0).all()
assert summ.observed_days.between(1, 366).all()
assert summ.daily_mean_pm25.between(0, 100).all()
print(f"Validated: {len(summ)} sites, {summ.county_fips.nunique()} counties; all coordinates match reported county polygons.")
print(f"Raw rows {len(raw):,}; deduplicated site/POC-days {len(monitor_day):,}; site-days {len(site_day):,}; "
      f"county checks {int(summ.county_match.sum())}/{len(summ)}.")
print(f"Observed days {summ.observed_days.min()}–{summ.observed_days.max()}; "
      f"site means {summ.daily_mean_pm25.min():.2f}–{summ.daily_mean_pm25.max():.2f} µg/m³.")
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py',len(script))