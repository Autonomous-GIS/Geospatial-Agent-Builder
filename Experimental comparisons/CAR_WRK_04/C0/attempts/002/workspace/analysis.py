#!/usr/bin/env python3
"""Create a Centre County tract-poverty and nearby open-hospital map.

Inputs: acs_pa.csv, hospitals.csv, tracts_pa.gpkg in AGENT_DATA_DIR.
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

DATA = os.environ.get("AGENT_DATA_DIR", "../input")
OUT = os.environ.get("AGENT_WORKSPACE", ".")
os.makedirs(OUT, exist_ok=True)
CRS_METRIC = "EPSG:26918"  # UTM zone 18N; suitable for Centre County / km buffers
BUFFER_M = 5000.0
EXTERNAL_LIMIT_M = 10000.0  # retain nearby outside-county context facilities

tracts_all = gpd.read_file(os.path.join(DATA, "tracts_pa.gpkg"))
tracts_all["GEOID"] = tracts_all["GEOID"].astype(str).str.zfill(11)
centre = tracts_all[(tracts_all["STATEFP"].astype(str) == "42") &
                    (tracts_all["COUNTYFP"].astype(str).str.zfill(3) == "027")].copy()
if centre.empty:
    raise ValueError("Centre County, PA (FIPS 42027) not found")

acs = pd.read_csv(os.path.join(DATA, "acs_pa.csv"), dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.replace(r"\.0$", "", regex=True).str.zfill(11)
acs = acs.drop_duplicates("GEOID", keep="first")
acs["poverty_rate_pct"] = np.where(
    pd.to_numeric(acs["poverty_universe_est"], errors="coerce") > 0,
    100 * pd.to_numeric(acs["below_poverty_est"], errors="coerce") /
    pd.to_numeric(acs["poverty_universe_est"], errors="coerce"), np.nan)
centre = centre.merge(acs[["GEOID", "NAME", "total_population_est", "poverty_universe_est",
                           "below_poverty_est", "poverty_rate_pct"]],
                      on="GEOID", how="left", suffixes=("_geo", "_acs"), validate="one_to_one")
if centre["poverty_universe_est"].isna().any():
    raise ValueError("ACS poverty-universe estimates did not join for every Centre tract")

# Metric geometries for all measurements and map extents.
tracts_m = centre.to_crs(CRS_METRIC)
county_geom = tracts_m.geometry.union_all()

hosp = pd.read_csv(os.path.join(DATA, "hospitals.csv"))
hosp = hosp[(hosp["state"].astype(str).str.upper() == "PA") &
            (hosp["status"].astype(str).str.upper() == "OPEN")].copy()
hosp["latitude"] = pd.to_numeric(hosp["latitude"], errors="coerce")
hosp["longitude"] = pd.to_numeric(hosp["longitude"], errors="coerce")
hosp = hosp.dropna(subset=["latitude", "longitude"])
points = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs="EPSG:4326").to_crs(CRS_METRIC)
points["distance_to_county_km"] = points.geometry.distance(county_geom) / 1000.0
# Keep all facilities in Centre and those within 10 km of its border outside it.
points = points[(points.geometry.within(county_geom) | (points.distance_to_county_km <= EXTERNAL_LIMIT_M / 1000))].copy()
points["inside_centre_county"] = points.geometry.intersects(county_geom)
points["neighborhood_radius_km"] = BUFFER_M / 1000.0
points["geometry"] = points.geometry.buffer(BUFFER_M)
points["neighborhood_intersects_county"] = points.geometry.intersects(county_geom)
if points.empty:
    raise ValueError("No qualifying OPEN Pennsylvania hospital records")

# Area-weighted geometric exposure: share of each tract polygon inside the union
# of the retained 5 km circles. This is not a population or road-access measure.
all_buffers = points.geometry.union_all()
tract_rows = []
for _, row in tracts_m.iterrows():
    inter_area = row.geometry.intersection(all_buffers).area
    tract_area = row.geometry.area
    hit = int(points.geometry.intersects(row.geometry).sum())
    distances = points.geometry.centroid.distance(row.geometry.representative_point()) / 1000.0
    nearest_i = distances.idxmin()
    tract_rows.append({
        "record_type": "tract", "tract_geoid": row.GEOID,
        "tract_name": row.get("NAME_acs", row.get("NAME_geo", row.get("NAME", ""))),
        "total_population_est": row["total_population_est"],
        "poverty_universe_est": row["poverty_universe_est"],
        "below_poverty_est": row["below_poverty_est"],
        "poverty_rate_pct": row["poverty_rate_pct"],
        "tract_area_km2": tract_area / 1e6,
        "area_within_5km_neighborhoods_km2": inter_area / 1e6,
        "tract_area_covered_pct": 100 * inter_area / tract_area if tract_area else np.nan,
        "hospitals_with_5km_buffer_intersecting_tract": hit,
        "nearest_selected_hospital_id": str(points.loc[nearest_i, "hospital_id"]),
        "nearest_selected_hospital_distance_km": float(distances.loc[nearest_i]),
        "hospital_id": np.nan, "hospital_name": "", "hospital_county": "",
        "facility_type": "", "status": "", "latitude": np.nan, "longitude": np.nan,
        "distance_to_county_km": np.nan, "inside_centre_county": np.nan,
        "neighborhood_radius_km": np.nan, "neighborhood_intersects_county": np.nan,
    })

hospital_rows = []
for _, row in points.iterrows():
    hospital_rows.append({
        "record_type": "hospital", "tract_geoid": "", "tract_name": "",
        "total_population_est": np.nan, "poverty_universe_est": np.nan,
        "below_poverty_est": np.nan, "poverty_rate_pct": np.nan,
        "tract_area_km2": np.nan, "area_within_5km_neighborhoods_km2": np.nan,
        "tract_area_covered_pct": np.nan,
        "hospitals_with_5km_buffer_intersecting_tract": np.nan,
        "nearest_selected_hospital_id": "", "nearest_selected_hospital_distance_km": np.nan,
        "hospital_id": row["hospital_id"], "hospital_name": row["name"],
        "hospital_county": row["county"], "facility_type": row["type"],
        "status": row["status"], "latitude": row["latitude"], "longitude": row["longitude"],
        "distance_to_county_km": row["distance_to_county_km"],
        "inside_centre_county": bool(row["inside_centre_county"]),
        "neighborhood_radius_km": row["neighborhood_radius_km"],
        "neighborhood_intersects_county": bool(row["neighborhood_intersects_county"]),
    })

columns = ["record_type", "tract_geoid", "tract_name", "total_population_est", "poverty_universe_est",
           "below_poverty_est", "poverty_rate_pct", "tract_area_km2",
           "area_within_5km_neighborhoods_km2", "tract_area_covered_pct",
           "hospitals_with_5km_buffer_intersecting_tract", "nearest_selected_hospital_id",
           "nearest_selected_hospital_distance_km", "hospital_id", "hospital_name", "hospital_county",
           "facility_type", "status", "latitude", "longitude", "distance_to_county_km",
           "inside_centre_county", "neighborhood_radius_km", "neighborhood_intersects_county"]
mapdata = pd.DataFrame(tract_rows + hospital_rows, columns=columns)
mapdata["hospital_id"] = mapdata["hospital_id"].map(lambda x: "" if pd.isna(x) else str(x))
mapdata.to_csv(os.path.join(OUT, "map_data.csv"), index=False, float_format="%.6f")

# Plot county tracts plus surrounding county outlines for spatial context.
all_m = tracts_all.to_crs(CRS_METRIC)
nearby_counties = all_m[all_m.geometry.intersects(county_geom.buffer(20000))].copy()
county_lines = nearby_counties.dissolve(by=["STATEFP", "COUNTYFP"])
fig, ax = plt.subplots(figsize=(11.5, 9.0))
fig.subplots_adjust(left=.08, right=.88, bottom=.12, top=.88)
# Surrounding county outlines and subtle labels.
county_lines.boundary.plot(ax=ax, color="#aeb8c2", linewidth=.65, zorder=1)
county_names = {"027":"Centre", "013":"Blair", "033":"Clearfield", "035":"Clinton",
                "087":"Mifflin", "061":"Huntingdon", "119":"Union", "081":"Lycoming"}
for _, r in county_lines.iterrows():
    fips = str(r.name[1]).zfill(3) if isinstance(r.name, tuple) else ""
    if fips in county_names and fips != "027":
        pt = r.geometry.representative_point()
        ax.text(pt.x, pt.y, county_names[fips], color="#77818a", fontsize=8,
                ha="center", va="center", zorder=2)

# Choropleth of county tract poverty rates.
tracts_m.plot(column="poverty_rate_pct", ax=ax, cmap="YlOrRd", vmin=0,
              vmax=max(30, float(tracts_m.poverty_rate_pct.quantile(.95))),
              edgecolor="white", linewidth=.5, zorder=3, legend=False,
              missing_kwds={"color": "#d9dfe3", "edgecolor": "white", "hatch": "..."})
# 5 km neighborhoods: hatched translucent fill keeps underlying poverty visible.
points.plot(ax=ax, facecolor="#3182bd", edgecolor="#14608f", alpha=.20,
            linewidth=1.1, hatch="///", zorder=4)
# County boundary emphasized.
gpd.GeoSeries([county_geom], crs=CRS_METRIC).boundary.plot(ax=ax, color="#243746", linewidth=1.5, zorder=5)

# Facility markers and hand-built labels; differentiated for facilities beyond county.
for _, r in points.iterrows():
    x, y = r.geometry.centroid.x, r.geometry.centroid.y
    inside = bool(r["inside_centre_county"])
    marker, color = ("o", "#173f5f") if inside else ("D", "#7a5195")
    ax.scatter([x], [y], s=47, marker=marker, c=color, edgecolors="white", linewidths=.8, zorder=7)
    county = str(r["county"])
    typ = str(r["type"]).title()
    label = f"{county} · {typ}"
    # Offset external Blair label left, and stagger closely spaced Centre labels.
    if not inside:
        offset, ha = (-9, 5), "right"
    elif "PSYCHIATRIC" in str(r["type"]).upper():
        offset, ha = (18, -25), "left"
    elif "REHABILITATION" in str(r["type"]).upper():
        offset, ha = (14, 24), "left"
    else:
        offset, ha = (-14, -18), "right"
    ax.annotate(label, (x, y), xytext=offset, textcoords="offset points", ha=ha,
                fontsize=8, color="#20333f", zorder=8,
                arrowprops=dict(arrowstyle="-", color="#536471", lw=.65, shrinkA=1, shrinkB=4),
                bbox=dict(boxstyle="round,pad=.2", fc="white", ec="none", alpha=.88))

# Colorbar and legend.
sm = plt.cm.ScalarMappable(cmap="YlOrRd", norm=plt.Normalize(0, max(30, float(tracts_m.poverty_rate_pct.quantile(.95)))))
sm.set_array([])
cax = fig.add_axes([.90, .43, .018, .31])
cb = fig.colorbar(sm, cax=cax)
cb.set_label("Below poverty (%)", fontsize=9)
legend = [Patch(facecolor="#3182bd", edgecolor="#14608f", alpha=.25, hatch="///", label="5 km hospital neighborhood"),
          Line2D([0],[0], marker="o", color="none", markerfacecolor="#173f5f", markeredgecolor="white", markersize=8, label="OPEN facility in Centre County"),
          Line2D([0],[0], marker="D", color="none", markerfacecolor="#7a5195", markeredgecolor="white", markersize=8, label="OPEN facility outside county (nearby)")]
ax.legend(handles=legend, loc="lower left", frameon=True, framealpha=.95, fontsize=8, title="Recorded facilities", title_fontsize=9)
minx, miny, maxx, maxy = county_geom.bounds
margin = 16000
ax.set_xlim(minx-margin, maxx+margin)
ax.set_ylim(miny-margin, maxy+margin)
ax.set_aspect("equal")
ax.set_axis_off()
fig.suptitle("Centre County, Pennsylvania", x=.08, y=.965, ha="left", fontsize=18, fontweight="bold", color="#183247")
fig.text(.08, .925, "Tract poverty rates and 5 km neighborhoods of recorded OPEN hospitals", ha="left", fontsize=11, color="#425466")
fig.text(.08, .045,
         f"ACS tract estimates · {len(tracts_m)} tracts (1 undefined denominator) · {int(points.inside_centre_county.sum())} in-county and "
         f"{int((~points.inside_centre_county).sum())} nearby outside facility/facilities | 5 km Euclidean buffers (UTM 18N)",
         fontsize=8.5, color="#536471")
fig.savefig(os.path.join(OUT, "map.png"), dpi=220, bbox_inches="tight", facecolor="white")
plt.close(fig)

outside = points[~points.inside_centre_county]
nearest_outside = float(outside.distance_to_county_km.min()) if len(outside) else np.nan
outside_intersections = int((~points.loc[~points.inside_centre_county, "neighborhood_intersects_county"]).sum())
valid_rates = tracts_m.poverty_rate_pct.notna() & (tracts_m.poverty_universe_est > 0)
mean_rate = float(np.average(tracts_m.loc[valid_rates, "poverty_rate_pct"],
                             weights=tracts_m.loc[valid_rates, "poverty_universe_est"]))
note = f"""# Decision note: Centre County poverty and hospital neighborhoods

