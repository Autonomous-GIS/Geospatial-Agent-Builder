import os
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Map recorded OPEN hospitals in Harris County, Texas.

Reads only assigned local inputs (AGENT_DATA_DIR) and writes map.png and
map_data.csv in AGENT_WORKSPACE. The 250 m proximity grouping is a descriptive
cartographic cue, not a claim of a shared address. All plotted points retain
source coordinates.
"""
import os, json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from pyproj import Transformer
from scipy.spatial import cKDTree
from shapely.geometry import shape
from shapely.ops import transform as shp_transform

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
IN_CRS = "EPSG:4326"       # hospitals.csv explicitly has latitude/longitude columns
MAP_CRS = "EPSG:26915"     # UTM zone 15N, metre units, suitable for Harris County
NEAR_M = 250.0              # operational display-neighborhood threshold

hospitals = pd.read_csv(DATA / "hospitals.csv")
# Filter by both state and county FIPS to avoid county-name ambiguities.
harris = hospitals[(hospitals.state == "TX") & (hospitals.county_fips == 48201)].copy()
opened = harris[harris.status.astype(str).str.upper().eq("OPEN")].copy().reset_index(drop=True)
if opened.empty:
    raise ValueError("No OPEN hospital records found for TX county_fips 48201")
if opened[["latitude", "longitude"]].isna().any().any():
    raise ValueError("Harris OPEN records contain missing coordinates; review before mapping")
if not opened.hospital_id.is_unique:
    raise ValueError("hospital_id is not unique within the filtered population")
if not np.isfinite(opened[["latitude", "longitude"]].to_numpy()).all():
    raise ValueError("Non-finite coordinates found")
if not opened.latitude.between(-90,90).all() or not opened.longitude.between(-180,180).all():
    raise ValueError("Coordinate values out of longitude/latitude range")

# Exact-coordinate groups are a direct diagnostic of shared mapped coordinates.
coord_groups = opened.groupby(["longitude", "latitude"], sort=True, dropna=False).size()
coord_id = {xy: f"E{i:03d}" for i,xy in enumerate(coord_groups.index, start=1)}
opened["exact_coordinate_group_id"] = [coord_id[(x,y)] for x,y in zip(opened.longitude, opened.latitude)]
opened["exact_coordinate_group_n"] = [int(coord_groups.loc[(x,y)]) for x,y in zip(opened.longitude, opened.latitude)]

# Project coordinates prior to metre-based proximity diagnosis. Connected
# components are used; memberships can be transitive, hence the threshold is
# explicitly described as a proximity cue and not a common-site assertion.
to_map = Transformer.from_crs(IN_CRS, MAP_CRS, always_xy=True)
px, py = to_map.transform(opened.longitude.to_numpy(), opened.latitude.to_numpy())
xy_m = np.column_stack([px, py])
if not np.isfinite(xy_m).all():
    raise ValueError("Coordinate projection produced invalid values")
tree = cKDTree(xy_m)
adj = [set() for _ in range(len(opened))]
for i,j in tree.query_pairs(NEAR_M):
    adj[i].add(j); adj[j].add(i)
components=[]; seen=set()
for i in range(len(opened)):
    if i in seen: continue
    stack=[i]; seen.add(i); comp=[]
    while stack:
        a=stack.pop(); comp.append(a)
        for b in adj[a]:
            if b not in seen:
                seen.add(b); stack.append(b)
    components.append(comp)
# Stable group order: north to south, then west to east. Only multi-record
# components receive a proximity-group ID; singleton facilities remain ungrouped.
multi = [c for c in components if len(c)>1]
multi.sort(key=lambda c:(-float(np.mean(py[c])), float(np.mean(px[c]))))
near_ids=[""]*len(opened); near_n=[1]*len(opened); center_x={}; center_y={}; members={}
for gnum, comp in enumerate(multi, start=1):
    gid=f"G{gnum:02d}"
    members[gid]=comp; center_x[gid]=float(np.mean(px[comp])); center_y[gid]=float(np.mean(py[comp]))
    for i in comp: near_ids[i]=gid; near_n[i]=len(comp)
opened["nearby_group_id"] = near_ids
opened["nearby_group_n"] = near_n
opened["distance_to_nearby_group_centroid_m"] = [
    round(float(np.hypot(px[i]-center_x[near_ids[i]], py[i]-center_y[near_ids[i]])),1) if near_ids[i] else np.nan
    for i in range(len(opened))]
opened["proximity_rule"] = f"connected component; pairwise links <= {NEAR_M:.0f} m in {MAP_CRS}; descriptive only"

# Output is one row per eligible source facility, preserving source columns and
# adding audit-friendly location group fields. No coordinates are rounded/moved.
opened.to_csv(OUT / "map_data.csv", index=False)

# County boundary input is GeoJSON CRS84 (= lon/lat); transform true boundary.
with open(DATA / "counties.geojson", encoding="utf-8") as f:
    county_json=json.load(f)
features=[f for f in county_json["features"] if f.get("properties",{}).get("GEOID")=="48201"]
if len(features)!=1:
    raise ValueError(f"Expected one Harris County boundary, found {len(features)}")
county_ll=shape(features[0]["geometry"])
county_m=shp_transform(lambda x,y,z=None: to_map.transform(x,y), county_ll)

# Full-county overview plus a true-coordinate zoom of the two close central
# Houston pairs; this improves visibility without displacing any marks.
fig, ax=plt.subplots(figsize=(10,8.3), facecolor="white")
ax.set_facecolor("#f7f8f8")
xb,yb=county_m.exterior.xy
ax.fill(xb,yb, color="#eef2f3", zorder=0)
ax.plot(xb,yb,color="#74858c",lw=1.1,zorder=1)
# Additional interior rings if present.
for ring in county_m.interiors:
    rx,ry=ring.xy; ax.fill(rx,ry,color="white",zorder=0); ax.plot(rx,ry,color="#74858c",lw=.7,zorder=1)
mask=np.array([not bool(g) for g in near_ids])
ax.scatter(px[mask],py[mask],s=22,marker="o",c="#16728a",edgecolors="white",linewidths=.45,zorder=3)
for gid, comp in members.items():
    ax.scatter(px[comp],py[comp],s=34,marker="o",c="#d95f36",edgecolors="white",linewidths=.55,zorder=4)
# Annotation labels point to calculated group centroids; they are not point marks.
# Small per-group offsets in projected metres reduce label collisions.
label_offsets={"G01":(5200,3600),"G02":(-6200,3400),"G03":(5300,-3900),
               "G04":(-6200,-3600),"G05":(5800,3500),"G06":(-6400,3300),"G07":(6000,-4000)}
for gid, comp in members.items():
    cx,cy=center_x[gid],center_y[gid]
    dx,dy=label_offsets.get(gid,(4500,4000))
    ax.annotate(f"{gid} · {len(comp)} records", xy=(cx,cy), xytext=(cx+dx,cy+dy),
                fontsize=7.5,color="#71351f",ha="center",va="center",
                bbox=dict(boxstyle="round,pad=.22",fc="white",ec="#d95f36",lw=.7,alpha=.95),
                arrowprops=dict(arrowstyle="-",color="#d95f36",lw=.7),zorder=6)

# Scale bar (km) in projected coordinates.
bar=10000.0
xmin,ymin,xmax,ymax=county_m.bounds
sx=xmin+0.055*(xmax-xmin); sy=ymin+0.055*(ymax-ymin)
ax.plot([sx,sx+bar],[sy,sy],color="#263238",lw=2.2,zorder=7)
ax.plot([sx,sx],[sy-450,sy+450],color="#263238",lw=1,zorder=7)
ax.plot([sx+bar,sx+bar],[sy-450,sy+450],color="#263238",lw=1,zorder=7)
ax.text(sx+bar/2,sy+950,"10 km",ha="center",va="bottom",fontsize=8,color="#263238")
ax.set_xlim(xmin-3500,xmax+3500); ax.set_ylim(ymin-2500,ymax+2500); ax.set_aspect("equal")
ax.set_axis_off()
fig.suptitle("OPEN hospitals recorded in Harris County, Texas",x=.08,y=.965,ha="left",fontsize=17,fontweight="bold",color="#20333a")
ax.set_title(f"{len(opened)} facility records · each dot retains its reported coordinate · {len(multi)} nearby groups (<={NEAR_M:.0f} m)",loc="left",fontsize=9.5,color="#4c6067",pad=9)
legend=[Line2D([0],[0],marker='o',color='none',markerfacecolor="#16728a",markeredgecolor="white",markersize=6,label="Single-record proximity neighborhood"),
        Line2D([0],[0],marker='o',color='none',markerfacecolor="#d95f36",markeredgecolor="white",markersize=7,label=f"Member of a {NEAR_M:.0f} m proximity group"),
        Line2D([0],[0],color="#d95f36",lw=.8,label="Group label / centroid callout (not a facility point)")]
ax.legend(handles=legend,loc="lower left",bbox_to_anchor=(0.015,0.015),frameon=True,framealpha=.96,facecolor="white",edgecolor="#d2dadd",fontsize=7.6)

# Inset focuses on nearby groups G06/G07 around central Houston. All marks still
# use the original coordinates; label IDs connect the zoom to map_data.csv.
inset=ax.inset_axes([.57,.055,.39,.34])
inset.set_facecolor("#f7f8f8")
inset.fill(xb,yb,color="#f0f2f2",zorder=0); inset.plot(xb,yb,color="#c2cdd1",lw=.5,zorder=1)
# map extent centered on southern central groups, projected; approximately 2.2x1.5 km
cx0=np.mean([center_x[g] for g in members if g in ("G06","G07")]) if len(members)>=7 else np.mean(px)
cy0=np.mean([center_y[g] for g in members if g in ("G06","G07")]) if len(members)>=7 else np.mean(py)
inset.set_xlim(cx0-1700,cx0+1700); inset.set_ylim(cy0-1100,cy0+1100); inset.set_aspect("equal")
inset.scatter(px[mask],py[mask],s=13,c="#16728a",edgecolors="white",linewidths=.35,zorder=3)
for gid,comp in members.items(): inset.scatter(px[comp],py[comp],s=23,c="#d95f36",edgecolors="white",linewidths=.4,zorder=4)
# Individual record ID labels for only the two groups in the inset.
for gid in ("G06","G07"):
    if gid not in members: continue
    for i in members[gid]:
        # Deliberately offset text only; the point stays at its source coordinate.
        dx=240 if opened.iloc[i].longitude < -95.385 else -250
        dy=190 if opened.iloc[i].latitude < 29.721 else -190
        inset.annotate(str(int(opened.iloc[i].hospital_id)),(px[i],py[i]),xytext=(px[i]+dx,py[i]+dy),textcoords="data",fontsize=5.4,color="#293a40",ha="center",va="center",arrowprops=dict(arrowstyle="-",lw=.4,color="#697a80"),zorder=6)
inset.set_title("Zoom: close groups; ID labels",fontsize=7.5,color="#20333a",pad=3)
inset.set_xticks([]); inset.set_yticks([])
for s in inset.spines.values(): s.set_color("#7a8c92"); s.set_linewidth(.8)
fig.text(.08,.018,"Nearby groups are a 250 m map-scale aid, not proof of shared addresses. No OPEN records have identical coordinates.",fontsize=8,color="#465a61")
fig.savefig(OUT / "map.png",dpi=240,bbox_inches="tight",facecolor="white")
plt.close(fig)

# Hard checks on counts and group conservation.
assert len(opened)==int((harris.status.astype(str).str.upper()=="OPEN").sum())
assert opened.hospital_id.is_unique
assert len(opened)==80, f"Unexpected filtered count: {len(opened)}; inspect source before relying on map"
assert opened.exact_coordinate_group_n.sum()==len(opened)
assert sum(len(c) for c in multi)+sum(1 for x in near_ids if not x)==len(opened)
print(f"Wrote {OUT/'map.png'} and {OUT/'map_data.csv'}; OPEN records={len(opened)}, exact coordinate groups={coord_groups.size}, multi-facility proximity groups={len(multi)}, members in such groups={sum(map(len,multi))}.")
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('script saved',len(script))