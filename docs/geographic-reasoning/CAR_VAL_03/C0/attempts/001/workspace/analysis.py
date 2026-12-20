#!/usr/bin/env python3
"""Map 2024 daily-observation completeness at King County, WA PM2.5 sites."""
from pathlib import Path
import os, json
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, Patch, Rectangle
from matplotlib.lines import Line2D
from pyproj import Transformer

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parents[1] / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)

records = pd.read_csv(DATA / "pm25_daily.csv", dtype={"state_fips": int, "county_fips": int})
records["date_local"] = pd.to_datetime(records["date_local"], errors="coerce")
# Physical monitor = state/county/site number. POC denotes a sampler/channel at a
# site, not a separate physical location; deduplicate all POCs by local calendar day.
king = records[(records.state_fips == 53) & (records.county_fips == 33)].copy()
king["site_num"] = king["site_num"].astype(str)

# Use every physical site represented in the source, including historically recorded
# sites with no valid 2024 day (they receive zero coverage rather than disappearing).
locations = king.groupby("site_num", as_index=False).agg(
    latitude=("latitude", "first"), longitude=("longitude", "first"),
    pocs_recorded=("poc", "nunique"))
# Fail rather than silently use a potentially inconsistent site coordinate.
coord_check = king.groupby("site_num")[["latitude", "longitude"]].nunique()
if (coord_check > 1).any().any():
    raise ValueError("A physical site has changing coordinates; review site identity.")
valid = king[(king.date_local.dt.year == 2024) & king.pm25_daily_mean.notna()]
days = (valid.groupby("site_num").date_local.nunique().rename("observed_days"))
result = locations.merge(days, on="site_num", how="left")
result["observed_days"] = result.observed_days.fillna(0).astype(int)
result["days_in_year"] = 366
result["coverage_pct"] = 100 * result.observed_days / result.days_in_year
bins = [-0.000001, 25, 75, 100.000001]
labels = ["<25%", "25–<75%", "≥75%"]
result["coverage_class"] = pd.cut(result.coverage_pct, bins=bins, labels=labels, right=False).astype(str)
result["coverage_class"] = result.coverage_class.replace("nan", "≥75%")
# Stable output order, and transparent attributes in the deliverable table.
result = result.sort_values("site_num", key=lambda s: s.astype(int)).reset_index(drop=True)
result = result[["site_num", "latitude", "longitude", "pocs_recorded", "observed_days", "days_in_year", "coverage_pct", "coverage_class"]]
result.to_csv(OUT / "map_data.csv", index=False, float_format="%.6f")

# Project county outline and station locations to UTM 10N for a legible local map.
transform = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
def xy(lon, lat): return transform.transform(lon, lat)
geo = json.loads((DATA / "counties.geojson").read_text())
feature = next(f for f in geo["features"] if f["properties"].get("GEOID") == "53033")
geom = feature["geometry"]
polygons = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
def exterior_xy(poly):
    ring = poly[0]
    return [xy(lon, lat) for lon, lat in ring]
projected = [exterior_xy(poly) for poly in polygons]
site_xy = [xy(lon, lat) for lon, lat in zip(result.longitude, result.latitude)]
result["easting"] = [p[0] for p in site_xy]
result["northing"] = [p[1] for p in site_xy]
colors = {"<25%": "#d73027", "25–<75%": "#fdae61", "≥75%": "#1a9850"}
fig, ax = plt.subplots(figsize=(10, 9), facecolor="white")
ax.set_facecolor("#f5f8fa")
for ring in projected:
    ax.add_patch(MplPolygon(ring, closed=True, facecolor="#e8edf0", edgecolor="#526574", linewidth=1.5, zorder=1))
for (_, row), (x, y) in zip(result.iterrows(), site_xy):
    ax.scatter(x, y, s=135, c=colors[row.coverage_class], edgecolor="white", linewidth=1.4, zorder=4)
