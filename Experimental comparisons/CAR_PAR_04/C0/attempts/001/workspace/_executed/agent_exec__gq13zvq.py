import os
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Create a Pima County, Arizona map of recorded OPEN hospitals.
Reads hospitals.csv and counties.geojson from AGENT_DATA_DIR; writes the
requested map, CSV and note to AGENT_WORKSPACE. No network access required.
"""
import os, json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from pyproj import Transformer
from shapely.geometry import shape

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)

# Filter the provided statewide records; retain missing beds as null, never zero.
hosp = pd.read_csv(DATA / "hospitals.csv")
hosp = hosp[(hosp["state"].astype(str).str.upper() == "AZ") &
            (hosp["county"].astype(str).str.casefold() == "pima") &
            (hosp["status"].astype(str).str.upper() == "OPEN")].copy()
hosp["beds"] = pd.to_numeric(hosp["beds"], errors="coerce")
hosp["capacity_record"] = np.select(
    [hosp.beds.isna(), hosp.beds.eq(0)],
    ["unknown", "recorded_zero"], default="known_positive")
hosp = hosp.sort_values("hospital_id", kind="stable").reset_index(drop=True)
hosp.insert(0, "map_label", [f"{i:02d}" for i in range(1, len(hosp)+1)])

# Project county and point coordinates together in UTM zone 12N (meters).
with open(DATA / "counties.geojson", encoding="utf-8") as f:
    counties = json.load(f)
county_feature = next(f for f in counties["features"]
                      if f.get("properties", {}).get("GEOID") == "04019")
county_geom = shape(county_feature["geometry"])
project = Transformer.from_crs("EPSG:4326", "EPSG:32612", always_xy=True)
county_xy = shape({"type": county_geom.geom_type,
                    "coordinates": county_geom.__geo_interface__["coordinates"]})
# Transform via shapely's coordinate operation.
from shapely.ops import transform as geom_transform
county_xy = geom_transform(lambda x, y, z=None: project.transform(x, y), county_geom)
x, y = project.transform(hosp.longitude.to_numpy(), hosp.latitude.to_numpy())
hosp["x_utm12_m"] = x
hosp["y_utm12_m"] = y

# Export a useful, auditable subset plus all original attributes.
hosp.to_csv(OUT / "map_data.csv", index=False, na_rep="")

plt.rcParams.update({"font.family":"DejaVu Sans", "axes.titleweight":"bold"})
fig = plt.figure(figsize=(13.4, 9.2), facecolor="#f7f8fa")
fig.text(.055,.945,"OPEN HOSPITALS  /  PIMA COUNTY, ARIZONA", fontsize=17, weight="bold", color="#162b3a")
fig.text(.055,.912,"Recorded bed capacity at facility locations  •  Symbol area scales with beds", fontsize=10.5, color="#526574")
# Main county overview
ax = fig.add_axes([.055,.105,.43,.77], facecolor="#f7f8fa")
minx,miny,maxx,maxy=county_xy.bounds
# County silhouette, understated so symbols lead
polys = list(county_xy.geoms) if county_xy.geom_type == "MultiPolygon" else [county_xy]
for poly in polys:
    xx,yy=poly.exterior.xy
    ax.fill(xx,yy,facecolor="#e9eef0",edgecolor="#8fa2aa",linewidth=1.1,zorder=1)
    for ring in poly.interiors:
        rx,ry=ring.xy; ax.fill(rx,ry,facecolor="#f7f8fa",edgecolor="#8fa2aa",linewidth=.5,zorder=1)

# Symbol area is strictly proportional to recorded beds (zero is separately symbolized).
known=hosp.capacity_record.eq("known_positive")
unknown=hosp.capacity_record.eq("unknown")
zero=hosp.capacity_record.eq("recorded_zero")
scale=.20 # points^2 per bed
ax.scatter(x[known],y[known],s=hosp.loc[known,"beds"]*scale,c="#087e8b",edgecolors="white",linewidths=.8,zorder=4)
ax.scatter(x[unknown],y[unknown],s=62,marker="D",facecolors="#f2a541",edgecolors="#744b13",linewidths=.9,zorder=5)
ax.scatter(x[zero],y[zero],s=48,marker="o",facecolors="white",edgecolors="#6d3b8c",linewidths=1.5,zorder=5)
# Overview limits with breathing room
padx=(maxx-minx)*.08; pady=(maxy-miny)*.035
ax.set_xlim(minx-padx,maxx+padx); ax.set_ylim(miny-pady,maxy+pady)
ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values(): sp.set_visible(False)
ax.text(.03,.025,"PIMA COUNTY",transform=ax.transAxes,fontsize=9,weight="bold",color="#71838b")
# Locate inset extent on overview; area covers Tucson and nearby sites.
zoom=(min(x)-8500, min(y)-5500, max(x)+6500, max(y)+6500)
# zoom based on primary Tucson cluster but intentionally excludes far southwest site from detail
zx0,zx1=-113500,-78000
zy0,zy1=3500000,3618000
# Restrict to central cluster extent; overview still shows every site.
rect=Rectangle((zx0,zy0),zx1-zx0,zy1-zy0,fill=False,edgecolor="#d45c36",linewidth=1.5,linestyle="--",zorder=3)
ax.add_patch(rect)

# Detail panel; annotate every facility by its map_label, with bed number in CSV lookup.
detail=fig.add_axes([.535,.285,.42,.565],facecolor="white")
detail.set_xlim(zx0,zx1); detail.set_ylim(zy0,zy1); detail.set_aspect("equal", adjustable="box")
detail.grid(color="#e8edf0",linewidth=.6,zorder=0)
detail.set_xticks([]); detail.set_yticks([])
for sp in detail.spines.values(): sp.set_color("#cbd5da")
# Subtle extent notice for off-inset records
in_detail=(x>=zx0)&(x<=zx1)&(y>=zy0)&(y<=zy1)
for mask, marker, col, edge in [(known,"o","#087e8b","white"),(unknown,"D","#f2a541","#744b13"),(zero,"o","white","#6d3b8c")]:
    m=mask & in_detail
    if m.any():
        sizes=hosp.loc[m,"beds"].to_numpy()*scale if marker=="o" and col!="white" else (np.full(m.sum(),48 if marker=="o" else 62))
        detail.scatter(x[m],y[m],s=sizes,marker=marker,c=col,edgecolors=edge,linewidths=.8,zorder=4)
# Place number labels in display space with chosen offsets to reduce collisions.
fig.canvas.draw()
renderer=fig.canvas.get_renderer()
used=[]
for i,row in hosp.iterrows():
    if not in_detail[i]: continue
    label=row.map_label
    # Candidate offsets in points, preferring short leaderless placements.
    candidates=[(7,7),(-7,7),(8,-8),(-8,-8),(0,11),(0,-12),(12,0),(-12,0),(14,9),(-14,9),(14,-10),(-14,-10)]
    best=None; bestcost=1e9
    px,py=detail.transData.transform((x[i],y[i]))
    for dx,dy in candidates:
        qx=px+dx*fig.dpi/72; qy=py+dy*fig.dpi/72
        cost=sum(max(0,23-np.hypot(qx-ux,qy-uy))**2 for ux,uy in used)
        if cost<bestcost: bestcost=cost; best=(dx,dy,qx,qy)
    dx,dy,qx,qy=best; used.append((qx,qy))
    detail.annotate(label,(x[i],y[i]),xytext=(dx,dy),textcoords="offset points",ha="center",va="center",fontsize=6.3,weight="bold",color="#213744",zorder=6,
                    bbox=dict(boxstyle="circle,pad=.18",fc="white",ec="#aab7bd",lw=.45,alpha=.96))
# Panel heading
fig.text(.535,.87,"TUCSON & CENTRAL COUNTY  /  DETAIL",fontsize=10,weight="bold",color="#263d49")
fig.text(.535,.255,"Labels identify rows in map_data.csv. The southwest site is shown only in the county overview.",fontsize=8,color="#526574")

# Legend with scale exemplars; area (not radius) corresponds to beds.
legax=fig.add_axes([.535,.085,.42,.135]); legax.axis("off")
legax.text(0,1.0,"CAPACITY SYMBOLS",fontsize=9,weight="bold",color="#263d49",va="top")
# Size legend via scatter handles
handles=[]; labels=[]
for b in [50,250,500]:
    handles.append(plt.scatter([],[],s=b*scale,c="#087e8b",edgecolors="white",linewidths=.8))
    labels.append(f"{b} beds")
handles += [Line2D([0],[0],marker="D",linestyle="",markerfacecolor="#f2a541",markeredgecolor="#744b13",markersize=7),
            Line2D([0],[0],marker="o",linestyle="",markerfacecolor="white",markeredgecolor="#6d3b8c",markersize=7)]
labels += ["Unknown (blank in source)","Recorded 0 beds"]
legax.legend(handles,labels,loc="upper left",bbox_to_anchor=(0,.82),ncol=2,frameon=False,fontsize=8,handletextpad=.7,columnspacing=1.5,labelspacing=.7)
# Data summary and careful no-zero/unknown wording
n=len(hosp); nknow=int(known.sum()); nunk=int(unknown.sum()); nzero=int(zero.sum())
summary=f"{n} OPEN records   •   {nknow} with positive bed counts   •   {nunk} unknown   •   {nzero} recorded zero"
fig.text(.055,.055,summary,fontsize=8.5,color="#334b58")
fig.text(.055,.031,"Source: supplied hospital records and county boundaries (GEOID 04019). Locations are plotted as recorded; blank beds are not interpreted as zero.",fontsize=7.4,color="#667780")
fig.savefig(OUT/"map.png",dpi=220,facecolor=fig.get_facecolor(),bbox_inches="tight")
plt.close(fig)

# Short methods/decision record (also regenerated for consistency).
note=f"""# Map decision note

