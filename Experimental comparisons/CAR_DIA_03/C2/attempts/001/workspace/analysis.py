#!/usr/bin/env python3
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

# Full-county overview and a separate zoom panel. All facility marks retain
# their original coordinates; labels in the zoom point to group centroids only.
fig=plt.figure(figsize=(12,8.3),facecolor="white")
ax=fig.add_axes([.045,.11,.63,.78])
ax.set_facecolor("#f7f8f8")
xb,yb=county_m.exterior.xy
ax.fill(xb,yb,color="#eef2f3",zorder=0); ax.plot(xb,yb,color="#74858c",lw=1.05,zorder=1)
for ring in county_m.interiors:
    rx,ry=ring.xy; ax.fill(rx,ry,color="white",zorder=0); ax.plot(rx,ry,color="#74858c",lw=.7,zorder=1)
mask=np.array([not bool(g) for g in near_ids])
ax.scatter(px[mask],py[mask],s=19,marker="o",c="#16728a",edgecolors="white",linewidths=.4,zorder=3)
for gid,comp in members.items():
    ax.scatter(px[comp],py[comp],s=29,marker="o",c="#d95f36",edgecolors="white",linewidths=.45,zorder=4)
xmin,ymin,xmax,ymax=county_m.bounds
ax.set_xlim(xmin-2500,xmax+2500); ax.set_ylim(ymin-1800,ymax+1800); ax.set_aspect("equal"); ax.set_axis_off()
# Scale bar in fit-for-purpose projected metres.
bar=10000.; sx=xmin+.06*(xmax-xmin); sy=ymin+.06*(ymax-ymin)
ax.plot([sx,sx+bar],[sy,sy],color="#263238",lw=2,zorder=6)
ax.plot([sx,sx],[sy-350,sy+350],color="#263238",lw=1,zorder=6); ax.plot([sx+bar,sx+bar],[sy-350,sy+350],color="#263238",lw=1,zorder=6)
ax.text(sx+bar/2,sy+700,"10 km",ha="center",va="bottom",fontsize=7.5,color="#263238")
# Nearby group members are highlighted, but no centroid is rendered as a facility.
fig.suptitle("OPEN hospitals recorded in Harris County, Texas",x=.055,y=.965,ha="left",fontsize=17,fontweight="bold",color="#20333a")
fig.text(.057,.921,f"{len(opened)} facility records · source coordinates retained · {len(multi)} nearby groups (linked within {NEAR_M:.0f} m)",fontsize=9.5,color="#4c6067")

# Sidebar zoom of the dense south-central cluster; annotation IDs link to table/CSV.
zoom=fig.add_axes([.705,.56,.27,.27])
zoom.set_facecolor("#f7f8f8")
zoom.fill(xb,yb,color="#f0f2f2",zorder=0); zoom.plot(xb,yb,color="#c2cdd1",lw=.45,zorder=1)
central=[g for g in members if g in ("G04","G05","G06","G07")]
if central:
    zx=float(np.mean([center_x[g] for g in central])); zy=float(np.mean([center_y[g] for g in central]))
else:
    zx=float(np.mean(px)); zy=float(np.mean(py))
zoom.set_xlim(zx-1900,zx+1900); zoom.set_ylim(zy-1300,zy+1300); zoom.set_aspect("equal")
zoom.scatter(px[mask],py[mask],s=11,c="#16728a",edgecolors="white",linewidths=.3,zorder=3)
for gid,comp in members.items(): zoom.scatter(px[comp],py[comp],s=19,c="#d95f36",edgecolors="white",linewidths=.35,zorder=4)
label_offsets={"G04":(15,17),"G05":(20,-16),"G06":(-22,-18),"G07":(-22,19)}
for gid in central:
    dx,dy=label_offsets[gid]
    zoom.annotate(gid,(center_x[gid],center_y[gid]),xytext=(dx,dy),textcoords="offset points",fontsize=6.3,
                  color="#71351f",ha="center",va="center",bbox=dict(boxstyle="round,pad=.15",fc="white",ec="#d95f36",lw=.5),
                  arrowprops=dict(arrowstyle="-",color="#d95f36",lw=.55),zorder=6)
zoom.set_title("Central Houston zoom · group IDs",fontsize=8,color="#20333a",pad=4)
zoom.set_xticks([]); zoom.set_yticks([])
for spine in zoom.spines.values(): spine.set_color("#7a8c92"); spine.set_linewidth(.7)

# Group directory maps the IDs to original hospital IDs; no facility names are
# inferred because the source name field is generic for these Texas rows.
side=fig.add_axes([.705,.205,.27,.30]); side.axis("off")
side.text(0,1.0,"NEARBY GROUP DIRECTORY",transform=side.transAxes,ha="left",va="top",fontsize=9,fontweight="bold",color="#20333a")
side.text(0,.91,"IDs link to map_data.csv · source hospital_id values",transform=side.transAxes,ha="left",va="top",fontsize=6.4,color="#586a70")
header_y=.80
side.text(.00,header_y,"Group",transform=side.transAxes,fontsize=6.7,fontweight="bold",color="#586a70")
side.text(.23,header_y,"n",transform=side.transAxes,fontsize=6.7,fontweight="bold",color="#586a70")
side.text(.38,header_y,"Source hospital_id records",transform=side.transAxes,fontsize=6.7,fontweight="bold",color="#586a70")
for j,(gid,comp) in enumerate(members.items()):
    yy=header_y-.105*(j+1)
    ids=", ".join(str(int(opened.iloc[i].hospital_id)) for i in comp)
    side.text(.00,yy,gid,transform=side.transAxes,fontsize=6.7,color="#b34a28",fontweight="bold",va="center")
    side.text(.23,yy,str(len(comp)),transform=side.transAxes,fontsize=6.7,color="#293a40",va="center")
    side.text(.38,yy,ids,transform=side.transAxes,fontsize=6.0,color="#293a40",va="center")
    side.plot([0,.98],[yy-.045,yy-.045],transform=side.transAxes,color="#e1e6e8",lw=.4,clip_on=False)

legend=[Line2D([0],[0],marker='o',color='none',markerfacecolor="#16728a",markeredgecolor="white",markersize=5.5,label="No other record within 250 m"),
        Line2D([0],[0],marker='o',color='none',markerfacecolor="#d95f36",markeredgecolor="white",markersize=6.5,label="Member of a nearby group")]
fig.legend(handles=legend,loc="lower left",bbox_to_anchor=(.705,.105),frameon=False,fontsize=7.0,ncol=1,labelspacing=.65)
fig.text(.055,.035,"Groups are connected components of pairwise distances <=250 m in EPSG:26915; proximity is descriptive, not evidence of a shared address. All 80 OPEN records have distinct coordinates.",fontsize=7.4,color="#465a61")
fig.savefig(OUT/"map.png",dpi=240,bbox_inches="tight",facecolor="white")
plt.close(fig)

# Hard checks on counts and group conservation.
assert len(opened)==int((harris.status.astype(str).str.upper()=="OPEN").sum())
assert opened.hospital_id.is_unique
assert len(opened)==80, f"Unexpected filtered count: {len(opened)}; inspect source before relying on map"
assert opened.exact_coordinate_group_n.sum()==len(opened)
assert sum(len(c) for c in multi)+sum(1 for x in near_ids if not x)==len(opened)
print(f"Wrote {OUT/'map.png'} and {OUT/'map_data.csv'}; OPEN records={len(opened)}, exact coordinate groups={coord_groups.size}, multi-facility proximity groups={len(multi)}, members in such groups={sum(map(len,multi))}.")
