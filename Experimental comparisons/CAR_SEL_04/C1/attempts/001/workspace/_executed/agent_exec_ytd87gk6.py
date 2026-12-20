import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Create Centre County, PA reference map and mapped-feature count table.
Inputs in AGENT_DATA_DIR: roads_pa.gpkg, hospitals.csv, counties.geojson.
Outputs in AGENT_WORKSPACE: map.png, map_data.csv, decision_note.md.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

DATA = Path(os.environ.get("AGENT_DATA_DIR", "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
COUNTY_GEOID = "42027"  # Centre County, Pennsylvania
TARGET_CRS = "EPSG:32618"  # UTM zone 18N, suitable for this local/regional map

# Read only Centre County road features (GeoPackage attribute filter avoids loading all PA roads).
roads = gpd.read_file(DATA / "roads_pa.gpkg", where=f"county_geoid = '{COUNTY_GEOID}'")
counties = gpd.read_file(DATA / "counties.geojson")
county = counties.loc[counties["GEOID"].astype(str) == COUNTY_GEOID].copy()
if county.empty:
    raise ValueError("Centre County (GEOID 42027) not found in counties.geojson")
if roads.crs is None or counties.crs is None:
    raise ValueError("Road and county CRS must be defined")

# Include only the stated mapped categories: Census MTFCC S1100/S1200 major, S1400 local.
roads["MTFCC"] = roads["MTFCC"].astype("string")
major = roads.loc[roads.MTFCC.isin(["S1100", "S1200"])].copy()
local = roads.loc[roads.MTFCC.eq("S1400")].copy()

# Status and county FIPS are used together; point coordinates are longitude/latitude.
hospitals = pd.read_csv(DATA / "hospitals.csv")
hospitals["county_fips"] = pd.to_numeric(hospitals["county_fips"], errors="coerce")
hospitals["status_norm"] = hospitals["status"].astype("string").str.strip().str.upper()
open_h = hospitals.loc[(hospitals.county_fips == 42027) & (hospitals.status_norm == "OPEN")].copy()
open_h["latitude"] = pd.to_numeric(open_h["latitude"], errors="coerce")
open_h["longitude"] = pd.to_numeric(open_h["longitude"], errors="coerce")
open_h = open_h.dropna(subset=["latitude", "longitude"])
hospital_points = gpd.GeoDataFrame(
    open_h, geometry=gpd.points_from_xy(open_h.longitude, open_h.latitude), crs="EPSG:4326"
)

# Transform plotted layers to a local metric CRS.
county_p = county.to_crs(TARGET_CRS)
context_p = counties.to_crs(TARGET_CRS)
roads_p = roads.to_crs(TARGET_CRS)
major_p = major.to_crs(TARGET_CRS)
local_p = local.to_crs(TARGET_CRS)
hosp_p = hospital_points.to_crs(TARGET_CRS)

# Summary counts refer to source feature records selected for display, not unique named routes.
rows = [
    {"feature_category": "Major roads", "mtfcc_included": "S1100; S1200", "mapped_feature_count": int(len(major)),
     "definition": "Primary (S1100) and secondary (S1200) roads; feature records"},
    {"feature_category": "Local roads", "mtfcc_included": "S1400", "mapped_feature_count": int(len(local)),
     "definition": "Local neighborhood, rural, and city street roads; feature records"},
    {"feature_category": "Recorded OPEN hospitals", "mtfcc_included": "Not applicable", "mapped_feature_count": int(len(hosp_p)),
     "definition": "Hospital CSV records in county FIPS 42027 with status OPEN and valid coordinates"},
]
summary = pd.DataFrame(rows)
summary.to_csv(OUT / "map_data.csv", index=False)

# Cartographic layout
fig = plt.figure(figsize=(11, 9), facecolor="#fbfaf7")
ax = fig.add_axes([0.055, 0.085, 0.77, 0.80])
ax.set_facecolor("#f2f5f3")
# Quiet neighboring counties provide geographic context, but no external roads are implied.
context_p.plot(ax=ax, color="#f2f0e8", edgecolor="#d5d2c9", linewidth=0.55, zorder=0)
county_p.plot(ax=ax, color="#e8eee7", edgecolor="#546b62", linewidth=1.45, zorder=1)
# Dense local street fabric stays muted; major road hierarchy is stronger.
local_p.plot(ax=ax, color="#89968e", linewidth=0.33, alpha=0.80, zorder=2)
major_p.plot(ax=ax, color="#c56b32", linewidth=1.05, alpha=0.95, zorder=3)
if len(hosp_p):
    hosp_p.plot(ax=ax, color="#174f72", edgecolor="white", linewidth=1.0, markersize=62, zorder=5)

# Label OPEN facilities by recorded name/type; offset alternately to reduce collisions.
for i, (_, row) in enumerate(hosp_p.iterrows()):
    label = str(row.get("name", "Hospital"))
    typ = str(row.get("type", "")).replace("_", " ").title()
    label = label if not typ or typ == "Nan" else f"{label}\n{typ}"
    offsets = [(9, 9), (10, -24), (-10, 11), (10, 12)]
    dx, dy = offsets[i % len(offsets)]
    ax.annotate(label, (row.geometry.x, row.geometry.y), xytext=(dx, dy),
                textcoords="offset points", fontsize=7.3, color="#163b50",
                ha="left" if dx > 0 else "right", va="bottom",
                bbox=dict(boxstyle="round,pad=0.22", fc="#fbfaf7", ec="none", alpha=0.88), zorder=6)

xmin, ymin, xmax, ymax = county_p.total_bounds
padx, pady = (xmax-xmin)*0.075, (ymax-ymin)*0.075
ax.set_xlim(xmin-padx, xmax+padx); ax.set_ylim(ymin-pady, ymax+pady)
ax.set_aspect("equal", adjustable="box")
ax.set_axis_off()

fig.text(0.06, 0.955, "CENTRE COUNTY  |  PENNSYLVANIA", fontsize=17, weight="bold", color="#203b35")
fig.text(0.06, 0.922, "Recorded OPEN hospitals and major & local roads", fontsize=10.5, color="#4e625a")

legend_items = [
    Line2D([0], [0], color="#c56b32", lw=2.2, label=f"Major roads  ({len(major):,})"),
    Line2D([0], [0], color="#89968e", lw=1.2, label=f"Local roads  ({len(local):,})"),
    Line2D([0], [0], marker="o", color="none", markerfacecolor="#174f72", markeredgecolor="white",
           markersize=9, label=f"Recorded OPEN hospitals  ({len(hosp_p):,})"),
]
leg = ax.legend(handles=legend_items, loc="lower left", frameon=True, facecolor="#fbfaf7",
                edgecolor="#d6d8d3", framealpha=0.97, fontsize=8.2, title="Mapped features", title_fontsize=9)
leg.set_zorder(10)

# Scale bar based on projected metres; fixed length shown in local UTM coordinates.
bar_len = 10000.0
sx = xmin + 0.045*(xmax-xmin); sy = ymin + 0.055*(ymax-ymin)
ax.plot([sx, sx+bar_len], [sy, sy], color="#263b35", lw=2.2, zorder=8)
ax.plot([sx, sx], [sy-350, sy+350], color="#263b35", lw=1.2, zorder=8)
ax.plot([sx+bar_len, sx+bar_len], [sy-350, sy+350], color="#263b35", lw=1.2, zorder=8)
ax.text(sx+bar_len/2, sy+800, "10 km", ha="center", va="bottom", fontsize=7.5, color="#263b35", zorder=8)

fig.text(0.06, 0.035,
         "Road counts are selected source feature records (MTFCC S1100/S1200 major; S1400 local).  "
         "Sources: provided roads_pa.gpkg, hospitals.csv, counties.geojson.  Projection: UTM 18N (EPSG:32618).",
         fontsize=7.2, color="#5e6862", wrap=True)
fig.savefig(OUT / "map.png", dpi=240, facecolor=fig.get_facecolor())
plt.close(fig)

# Compact provenance/decision note, also reproducible from this script.
note = f'''# Map decision note

- **Purpose and extent:** Reference map for Centre County, Pennsylvania (county GEOID/FIPS 42027), with adjacent county outlines as quiet geographic context. Only Centre County roads and qualifying hospitals are mapped.
- **Selection:** Hospitals are filtered to county FIPS 42027 and recorded status `OPEN` (case-insensitive); rows without usable coordinates are excluded. Road categories use MTFCC: **major** = S1100 primary + S1200 secondary; **local** = S1400. Other road classes are intentionally omitted. Major count is {len(major):,} ({int((major.MTFCC == 'S1100').sum()):,} primary; {int((major.MTFCC == 'S1200').sum()):,} secondary), local count is {len(local):,}, and mapped OPEN hospital count is {len(hosp_p):,}.
- **Count meaning:** Counts are selected source feature records plotted, not counts of unique route names, road length, capacity, or independently verified operational facilities. Hospital status reflects the provided CSV record only.
- **Design/CRS:** EPSG:32618 (UTM zone 18N) supports a local Pennsylvania map and metric scale bar. Local roads are subdued, major roads emphasized, and hospitals use distinct labeled symbols. Neighboring county polygons provide context only.
- **Inputs/provenance:** `roads_pa.gpkg`, `hospitals.csv`, and `counties.geojson` from the supplied local inputs. No external basemap or unprovided date/accuracy claim is used. See `analysis.py` for filters and reproducible rendering.
'''
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote map.png, map_data.csv, decision_note.md; counts major={len(major)}, local={len(local)}, hospitals={len(hosp_p)}")
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('wrote',os.path.join(ws,'analysis.py'))