- **Scope:** Filtered the supplied hospital table to state AZ, county Pima, and status OPEN ({n} records). The geographic frame is the supplied county polygon, GEOID 04019. All source attributes are retained in `map_data.csv`; `map_label` links the inset labels to CSV rows.
- **Capacity encoding:** For positive recorded beds, marker **area** is proportional to bed count (0.20 pt² per bed). This makes capacity comparable without implying precise geographic service coverage. Missing bed values are a fixed amber diamond (unknown), while a recorded numeric zero—if present—is a separate hollow purple circle. These states are not conflated; this input contains {nunk} unknown and {nzero} recorded-zero records.
- **Layout:** County overview includes all sites; a framed Tucson-area detail labels facilities because many points are close together. The one site outside the detail remains visible in the overview. County outline provides geographic context; no roads or inferred addresses are added.
- **Limitations:** The supplied facility-name field is not distinctive in these records, so numeric map labels reference CSV `map_label` and `hospital_id`. Coordinates, OPEN status and capacities are shown as supplied, not independently verified or time-updated. Blank capacity means unknown, not zero.
"""
(OUT/"decision_note.md").write_text(note,encoding="utf-8")
print(f"Wrote map.png, map_data.csv ({n} records), decision_note.md; positive={nknow}, unknown={nunk}, zero={nzero}")
'''
open(w+'/analysis.py','w').write(script)
print('written',len(script))