# Label the isolated southern station in the overview.
for (_, row), (x, y) in zip(result.iterrows(), site_xy):
    if row.site_num == "2004":
        ax.annotate("Site 2004 · 0 days", (x, y), xytext=(8, -18), textcoords="offset points", fontsize=9,
                    color="#263746", bbox=dict(boxstyle="round,pad=.25", fc="white", ec="none", alpha=.88), zorder=5)
minx=min(p[0] for ring in projected for p in ring); maxx=max(p[0] for ring in projected for p in ring)
miny=min(p[1] for ring in projected for p in ring); maxy=max(p[1] for ring in projected for p in ring)
ax.set_xlim(minx-6000, maxx+6000); ax.set_ylim(miny-5000, maxy+5000)
ax.set_aspect("equal", adjustable="box")
ax.set_xlabel("Easting (UTM zone 10N, meters)", fontsize=10)
ax.set_ylabel("Northing (UTM zone 10N, meters)", fontsize=10)
ax.set_title("2024 PM₂.₅ observation completeness\nKing County, Washington", loc="left", fontsize=17, weight="bold", pad=16, color="#17324d")
ax.text(0.01, 0.985, "Unique calendar days with a recorded daily PM₂.₅ value ÷ 366 days",
        transform=ax.transAxes, ha="left", va="top", fontsize=9.5, color="#425466")
# Zoom inset for four Seattle-area sites.
inset = ax.inset_axes([0.57, 0.08, 0.39, 0.39])
inset.set_facecolor("white")
for ring in projected:
    inset.add_patch(MplPolygon(ring, closed=True, facecolor="#f0f3f5", edgecolor="#9aa8b2", linewidth=.55, zorder=1))
central = result[result.site_num != "2004"]
label_offsets = {"30": (10, 9), "57": (-10, -13), "69": (10, 8), "80": (10, 11)}
for _, row in central.iterrows():
    x, y = xy(row.longitude, row.latitude)
    inset.scatter(x, y, s=165, c=colors[row.coverage_class], edgecolor="white", linewidth=1.2, zorder=4)
    dx, dy = label_offsets[row.site_num]
    inset.annotate(f"{row.site_num}  {row.coverage_pct:.1f}%", (x, y), xytext=(dx, dy), textcoords="offset points",
                   ha="right" if dx < 0 else "left", fontsize=8.2, color="#1f3445",
                   bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#d8e0e5", alpha=.96),
                   arrowprops=dict(arrowstyle="-", color="#8293a0", lw=.65, shrinkA=2, shrinkB=5), zorder=5)
xs=[xy(r.longitude,r.latitude)[0] for _,r in central.iterrows()]; ys=[xy(r.longitude,r.latitude)[1] for _,r in central.iterrows()]
inset.set_xlim(min(xs)-1800,max(xs)+2100); inset.set_ylim(min(ys)-1900,max(ys)+2100)
inset.set_aspect("equal", adjustable="box"); inset.set_xticks([]); inset.set_yticks([])
inset.set_title("Seattle-area sites (zoom)", fontsize=9, loc="left", pad=4, color="#17324d")
for sp in inset.spines.values(): sp.set_edgecolor("#718391"); sp.set_linewidth(.8)
legend=[Line2D([0],[0],marker="o",color="none",markerfacecolor=colors[l],markeredgecolor="white",markersize=10,label=l) for l in labels]
ax.legend(handles=legend, title="Annual coverage", loc="lower left", frameon=True, framealpha=.97,
          facecolor="white", edgecolor="#d3dce2", fontsize=9, title_fontsize=9)
ax.text(0.99, 0.012, "Source: supplied PM₂.₅ daily records and county boundary. Site number identifies physical site.",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=7.7, color="#536573")
fig.subplots_adjust(left=.09, right=.97, top=.91, bottom=.07)
fig.savefig(OUT / "map.png", dpi=220, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"Wrote map.png and map_data.csv for {len(result)} sites; days={result.observed_days.tolist()}")
