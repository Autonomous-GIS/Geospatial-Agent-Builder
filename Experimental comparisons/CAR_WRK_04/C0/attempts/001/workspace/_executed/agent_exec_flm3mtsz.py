import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Create a Centre County, PA tract poverty / 5-km open-hospital map.
Inputs: acs_pa.csv, tracts_pa.gpkg, hospitals.csv in AGENT_DATA_DIR.
Outputs: map.png and map_data.csv in AGENT_WORKSPACE.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

DATA = os.environ["AGENT_DATA_DIR"]
OUT = os.environ.get("AGENT_WORKSPACE", os.getcwd())
COUNTY_FIPS = "027"  # Centre County, Pennsylvania (state FIPS 42)
CRS_METRIC = "EPSG:32618"  # UTM zone 18N; distances and areas in metres
RADIUS_M = 5000

# Tract geography and ACS estimates.
tracts = gpd.read_file(os.path.join(DATA, "tracts_pa.gpkg"))
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
centre = tracts[(tracts["STATEFP"].astype(str).str.zfill(2) == "42") &
                (tracts["COUNTYFP"].astype(str).str.zfill(3) == COUNTY_FIPS)].copy()
if centre.empty:
    raise ValueError("Centre County tracts not found")
acs = pd.read_csv(os.path.join(DATA, "acs_pa.csv"), dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.zfill(11)
acs = acs.drop_duplicates("GEOID")
centre = centre.merge(acs[["GEOID", "NAME", "total_population_est",
                           "median_household_income_usd_est", "poverty_universe_est",
                           "below_poverty_est"]], on="GEOID", how="left", validate="one_to_one")
centre["poverty_rate_pct"] = np.where(
    centre["poverty_universe_est"] > 0,
    100 * centre["below_poverty_est"] / centre["poverty_universe_est"], np.nan)

# Select OPEN facilities from the entire supplied hospital file (not just the county).
# In a metric CRS, a facility is relevant when its 5-km circle reaches Centre County.
hosp = pd.read_csv(os.path.join(DATA, "hospitals.csv"))
hosp = hosp[hosp["status"].astype(str).str.upper().eq("OPEN")].copy()
hosp["latitude"] = pd.to_numeric(hosp["latitude"], errors="coerce")
hosp["longitude"] = pd.to_numeric(hosp["longitude"], errors="coerce")
hosp = hosp.dropna(subset=["latitude", "longitude"])
hosp = hosp[hosp["latitude"].between(-90, 90) & hosp["longitude"].between(-180, 180)]
centre_m = centre.to_crs(CRS_METRIC)
county_geom = centre_m.geometry.union_all()
hosp_m = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude),
                           crs="EPSG:4326").to_crs(CRS_METRIC)
hosp_m["distance_to_county_km"] = hosp_m.geometry.distance(county_geom) / 1000
relevant = hosp_m[hosp_m["distance_to_county_km"] <= RADIUS_M / 1000].copy()
relevant = relevant.sort_values(["county", "hospital_id"], na_position="last").reset_index(drop=True)
relevant["map_no"] = np.arange(1, len(relevant) + 1)
relevant["buffer_geometry"] = relevant.geometry.buffer(RADIUS_M)

# Union buffers so overlap is counted once. Tract coverage is surface-area share,
# not population share or a travel-time/service-access measure.
buffer_union = relevant["buffer_geometry"].union_all() if len(relevant) else None
if buffer_union is None:
    centre_m["land_area_within_5km_pct"] = 0.0
else:
    centre_m["land_area_within_5km_pct"] = centre_m.geometry.apply(
        lambda geom: 100 * geom.intersection(buffer_union).area / geom.area if geom.area else np.nan)

# A single tidy CSV: one record per mapped tract plus one record per relevant hospital.
common = ["record_type", "GEOID", "tract_name", "total_population_est",
          "poverty_universe_est", "below_poverty_est", "poverty_rate_pct",
          "tract_area_within_5km_pct", "hospital_id", "hospital_name_recorded",
          "hospital_state", "hospital_county", "hospital_type", "hospital_status",
          "beds", "latitude", "longitude", "distance_to_centre_county_km",
          "buffer_radius_km", "map_no"]