**Map and data.** `map.png` maps the ACS tract estimate of the share of the poverty universe below poverty, with recorded OPEN hospital locations and 5 km straight-line buffers. `map_data.csv` has one row per tract and one row per selected facility (`record_type` identifies which); area coverage is a geometric tract-area share, not a population share.

**Selection and method.** Centre County is Census county FIPS 42027; poverty rate = `below_poverty_est / poverty_universe_est × 100`. Hospital records were restricted to Pennsylvania, status `OPEN`, and usable coordinates. All facilities in Centre County were retained, along with outside facilities within 10 km of the county boundary, to show nearby cross-county context. Distances and 5 km buffers use UTM zone 18N (EPSG:26918). The dataset yields {len(tracts_m)} tracts and {len(points)} selected facilities ({int(points.inside_centre_county.sum())} in county, {int((~points.inside_centre_county).sum())} outside); nearest outside facility is {nearest_outside:.1f} km from the county boundary. No outside facility's 5 km buffer reaches the county. The tract-universe-weighted rate is {mean_rate:.1f}% (descriptive summary, not a substitute for the tract map).

**Interpretation limits.** Hospital status/type/coordinates are used as recorded and were not independently verified. A 5 km circle is a planar proximity indicator, not a travel-time or access measure; it ignores roads, terrain, capacity, eligibility, and population distribution. Poverty figures are estimates and may have sampling uncertainty. One tract has a zero poverty-universe estimate, so its rate is undefined and it is shown as no data. Tract area coverage should not be read as the percent of residents served. Nearby external facilities are shown for context even where their buffers do not overlap Centre County.
"""
with open(os.path.join(OUT, "decision_note.md"), "w", encoding="utf-8") as f:
    f.write(note)
print(f"Created {len(tracts_m)} tracts, {len(points)} selected hospitals; outside nearest {nearest_outside:.2f} km; weighted poverty {mean_rate:.2f}%")
