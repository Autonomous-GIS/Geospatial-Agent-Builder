import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Build a Centre County, PA reference map and mapped-feature CSV.

Inputs are read-only files under AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
Road counts are source line features with positive-length portions inside the county.
"""
import os
from pathlib import Path
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.geometry import Point

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
COUNTY_FIPS = "42027"  # Centre County, PA
CRS_MAP = "EPSG:26918"  # UTM 18N, metres

# County geometry
counties = gpd.read_file(DATA / "counties.geojson")
county_row = counties.loc[counties["GEOID"].astype(str).str.zfill(5) == COUNTY_FIPS]
if county_row.empty:
    raise ValueError("Centre County (GEOID 42027) not found")
county = county_row.to_crs(CRS_MAP).geometry.iloc[0]

# Census MTFCC road hierarchy: S1100 primary, S1200 secondary, S1400 local.
roads = gpd.read_file(DATA / "roads_pa.gpkg", where=f"county_geoid = '{COUNTY_FIPS}'")
roads = roads.to_crs(CRS_MAP)
road_specs = {
    "S1100": ("Major — primary", "#a63f32", 1.25, 3.2),
    "S1200": ("Major — secondary", "#d28b35", 0.85, 2.4),
    "S1400": ("Local", "#6f8796", 0.32, 0.8),
}
# Clip to county outline for a clean county-only map; retain one CSV record per
# source feature (even if the clipped geometry has multiple parts).
road_rows = []
for code, (label, color, width, zorder) in road_specs.items():
    subset = roads.loc[roads["MTFCC"] == code].copy()
    clipped = subset.geometry.intersection(county)
    subset = subset.assign(geometry=clipped)
    subset = subset.loc[(~subset.geometry.is_empty) & (subset.geometry.length > 0)].copy()
    subset["category"] = label
    subset["category_code"] = code
    subset["color"] = color
    subset["line_width"] = width
    subset["zorder"] = zorder
    road_rows.append(subset)
road_map = gpd.GeoDataFrame(pd.concat(road_rows, ignore_index=True), crs=CRS_MAP)

# Recorded OPEN hospitals in Centre County only; map the supplied coordinates.
hosp = pd.read_csv(DATA / "hospitals.csv", dtype={"county_fips": str})
hosp["county_fips"] = hosp["county_fips"].str.replace(r"\\.0$", "", regex=True).str.zfill(5)
hosp = hosp.loc[(hosp["state"] == "PA") & (hosp["county_fips"] == COUNTY_FIPS) & (hosp["status"].str.upper() == "OPEN")].copy()
hosp["latitude"] = pd.to_numeric(hosp["latitude"], errors="coerce")
hosp["longitude"] = pd.to_numeric(hosp["longitude"], errors="coerce")
hosp = hosp.dropna(subset=["latitude", "longitude"])
hosp_gdf = gpd.GeoDataFrame(hosp, geometry=[Point(xy) for xy in zip(hosp.longitude, hosp.latitude)], crs="EPSG:4326").to_crs(CRS_MAP)
# Restrict point features to county polygon, defensively.
hosp_gdf = hosp_gdf.loc[hosp_gdf.geometry.within(county)].copy().reset_index(drop=True)
hosp_gdf["map_no"] = range(1, len(hosp_gdf) + 1)

# Long-form mapped data: WKT geometries are longitude/latitude (EPSG:4326).
rows = []
for _, row in road_map.iterrows():
    geom = gpd.GeoSeries([row.geometry], crs=CRS_MAP).to_crs("EPSG:4326").iloc[0]
    rows.append({
        "feature_type": "road", "feature_id": str(row.get("LINEARID", "")),
        "name": row.get("FULLNAME", ""), "category": row.category,
        "category_code": row.category_code, "status": "", "facility_type": "",
        "beds": "", "hospital_id": "", "latitude": "", "longitude": "",
        "geometry_wkt_lonlat": geom.wkt,
    })
for _, row in hosp_gdf.iterrows():
    rows.append({
        "feature_type": "hospital", "feature_id": str(row["hospital_id"]),
        "name": row["name"], "category": "Recorded OPEN hospital",
        "category_code": "", "status": row["status"], "facility_type": row["type"],
        "beds": row.get("beds", ""), "hospital_id": row["hospital_id"],
        "latitude": row["latitude"], "longitude": row["longitude"],
        "geometry_wkt_lonlat": row.geometry.to_crs("EPSG:4326").wkt,
    })
map_data = pd.DataFrame(rows)
map_data.to_csv(OUT / "map_data.csv", index=False)

# Map composition
fig = plt.figure(figsize=(12.4, 9.0), facecolor="#fbfaf7")
ax = fig.add_axes([0.045, 0.105, 0.665, 0.785])
county_gdf = gpd.GeoDataFrame(geometry=[county], crs=CRS_MAP)
county_gdf.plot(ax=ax, color="#f3f0e7", edgecolor="#293d4a", linewidth=1.5, zorder=0)
for code, (label, color, width, zorder) in road_specs.items():
    q = road_map.loc[road_map.category_code == code]
    if not q.empty:
        q.plot(ax=ax, color=color, linewidth=width, zorder=zorder, alpha=0.92,
               capstyle="round", joinstyle="round")
# Numbered hospital symbols; matching key in the right panel.
if len(hosp_gdf):
    hosp_gdf.plot(ax=ax, marker="o", markersize=105, color="#fffdf8",
                  edgecolor="#153b50", linewidth=1.6, zorder=6)
    hosp_gdf.plot(ax=ax, marker="o", markersize=55, color="#b8443b",
                  edgecolor="white", linewidth=0.5, zorder=7)
    for _, row in hosp_gdf.iterrows():
        ax.annotate(str(row.map_no), (row.geometry.x, row.geometry.y),
                    ha="center", va="center", color="white", fontsize=7.5,
                    fontweight="bold", zorder=8)
# Extent from county with consistent visual margin.
minx, miny, maxx, maxy = county.bounds
padx, pady = (maxx-minx)*0.045, (maxy-miny)*0.045
ax.set_xlim(minx-padx, maxx+padx); ax.set_ylim(miny-pady, maxy+pady)
ax.set_aspect("equal"); ax.set_axis_off()
# North arrow.
ax.annotate("N", xy=(0.955, 0.94), xytext=(0.955, 0.865), xycoords="axes fraction",
            ha="center", va="center", fontsize=10, fontweight="bold", color="#243c49",
            arrowprops=dict(arrowstyle="-|>", color="#243c49", lw=1.4))
# 10-km scale bar in projected metres.
bar_len = 10000
bx = minx + (maxx-minx)*0.065; by = miny + (maxy-miny)*0.055
ax.plot([bx, bx+bar_len], [by, by], color="#263d4a", linewidth=3.2, solid_capstyle="butt", zorder=10)
ax.plot([bx, bx], [by-400, by+400], color="#263d4a", linewidth=1.1, zorder=10)
ax.plot([bx+bar_len, bx+bar_len], [by-400, by+400], color="#263d4a", linewidth=1.1, zorder=10)
ax.text(bx+bar_len/2, by+950, "10 km", ha="center", va="bottom", fontsize=8.5, color="#263d4a")

fig.text(0.055, 0.952, "CENTRE COUNTY  |  PENNSYLVANIA", fontsize=18, weight="bold", color="#1c3543")
fig.text(0.056, 0.918, "Recorded OPEN hospitals and primary, secondary & local roads", fontsize=10.2, color="#4c6069")
fig.text(0.74, 0.87, "ROAD FEATURES MAPPED", fontsize=10.5, weight="bold", color="#1c3543")
counts = road_map.groupby("category_code").size().to_dict()
count_lines = [
    ("S1100", "Primary roads"), ("S1200", "Secondary roads"), ("S1400", "Local roads")
]
y = 0.824
for code, text in count_lines:
    label, color, *_ = road_specs[code]
    fig.add_artist(Line2D([0.742, 0.772], [y+0.004, y+0.004], transform=fig.transFigure,
                          color=color, lw=4 if code != "S1400" else 2.3, solid_capstyle="round"))
    fig.text(0.785, y, text, fontsize=9.4, color="#253c48", va="center")
    fig.text(0.965, y, f"{counts.get(code,0):,}", fontsize=10, weight="bold", ha="right", va="center", color="#253c48")
    y -= 0.041
fig.text(0.742, y-0.002, f"Total road features: {len(road_map):,}", fontsize=9.2, weight="bold", color="#253c48")
y -= 0.065
fig.text(0.74, y, f"RECORDED OPEN HOSPITALS  |  {len(hosp_gdf)}", fontsize=10.2, weight="bold", color="#1c3543")
y -= 0.043
for _, row in hosp_gdf.iterrows():
    fig.text(0.744, y, str(row.map_no), fontsize=8.8, weight="bold", color="#b8443b", va="top")
    # Source name field is preserved; it is generic in this extract, so facility
    # type provides the informative label without inventing facility names.
    fig.text(0.77, y, str(row.get("type", "Hospital")).replace("GENERAL ACUTE CARE", "General acute care").title(),
             fontsize=8.7, color="#253c48", va="top", wrap=True)
    fig.text(0.77, y-0.018, f"{row.get('beds','')} beds recorded", fontsize=7.8, color="#687981", va="top")
    y -= 0.065
# Legend and source/method notes
legend_y = max(y-0.02, 0.28)
fig.text(0.74, legend_y, "MAP KEY", fontsize=9.7, weight="bold", color="#1c3543")
fig.add_artist(Line2D([0.746,0.766],[legend_y-0.037,legend_y-0.037],transform=fig.transFigure,
                      marker="o",markersize=8,markerfacecolor="#b8443b",markeredgecolor="#153b50",lw=0))
fig.text(0.78, legend_y-0.037, "OPEN hospital (numbered)", fontsize=8.2, va="center", color="#253c48")
fig.text(0.74, 0.208, "METHOD", fontsize=9.5, weight="bold", color="#1c3543")
method = ("Roads: Census MTFCC S1100/S1200/S1400; lines clipped to county.\n"
          "Counts are source features with positive length inside boundary.\n"
          "Hospitals filtered to PA, FIPS 42027, status OPEN.")
fig.text(0.74, 0.182, method, fontsize=7.4, color="#52646c", va="top", linespacing=1.45)
fig.text(0.055, 0.045, "Sources: supplied Pennsylvania roads, county boundaries, and hospital records.  |  Reference map, not for navigation.",
         fontsize=7.4, color="#64757b")
fig.savefig(OUT / "map.png", dpi=240, facecolor=fig.get_facecolor())
plt.close(fig)

# Concise documented decisions and data-quality caveats.
counts = road_map.groupby("category_code").size().to_dict()
major = counts.get("S1100", 0) + counts.get("S1200", 0)
note = f'''# Map decision note

- **Scope:** Centre County, Pennsylvania (county GEOID/FIPS {COUNTY_FIPS}); hospitals are the supplied records for PA/FIPS {COUNTY_FIPS} whose status is recorded as **OPEN**. The extract yields {len(hosp_gdf)} locations.
- **Road classes:** “Major” is represented by Census MTFCC S1100 (primary roads) and S1200 (secondary roads); “local” is S1400. Counts are mapped source line features, not unique named routes or road miles: primary **{counts.get('S1100',0):,}**, secondary **{counts.get('S1200',0):,}**, local **{counts.get('S1400',0):,}** (major combined **{major:,}**; total **{len(road_map):,}**).
- **Spatial handling:** county boundary selected by GEOID and projected to UTM zone 18N for display. Selected road lines were clipped to the boundary; only features with positive-length clipped geometry are counted. A single source feature remains one CSV record even if clipping yields multipart geometry. Map-data WKT is longitude/latitude (EPSG:4326).
- **Interpretation caveats:** remaining road MTFCC classes (including ramps, service, and other road types) are omitted to emphasize major/local hierarchy. Hospital names in the supplied extract are all the generic value “Pennsylvania”; the map therefore labels facilities by recorded type and uses numbers, without guessing individual facility names. Status is a source-record attribute, not an independently verified live operating check. This is a reference map, not for navigation.
'''
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote map.png, map_data.csv, decision_note.md | roads={len(road_map)} ({counts}) hospitals={len(hosp_gdf)}")
'''
(w/'analysis.py').write_text(script)
print('script written',len(script))