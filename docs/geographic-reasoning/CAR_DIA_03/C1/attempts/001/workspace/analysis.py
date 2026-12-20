from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.spatial.distance import pdist, squareform

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
THRESHOLD_M = 100.0  # proximity rule for map-scale co-location, not address identity

# Filter to recorded OPEN facilities in Harris County, Texas.
all_hospitals = pd.read_csv(DATA / "hospitals.csv")
fac = all_hospitals.loc[
    all_hospitals["state"].astype(str).str.upper().eq("TX")
    & all_hospitals["county"].astype(str).str.upper().eq("HARRIS")
    & all_hospitals["status"].astype(str).str.upper().eq("OPEN")
].copy()
fac = fac.dropna(subset=["longitude", "latitude"]).reset_index(drop=True)
if fac.empty:
    raise ValueError("No located OPEN Harris County hospitals found")
# Input longitude/latitude are treated as geographic coordinates (WGS84).
pts = gpd.GeoDataFrame(fac, geometry=gpd.points_from_xy(fac.longitude, fac.latitude), crs="EPSG:4326")
# UTM 15N is suitable for local distance calculations and mapping in Harris County.
pts_m = pts.to_crs("EPSG:32615")
coords = np.column_stack((pts_m.geometry.x.to_numpy(), pts_m.geometry.y.to_numpy()))

# Connected components of points no more than 100 m apart; keep all original
# coordinates, using grouping only to represent tight groups in the map.
n = len(pts)
parent = list(range(n))
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[max(ra, rb)] = min(ra, rb)
if n > 1:
    dist = squareform(pdist(coords))
    for i in range(n):
        for j in range(i + 1, n):
            if dist[i, j] <= THRESHOLD_M:
                union(i, j)
components = {}
for i in range(n):
    components.setdefault(find(i), []).append(i)
# Stable IDs: multi-record groups first, then unique locations; tie-break on IDs.
ordered = sorted(components.values(), key=lambda ix: (len(ix) == 1, min(str(pts.iloc[i].hospital_id) for i in ix)))
loc_ids = [None] * n
for k, members in enumerate(ordered, start=1):
    gid = f"LG{k:03d}"
    for i in members:
        loc_ids[i] = gid
pts["location_group_id"] = loc_ids
sizes = pts.groupby("location_group_id").size().to_dict()
pts["location_group_size"] = pts.location_group_id.map(sizes).astype(int)
pts["location_group_rule"] = f"connected components; projected straight-line separation <= {THRESHOLD_M:.0f} m (display grouping only)"
# Deliver the full facility-level records and original coordinates.
pts.drop(columns="geometry").to_csv(OUT / "map_data.csv", index=False)

# County polygon from supplied Census county GeoJSON (WGS84).
county_path = DATA / "counties.geojson"
counties = gpd.read_file(county_path)
harris = counties.loc[counties["GEOID"].astype(str).str.zfill(5).eq("48201")].to_crs("EPSG:32615")
if harris.empty:
    raise ValueError("Harris County GEOID 48201 not found in counties.geojson")

fig = plt.figure(figsize=(12, 10), facecolor="white")
ax = fig.add_axes([0.07, 0.12, 0.55, 0.78])
harris.plot(ax=ax, color="#f4f6f8", edgecolor="#596675", linewidth=1.15, zorder=1)
px, py = pts_m.geometry.x.to_numpy(), pts_m.geometry.y.to_numpy()
# Group symbols are placed at the mean of actual recorded locations, not used
# as substitute coordinates in the accompanying facility-level data.
for members in ordered:
    x, y = coords[members].mean(axis=0)
    count = len(members)
    if count == 1:
        ax.scatter(x, y, s=22, color="#1769aa", edgecolors="white", linewidths=.45, zorder=4)
    else:
        # The county overview flags multi-record groups; exact counts are labeled
        # in the Houston inset to avoid overlapping labels at this small scale.
        ax.scatter(x, y, s=45, color="#d1495b", edgecolors="white", linewidths=.7, zorder=5)
ax.set_aspect("equal")
minx, miny, maxx, maxy = harris.total_bounds
padx, pady = (maxx-minx)*.06, (maxy-miny)*.06
ax.set_xlim(minx-padx, maxx+padx); ax.set_ylim(miny-pady, maxy+pady)
ax.set_title("Harris County, Texas\nRecorded OPEN hospitals", loc="left", fontsize=16, weight="bold", pad=12)
ax.set_axis_off()