rows = []
for _, r in centre_m.iterrows():
    rows.append(dict(record_type="tract", GEOID=r.GEOID, tract_name=r.NAME,
        total_population_est=r.total_population_est,
        poverty_universe_est=r.poverty_universe_est, below_poverty_est=r.below_poverty_est,
        poverty_rate_pct=r.poverty_rate_pct,
        tract_area_within_5km_pct=r.land_area_within_5km_pct))
for _, r in relevant.iterrows():
    rows.append(dict(record_type="hospital", hospital_id=r.get("hospital_id"),
        hospital_name_recorded=r.get("name"), hospital_state=r.get("state"),
        hospital_county=r.get("county"), hospital_type=r.get("type"),
        hospital_status=r.get("status"), beds=r.get("beds"),
        latitude=r.latitude, longitude=r.longitude,
        distance_to_centre_county_km=r.distance_to_county_km,
        buffer_radius_km=RADIUS_M / 1000, map_no=int(r.map_no)))
pd.DataFrame(rows, columns=common).to_csv(os.path.join(OUT, "map_data.csv"), index=False,
                                                 float_format="%.6f")

# Cartography: tract estimates, full circular 5-km neighborhoods (not county-clipped),
# facility points and county outline. A tract with a zero poverty denominator is gray.
bounds = [0, 5, 10, 20, 40, 60, 100.000001]
colors = ["#fff7bc", "#fee391", "#fec44f", "#fe9929", "#ec7014", "#cc4c02"]
cmap = ListedColormap(colors)
norm = BoundaryNorm(bounds, cmap.N)
fig = plt.figure(figsize=(13.4, 8.4), facecolor="white")
ax = fig.add_axes([0.055, 0.115, 0.67, 0.79])
centre_m.plot(column="poverty_rate_pct", ax=ax, cmap=cmap, norm=norm,
              edgecolor="#68737d", linewidth=0.48, missing_kwds={"color":"#d9dce0"})
# Keep each facility's 5km circle visible, including any part beyond county limits.
for _, r in relevant.iterrows():
    gpd.GeoSeries([r.buffer_geometry], crs=CRS_METRIC).plot(
        ax=ax, facecolor="#5cc8d7", edgecolor="#087e91", alpha=0.25,
        linewidth=1.35, zorder=3)
centre_m.boundary.plot(ax=ax, color="#202d39", linewidth=1.35, zorder=4)
if len(relevant):
    ax.scatter(relevant.geometry.x, relevant.geometry.y, s=60, marker="o",
               c="#123e59", edgecolors="white", linewidths=1.1, zorder=6)
    # Small numbered labels correspond to the facility key in the right-hand panel.
    offsets = [(7, 8), (7, -14), (-22, 7), (8, 8), (-18, -12), (8, -12)]
    for _, r in relevant.iterrows():
        dx, dy = offsets[(int(r.map_no)-1) % len(offsets)]
        ax.annotate(str(int(r.map_no)), (r.geometry.x, r.geometry.y), xytext=(dx,dy),
                    textcoords="offset points", fontsize=8, fontweight="bold",
                    color="#123e59", zorder=7,
                    bbox=dict(boxstyle="circle,pad=0.15", fc="white", ec="#123e59", lw=.7))

xmin, ymin, xmax, ymax = centre_m.total_bounds
pad = 6500
ax.set_xlim(xmin-pad, xmax+pad); ax.set_ylim(ymin-pad, ymax+pad)
ax.set_aspect("equal"); ax.set_axis_off()
ax.set_title("Centre County, Pennsylvania", loc="left", fontsize=17,
             fontweight="bold", color="#1b2c3a", pad=12)
ax.text(0, 1.008, "Tract poverty rate and 5 km radius around recorded OPEN hospitals",
        transform=ax.transAxes, fontsize=10.2, color="#4e5d68", va="bottom")

# North arrow and a simple 10-km scale bar, both in projected metres.
x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
ax.annotate("N", xy=(x1-0.045*(x1-x0), y1-0.055*(y1-y0)),
            xytext=(x1-0.045*(x1-x0), y1-0.13*(y1-y0)), ha="center", va="center",
            arrowprops=dict(arrowstyle="-|>", color="#263845", lw=1.4),
            fontsize=10, fontweight="bold", color="#263845", zorder=9)
