#!/usr/bin/env python3
"""Build a Centre County, PA reference map from the supplied offline inputs."""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.geometry import box

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
COUNTY_GEOID = "42027"
TARGET_CRS = "EPSG:26918"  # UTM 18N, local projected coordinates in metres

# Select the one county polygon; source CRS is explicitly present.
county = gpd.read_file(DATA / "counties.geojson", where=f"GEOID='{COUNTY_GEOID}'")
assert len(county) == 1 and county.crs is not None
assert county.geometry.notna().all() and county.geometry.is_valid.all()

# County-level indexed filter avoids loading the full Pennsylvania road layer.
roads_all = gpd.read_file(DATA / "roads_pa.gpkg", layer="roads",
                          where=f"county_geoid='{COUNTY_GEOID}'")
assert roads_all.crs is not None and len(roads_all) > 0
assert roads_all.geometry.notna().all() and (~roads_all.geometry.is_empty).all()
assert roads_all.geometry.is_valid.all()

# Major = Census TIGER primary (S1100) and secondary (S1200); local = S1400.
# Other MTFCCs (e.g. trails, ramps, walkways, service roads) are not classified
# as major/local in this map and are omitted from the mapped count.
major_codes = ["S1100", "S1200"]
local_code = "S1400"
roads = roads_all[roads_all.MTFCC.isin(major_codes + [local_code])].copy()
roads["map_category"] = roads.MTFCC.map(
    {"S1100": "Major roads", "S1200": "Major roads", "S1400": "Local roads"})

# County_geoid filter identifies source records. Clip to boundary to prevent
# edge segments beyond Centre County being shown. Counts remain source records.
county_geom = county.geometry.iloc[0]
roads["geometry"] = roads.geometry.intersection(county_geom)
roads = roads[roads.geometry.apply(lambda geom: geom is not None and not geom.is_empty)].copy()
assert roads.crs == county.crs

hospitals_raw = pd.read_csv(DATA / "hospitals.csv")
hospital_rows = hospitals_raw.loc[
    (hospitals_raw["state"] == "PA") &
    (hospitals_raw["county_fips"] == int(COUNTY_GEOID)) &
    (hospitals_raw["status"].astype(str).str.upper() == "OPEN")
].copy()
hospitals = gpd.GeoDataFrame(
    hospital_rows,
    geometry=gpd.points_from_xy(hospital_rows["longitude"], hospital_rows["latitude"]),
    crs="EPSG:4326")
assert len(hospitals) > 0
assert hospitals.geometry.within(county_geom).all(), "Hospital point outside county boundary"

# Counts represent selected source records whose clipped geometry remains
# nonempty and is actually drawn. Retain pre-clip counts for transparent audit.
source_counts = roads_all.loc[roads_all.MTFCC.isin(major_codes + [local_code]), "MTFCC"].value_counts()
source_records = {
    "Major roads": int(sum(source_counts.get(code, 0) for code in major_codes)),
    "Local roads": int(source_counts.get(local_code, 0)),
}
counts = {
    "Major roads": int(roads.loc[roads.map_category == "Major roads"].shape[0]),
    "Local roads": int(roads.loc[roads.map_category == "Local roads"].shape[0]),
}
omitted_outside = {k: source_records[k] - counts[k] for k in counts}
assert len(roads_all) == 8123  # explicit audit checkpoint for supplied input
assert source_records == {"Major roads": 336, "Local roads": 6709}
assert counts == {"Major roads": 315, "Local roads": 6545}
assert omitted_outside == {"Major roads": 21, "Local roads": 164}
assert len(hospitals) == 3

roads = roads.to_crs(TARGET_CRS)
county_p = county.to_crs(TARGET_CRS)
hospitals_p = hospitals.to_crs(TARGET_CRS)
assert roads.crs == county_p.crs == hospitals_p.crs
assert roads.geometry.notna().all() and (~roads.geometry.is_empty).all()

# CSV is a compact, auditable description of the mapped feature counts.
rows = [
    {"feature_category": "Major roads", "mapped_feature_count": counts["Major roads"],
     "source_records_selected": source_records["Major roads"],
     "selected_records_with_no_county_intersection": omitted_outside["Major roads"],
     "source_mtfcc": "S1100; S1200", "count_basis": "nonempty clipped source line-feature records",
     "map_treatment": "S1100 primary + S1200 secondary; clipped to county for display"},
    {"feature_category": "Local roads", "mapped_feature_count": counts["Local roads"],
     "source_records_selected": source_records["Local roads"],
     "selected_records_with_no_county_intersection": omitted_outside["Local roads"],
     "source_mtfcc": "S1400", "count_basis": "nonempty clipped source line-feature records",
     "map_treatment": "S1400 local neighborhood/rural/city streets; clipped to county for display"},
    {"feature_category": "OPEN hospitals", "mapped_feature_count": len(hospitals),
     "source_records_selected": len(hospitals), "selected_records_with_no_county_intersection": 0,
     "source_mtfcc": "", "count_basis": "CSV rows: PA, county_fips=42027, status=OPEN",
     "map_treatment": "Point locations; type labels (source names are generic)"},
]
pd.DataFrame(rows).to_csv(OUT / "map_data.csv", index=False)

