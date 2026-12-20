from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Map 2024 daily PM2.5 observation completeness at King County, WA sites.

Reads pm25_daily.csv and counties.geojson from AGENT_DATA_DIR (read-only),
then writes map.png and map_data.csv to AGENT_WORKSPACE. See decision_note.md
for choices and limitations.
"""
from pathlib import Path
import os
import calendar
import pandas as pd
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
YEAR = 2024
EXPECTED = 366 if calendar.isleap(YEAR) else 365

# Source inventory spans 2023–24. Retain every King County monitor site seen
# in that inventory, including a previously recorded site with no 2024 rows.
df = pd.read_csv(DATA / "pm25_daily.csv", low_memory=False)
county = df.loc[(df["state_fips"] == 53) & (df["county_fips"] == 33)].copy()
if county.empty:
    raise ValueError("No source observations found for King County, WA (53/033).")
county["date_local"] = pd.to_datetime(county["date_local"], errors="coerce")

site_keys = ["state_fips", "county_fips", "site_num"]
site_info = (county.groupby(site_keys, as_index=False)
             .agg(latitude=("latitude", "median"), longitude=("longitude", "median"),
                  pocs_in_source=("poc", "nunique")))

# Daily completeness uses only daily-duration results; hourly rows are not
# counted as additional daily observations. A site-day counts once even when
# multiple POCs / daily-duration records report the same date.
valid_duration = county["sample_duration"].isin(["24 HOUR", "24-HR BLK AVG"])
valid_value = pd.to_numeric(county["pm25_daily_mean"], errors="coerce").map(np.isfinite)
in_year = county["date_local"].dt.year.eq(YEAR)
qual = county.loc[valid_duration & valid_value & in_year].copy()
counts = (qual.groupby(site_keys)["date_local"].nunique()
          .rename("observed_days").reset_index())

result = site_info.merge(counts, on=site_keys, how="left")
result["observed_days"] = result["observed_days"].fillna(0).astype(int)
result["expected_days"] = EXPECTED
result["completeness_pct"] = result["observed_days"] / EXPECTED * 100
result["coverage_class"] = pd.cut(
    result["completeness_pct"], bins=[-np.inf, 25, 75, np.inf],
    labels=["<25%", "25–under 75%", "≥75%"], right=False
).astype(str)
result["status"] = np.where(result["observed_days"].eq(0), "no qualifying 2024 daily records", "recorded")
result = result.rename(columns={"state_fips":"state_fips", "county_fips":"county_fips", "site_num":"site_num"})
result = result[["state_fips", "county_fips", "site_num", "latitude", "longitude",
                 "pocs_in_source", "observed_days", "expected_days", "completeness_pct",
                 "coverage_class", "status"]].sort_values("site_num")
result.to_csv(OUT / "map_data.csv", index=False, float_format="%.6f")

# County boundaries are supplied as GeoJSON longitude/latitude. Reproject for
# regional display. Draw King and its immediate polygon neighbors as context.
counties = gpd.read_file(DATA / "counties.geojson")
wa = counties.loc[counties["STATEFP"].astype(str).str.zfill(2).eq("53")].copy()
king = wa.loc[wa["GEOID"].astype(str).str.zfill(5).eq("53033")]
if king.empty:
    raise ValueError("King County (GEOID 53033) missing from counties.geojson")
king_geom = king.geometry.iloc[0]
neighbors = wa.loc[wa.geometry.touches(king_geom)]
context = pd.concat([neighbors, king]).drop_duplicates("GEOID")
map_crs = "EPSG:32610"  # UTM zone 10N, appropriate for King County
context = context.to_crs(map_crs)
king_map = context.loc[context["GEOID"].astype(str).str.zfill(5).eq("53033")]
other_map = context.loc[~context["GEOID"].astype(str).str.zfill(5).eq("53033")]
pts = gpd.GeoDataFrame(result.copy(), geometry=gpd.points_from_xy(result.longitude, result.latitude), crs="EPSG:4326").to_crs(map_crs)

colors = {"<25%":"#c43c39", "25–under 75%":"#e9a23b", "≥75%":"#197a78"}
fig, ax = plt.subplots(figsize=(10.8, 8.2))
other_map.plot(ax=ax, facecolor="#f1f3f2", edgecolor="#aab4b5", linewidth=0.8, zorder=1)
king_map.plot(ax=ax, facecolor="#e7efec", edgecolor="#40585a", linewidth=1.35, zorder=2)

for cls, grp in pts.groupby("coverage_class", observed=False):
    grp.plot(ax=ax, color=colors[cls], markersize=94, edgecolor="white", linewidth=1.25,
             zorder=5, label=cls)

# Leader labels keep the compact Seattle-area sites distinguishable.
# Offsets are presentation-only; markers remain at surveyed coordinates.
label_offsets = {
    30:(-9500, 9500), 57:(9500, 8500), 69:(9000, -9000),
    80:(-10500, -9000), 2004:(7500, -7000)
}
for _, row in pts.iterrows():
    x, y = row.geometry.x, row.geometry.y
    dx, dy = label_offsets.get(int(row.site_num), (6000, 6000))
    ax.annotate(f"Site {int(row.site_num)}", (x, y), xytext=(x+dx, y+dy),
                textcoords="data", fontsize=9, fontweight="bold", color="#243638",
                ha="left" if dx >= 0 else "right", va="center",
                arrowprops=dict(arrowstyle="-", color="#56696a", lw=0.8), zorder=6)

# County labels for context.
for _, row in other_map.iterrows():
    p = row.geometry.representative_point()
    name = row.get("NAME", "")
    ax.text(p.x, p.y, name, fontsize=8, color="#667577", ha="center", va="center", zorder=3)

# Main extent accommodates county neighbors and all sites.
minx, miny, maxx, maxy = context.total_bounds
ax.set_xlim(minx - 7000, maxx + 7000)
ax.set_ylim(miny - 7000, maxy + 7000)
ax.set_aspect("equal")
ax.set_axis_off()
ax.set_title("2024 PM₂.₅ observation completeness\nRecorded monitoring sites · King County, Washington",
             loc="left", fontsize=16, fontweight="bold", color="#203638", pad=15)
legend_handles = [Patch(facecolor=colors[c], edgecolor="white", label=c) for c in ["<25%", "25–under 75%", "≥75%"]]
ax.legend(handles=legend_handles, title="Annual coverage", loc="lower left", frameon=True,
          framealpha=0.97, facecolor="white", edgecolor="#d5dddd", fontsize=10,
          title_fontsize=10, borderpad=0.8)
# Scale bar (local projected CRS, meters).
bar_len = 20000
sx = minx + 11000; sy = miny + 9000
ax.plot([sx, sx+bar_len], [sy, sy], color="#263b3d", lw=3, solid_capstyle="butt", zorder=7)
ax.plot([sx, sx], [sy-700, sy+700], color="#263b3d", lw=1.2, zorder=7)
ax.plot([sx+bar_len, sx+bar_len], [sy-700, sy+700], color="#263b3d", lw=1.2, zorder=7)
ax.text(sx+bar_len/2, sy+1800, "20 km", fontsize=8.5, color="#263b3d", ha="center", va="bottom")
fig.text(0.02, 0.025,
         "Coverage = unique dates with a numeric 24-hour result ÷ 366 calendar days. "
         "Hourly-only records excluded; multi-POC dates counted once. Source inventory includes sites recorded in 2023–24.",
         fontsize=8.2, color="#44595b", ha="left", va="bottom", wrap=True)
fig.subplots_adjust(left=0.025, right=0.98, top=0.88, bottom=0.09)
fig.savefig(OUT / "map.png", dpi=220, facecolor="white")
plt.close(fig)

# Useful reproducibility / integrity checks.
assert len(result) == result["site_num"].nunique()
assert result["observed_days"].between(0, EXPECTED).all()
assert result["coverage_class"].notna().all()
assert set(result["coverage_class"]).issubset(set(colors))
assert (OUT / "map.png").stat().st_size > 10_000
print(f"Wrote {len(result)} sites; class totals: {result.coverage_class.value_counts().to_dict()}")
print(result[["site_num", "observed_days", "completeness_pct", "coverage_class"]].to_string(index=False))
'''
(w/'analysis.py').write_text(script)
print('written',len(script))