sx, sy = x0+0.045*(x1-x0), y0+0.055*(y1-y0)
bar = 10000
ax.plot([sx, sx+bar], [sy, sy], color="#263845", lw=3, solid_capstyle="butt", zorder=9)
ax.plot([sx, sx], [sy-350, sy+350], color="#263845", lw=1, zorder=9)
ax.plot([sx+bar, sx+bar], [sy-350, sy+350], color="#263845", lw=1, zorder=9)
ax.text(sx+bar/2, sy+700, "10 km", ha="center", va="bottom", fontsize=8.5, color="#263845")

# Right-hand legend / notes.
panel = fig.add_axes([0.755, 0.12, 0.225, 0.77]); panel.axis("off")
panel.text(0, .98, "POVERTY RATE", fontsize=10, fontweight="bold", color="#263845", va="top")
for i, (lab, col) in enumerate(zip(["0–5%", "5–10%", "10–20%", "20–40%", "40–60%", "60–100%"], colors)):
    yy = .925 - i*.043
    panel.add_patch(plt.Rectangle((0, yy-.018), .095, .025, transform=panel.transAxes,
                                  color=col, ec="#8a8f91", lw=.3, clip_on=False))
    panel.text(.12, yy-.005, lab, transform=panel.transAxes, fontsize=9, va="center", color="#33434d")
panel.add_patch(plt.Rectangle((0, .645), .095, .025, transform=panel.transAxes,
                              color="#d9dce0", ec="#8a8f91", lw=.3, clip_on=False))
panel.text(.12, .658, "Not available", transform=panel.transAxes, fontsize=9, va="center", color="#33434d")
panel.add_patch(plt.Rectangle((0, .588), .095, .025, transform=panel.transAxes,
                              color="#5cc8d7", alpha=.45, ec="#087e91", lw=1, clip_on=False))
panel.text(.12, .601, "5 km radius", transform=panel.transAxes, fontsize=9, va="center", color="#33434d")
panel.scatter([.047], [.548], transform=panel.transAxes, s=47, marker="o", c="#123e59",
              edgecolors="white", linewidths=.8, clip_on=False)
panel.text(.12, .548, "Recorded OPEN hospital", transform=panel.transAxes, fontsize=9,
           va="center", color="#33434d")

panel.text(0, .49, "OPEN FACILITIES IN RANGE", fontsize=9.5, fontweight="bold",
           color="#263845", va="top")
if len(relevant):
    for i, (_, r) in enumerate(relevant.iterrows()):
        yy = .445 - i*.095
        panel.text(0, yy, f"{int(r.map_no)}  {str(r.get('type','Unknown')).replace('_',' ').title()}",
                   fontsize=9.1, fontweight="bold", color="#1b4055", va="top")
        panel.text(.075, yy-.029,
                   f"{r.get('county','?')} County, {r.get('state','?')}  |  ID {r.get('hospital_id','?')}",
                   fontsize=7.7, color="#52616a", va="top")
        panel.text(.075, yy-.056, f"{r.get('beds','')} beds  ·  name recorded: {r.get('name','')}",
                   fontsize=7.2, color="#68767e", va="top")
else:
    panel.text(0, .445, "No recorded OPEN hospitals within 5 km.", fontsize=8.5, color="#52616a")

note_y = min(.445-len(relevant)*.095-.015, .11)
panel.text(0, note_y,
           "METHOD\nPoverty rate = below-poverty estimate ÷ poverty-universe estimate.\n"
           "Circles are 5 km straight-line radii, not drive-time catchments.\n"
           "Shaded tract overlap is land-area share, not population coverage.\n"
           "Only tracts in Centre County are shaded.",
           fontsize=8.2, color="#52616a", va="top", linespacing=1.45)
fig.text(.055, .035,
         "Sources: supplied Pennsylvania tract boundaries and ACS estimates; supplied hospital records. "
         "Rates are point estimates; no uncertainty intervals supplied.",
         fontsize=8, color="#66747c")
fig.savefig(os.path.join(OUT, "map.png"), dpi=230, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(f"Wrote map.png; {len(centre_m)} Centre tracts, {len(relevant)} relevant OPEN hospitals")
print(f"Outside-county facilities within 5 km: {int((relevant['county'].astype(str).str.casefold() != 'centre').sum())}")
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('saved',len(script))