# Layout: subdued local network, stronger primary/secondary corridors, clear
# point symbols. County UTM bounds set after plotting; equal aspect retained.
fig = plt.figure(figsize=(10, 9), facecolor="#fbfaf7")
ax = fig.add_axes([0.075, 0.155, 0.85, 0.735])
ax.set_facecolor("#f1f3ef")
county_p.plot(ax=ax, facecolor="#f8f7f2", edgecolor="#43535a", linewidth=1.2, zorder=1)
local = roads[roads.map_category == "Local roads"]
major = roads[roads.map_category == "Major roads"]
local.plot(ax=ax, color="#aab8b5", linewidth=0.22, alpha=0.72, zorder=2)
major.plot(ax=ax, color="#b85d3f", linewidth=0.85, alpha=0.95, zorder=3)
hospitals_p.plot(ax=ax, color="#4c2c78", edgecolor="white", linewidth=0.8,
                 markersize=62, marker="o", zorder=5)

# Label the three recorded facility types, not the uninformative source name.
# Offsets in screen points avoid colocating text with the point symbols.
labels = [
    ("REHABILITATION", (12, 12), "left"),
    ("PSYCHIATRIC", (12, -13), "left"),
    ("GENERAL ACUTE CARE", (-12, -15), "right"),
]
for (_, row), (label, offset, align) in zip(hospitals_p.iterrows(), labels):
    ax.annotate(label, (row.geometry.x, row.geometry.y), xytext=offset,
                textcoords="offset points", ha=align, va="center", fontsize=8.1,
                color="#35264c", weight="bold",
                arrowprops=dict(arrowstyle="-", color="#4c2c78", lw=0.65),
                zorder=6,
                bbox=dict(boxstyle="round,pad=0.2", fc="#fbfaf7", ec="none", alpha=0.88))

xmin, ymin, xmax, ymax = county_p.total_bounds
xpad, ypad = (xmax - xmin) * 0.065, (ymax - ymin) * 0.065
ax.set_xlim(xmin - xpad, xmax + xpad)
ax.set_ylim(ymin - ypad, ymax + ypad)
ax.set_aspect("equal", adjustable="box")
ax.set_axis_off()

# Legend reports the source feature counts represented by each road symbol.
handles = [
    Line2D([0], [0], color="#b85d3f", lw=2.1,
           label=f"Major roads  ·  {counts['Major roads']:,} features"),
    Line2D([0], [0], color="#899b98", lw=1.0,
           label=f"Local roads  ·  {counts['Local roads']:,} features"),
    Line2D([0], [0], marker="o", color="none", markerfacecolor="#4c2c78",
           markeredgecolor="white", markersize=8, label=f"Recorded OPEN hospitals  ·  {len(hospitals)}"),
]
leg = ax.legend(handles=handles, loc="upper right", frameon=True, framealpha=0.97,
                facecolor="white", edgecolor="#d7d9d4", fontsize=8.5,
                borderpad=0.8, labelspacing=0.65)
leg.set_zorder(10)

fig.text(0.075, 0.951, "CENTRE COUNTY  |  PENNSYLVANIA", fontsize=17,
         weight="bold", color="#263940", ha="left")
fig.text(0.075, 0.919, "Recorded open hospitals and major & local roads",
         fontsize=10.5, color="#536368", ha="left")

# A 10 km graphical scale bar in projected metres, anchored to the final map frame.
bar_len = 10000.0
bar_x = xmin - xpad + (xmax - xmin + 2*xpad) * 0.055
bar_y = ymin - ypad + (ymax - ymin + 2*ypad) * 0.055
ax.plot([bar_x, bar_x + bar_len], [bar_y, bar_y], color="#263940", lw=2.0,
        solid_capstyle="butt", zorder=8)
for xx in (bar_x, bar_x + bar_len):
    ax.plot([xx, xx], [bar_y - 450, bar_y + 450], color="#263940", lw=1.2, zorder=8)
ax.text(bar_x + bar_len/2, bar_y + 900, "10 km", ha="center", va="bottom",
        fontsize=8.2, color="#263940", weight="bold", zorder=8)

fig.text(0.075, 0.105,
         "Counts are nonempty county-clipped source line records; not routes or mileage. Outside and other classes omitted.",
         fontsize=8.2, color="#536368", ha="left")
fig.text(0.075, 0.077,
         "Sources: supplied roads_pa.gpkg, counties.geojson and hospitals.csv. Source vintages/positional accuracy not provided.",
         fontsize=7.5, color="#657277", ha="left")
fig.text(0.925, 0.048, "UTM 18N  ·  EPSG:26918", fontsize=7.5,
         color="#657277", ha="right")

fig.savefig(OUT / "map.png", dpi=220, facecolor=fig.get_facecolor())
plt.close(fig)
print({"roads_source_count": len(roads_all), "major_features": counts["Major roads"],
       "local_features": counts["Local roads"], "open_hospitals": len(hospitals),
       "map": str(OUT / "map.png"), "csv": str(OUT / "map_data.csv")})