# Houston-area inset emphasizes tight locations that are difficult to distinguish
# at county scale. Coordinates remain at source locations; group glyph denotes count.
ax2 = fig.add_axes([0.65, 0.39, 0.32, 0.48])
harris.plot(ax=ax2, color="#f4f6f8", edgecolor="#aab3bc", linewidth=.7, zorder=1)
# Focus on central / inner Houston, with same coordinate projection and symbology.
# Extent calculated around the dense central cluster and the points in it.
center_mask = ((pts.longitude > -95.55) & (pts.longitude < -95.30) & (pts.latitude > 29.62) & (pts.latitude < 29.90))
if center_mask.any():
    inds = np.where(center_mask.to_numpy())[0]
    ex, ey = coords[inds, 0], coords[inds, 1]
    bx0, bx1 = ex.min(), ex.max(); by0, by1 = ey.min(), ey.max()
    xp, yp = max((bx1-bx0)*.12, 2500), max((by1-by0)*.12, 2500)
else:
    bx0, by0, bx1, by1 = minx, miny, maxx, maxy; xp=yp=1000
ax2.set_xlim(bx0-xp,bx1+xp); ax2.set_ylim(by0-yp,by1+yp); ax2.set_aspect("equal")
# Replot individual points. For close groups, use a small anchor plus offset
# count callouts with leaders so nearby group counts cannot obscure one another.
multigroup_num = 0
callout_offsets = [(-25, 22), (27, -22), (25, 23), (-25, -22)]
for members in ordered:
    x, y = coords[members].mean(axis=0)
    count = len(members)
    if count == 1:
        ax2.scatter(x, y, s=34, color="#1769aa", edgecolors="white", linewidths=.6, zorder=4)
    else:
        ax2.scatter(x, y, s=60, color="#d1495b", edgecolors="white", linewidths=.8, zorder=5)
        dx, dy = callout_offsets[multigroup_num % len(callout_offsets)]
        multigroup_num += 1
        ax2.annotate(str(count), xy=(x,y), xytext=(dx,dy), textcoords="offset points",
                     ha="center", va="center", fontsize=9, fontweight="bold", color="#8e2434",
                     bbox=dict(boxstyle="circle,pad=0.23", fc="white", ec="#d1495b", lw=1.2),
                     arrowprops=dict(arrowstyle="-", color="#8e2435", lw=.9), zorder=7)
ax2.set_title("Houston detail • group counts labeled with leaders", fontsize=10, loc="left", pad=6)
ax2.set_axis_off()
# Inset extent shown on overview, no extra geographic claims.
rect_x0, rect_x1 = bx0-xp, bx1+xp; rect_y0, rect_y1 = by0-yp, by1+yp
from matplotlib.patches import Rectangle
ax.add_patch(Rectangle((rect_x0,rect_y0),rect_x1-rect_x0,rect_y1-rect_y0,fill=False,edgecolor="#8b3d4a",linewidth=.9,linestyle="--",zorder=3))

legend = [
    Line2D([0],[0], marker="o", linestyle="", markerfacecolor="#1769aa", markeredgecolor="white", markersize=6, label="1 facility"),
    Line2D([0],[0], marker="o", linestyle="", markerfacecolor="#d1495b", markeredgecolor="white", markersize=10, label="Multi-record group within 100 m (count labeled in inset)"),
]
fig.legend(handles=legend, loc="lower left", bbox_to_anchor=(0.07,0.035), frameon=False, fontsize=9, ncol=1)
fig.text(.65,.28,
         f"{len(pts)} OPEN facility records\n{len(components)} mapped location groups\n{sum(len(v)>1 for v in ordered)} multi-record groups ({sum(len(v) for v in ordered if len(v)>1)} records)\n\nGroups use a 100 m proximity rule in UTM 15N.\nOriginal coordinates are retained in map_data.csv.\nA group marker is a count, not a facility point.",
         ha="left", va="top", fontsize=10, color="#303943", linespacing=1.45)
fig.text(.07,.015,"Source: supplied hospitals.csv and counties.geojson • Status and locations are as recorded in source data.", fontsize=8, color="#555")
fig.savefig(OUT / "map.png", dpi=240, bbox_inches="tight")
plt.close(fig)

# Assertions / concise reproducibility checks.
assert len(pts) == len(fac)
assert pts.hospital_id.is_unique
assert (pts.location_group_size >= 1).all()
assert sum(sizes.values()) == len(pts)
print(f"Wrote map.png and map_data.csv: {len(pts)} records, {len(components)} groups, {sum(v>1 for v in sizes.values())} multi-record groups")
