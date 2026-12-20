import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build Centre County poverty and recorded OPEN hospital-neighborhood map.
Inputs are read-only files in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
TRACT_FILE = DATA / "tracts_pa.gpkg"
ACS_FILE = DATA / "acs_pa.csv"
HOSP_FILE = DATA / "hospitals.csv"
TARGET_CRS = "EPSG:26918"  # NAD83 / UTM zone 18N; metre-based for local distances/areas
RADIUS_M = 5000.0
COUNTY_FIPS = "027"
STATE_FIPS = "42"

# Geography and table: enforce one record per tract and a one-to-one join.
tracts_all = gpd.read_file(TRACT_FILE)
assert "GEOID" in tracts_all and tracts_all.crs is not None
tracts_all["GEOID"] = tracts_all["GEOID"].astype(str).str.zfill(11)
tracts = tracts_all.loc[(tracts_all["STATEFP"].astype(str) == STATE_FIPS) &
                        (tracts_all["COUNTYFP"].astype(str).str.zfill(3) == COUNTY_FIPS)].copy()
assert len(tracts) > 0 and tracts.GEOID.is_unique
acs = pd.read_csv(ACS_FILE, dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.zfill(11)
acs = acs.loc[(acs["state"] == 42) & (acs["county"] == 27)].copy()
if acs.GEOID.duplicated().any():
    raise ValueError("ACS table has duplicate Centre County GEOIDs")
joined = tracts.merge(acs, on="GEOID", how="left", suffixes=("_geo", "_acs"), validate="one_to_one")
if joined["poverty_universe_est"].isna().any():
    raise ValueError("One or more county tracts did not match the ACS table")
joined["poverty_rate_pct"] = np.where(
    joined["poverty_universe_est"] > 0,
    100 * joined["below_poverty_est"] / joined["poverty_universe_est"], np.nan)

# Record the classification for mapping: five fixed, transparent percentage ranges.
# Right-inclusive bins: <=5, (5,10], (10,15], (15,25], >25.
bins = [-np.inf, 5, 10, 15, 25, np.inf]
labels = ["≤5%", ">5–10%", ">10–15%", ">15–25%", ">25%"]
joined["poverty_class"] = pd.cut(joined["poverty_rate_pct"], bins=bins, labels=labels, right=True)

# Project before spatial distance/buffer/area operations.
tracts_m = joined.to_crs(TARGET_CRS)
county_geom = tracts_m.geometry.union_all()
county_buffer = county_geom.buffer(RADIUS_M)

h = pd.read_csv(HOSP_FILE)
# Only locally relevant PA facilities with status exactly recorded as OPEN.
h["latitude"] = pd.to_numeric(h["latitude"], errors="coerce")
h["longitude"] = pd.to_numeric(h["longitude"], errors="coerce")
h = h.loc[(h["state"].astype(str).str.upper() == "PA") &
          (h["status"].astype(str).str.upper() == "OPEN") &
          h["latitude"].between(-90, 90) & h["longitude"].between(-180, 180)].copy()
hg = gpd.GeoDataFrame(h, geometry=gpd.points_from_xy(h.longitude, h.latitude), crs="EPSG:4326").to_crs(TARGET_CRS)
# Include facilities outside county, but retain only points within 5km of county (whose
# 5km point-buffer can intersect the county). This avoids mapping unrelated statewide sites.
hg = hg.loc[hg.geometry.distance(county_geom) <= RADIUS_M + 1e-6].copy()
hg["within_centre_county"] = hg.geometry.within(county_geom)
hg["buffer_geometry"] = hg.geometry.buffer(RADIUS_M)
if len(hg):
    coverage_union = hg["buffer_geometry"].union_all()
else:
    coverage_union = county_geom.intersection(county_geom.buffer(0))  # empty-safe fallback

# Area share in the union of all hospital neighborhoods; facility count/IDs count
# each distinct neighborhood intersecting each tract, not fractional facilities.
coverage_pct, count_list, id_list = [], [], []
for _, row in tracts_m.iterrows():
    geom = row.geometry
    area = geom.area
    covered = geom.intersection(coverage_union).area if len(hg) else 0.0
    coverage_pct.append(100 * covered / area if area > 0 else np.nan)
    hit = hg.loc[hg["buffer_geometry"].intersects(geom)] if len(hg) else hg
    count_list.append(len(hit))
    id_list.append(";".join(hit["hospital_id"].astype(str).tolist()))
tracts_m["area_in_5km_neighborhoods_pct"] = coverage_pct
tracts_m["overlapping_open_hospital_neighborhood_count"] = count_list
tracts_m["overlapping_open_hospital_ids"] = id_list
tract_centroids = tracts_m.geometry.centroid
nearest_d, nearest_ids = [], []
for pt in tract_centroids:
    if len(hg):
        ds = hg.geometry.distance(pt)
        j = ds.idxmin()
        nearest_d.append(float(ds.loc[j] / 1000))
        nearest_ids.append(str(hg.loc[j, "hospital_id"]))
    else:
        nearest_d.append(np.nan); nearest_ids.append("")
tracts_m["nearest_open_hospital_centroid_km"] = nearest_d
tracts_m["nearest_open_hospital_id"] = nearest_ids
tracts_m["any_5km_neighborhood_intersection"] = tracts_m["area_in_5km_neighborhoods_pct"] > 0

# Long-form-ready tract data, one row per tract, with source estimates and computed indicators.
keep = ["GEOID", "NAME_acs", "total_population_est", "median_household_income_usd_est",
        "poverty_universe_est", "below_poverty_est", "poverty_rate_pct", "poverty_class",
        "any_5km_neighborhood_intersection", "area_in_5km_neighborhoods_pct",
        "overlapping_open_hospital_neighborhood_count", "overlapping_open_hospital_ids",
        "nearest_open_hospital_centroid_km", "nearest_open_hospital_id"]
tract_csv = tracts_m[keep].rename(columns={"NAME_acs": "acs_tract_name"})
tract_csv.to_csv(OUT / "map_data.csv", index=False, na_rep="")

# Map: county tracts are thematic; surrounding county outlines provide context. Buffers
# extend beyond the county so adjacent facilities' full 5km neighborhoods are visible.
fig, ax = plt.subplots(figsize=(11, 10))
colors = ["#fff7bc", "#fee391", "#fec44f", "#fe9929", "#cc4c02"]
cmap = ListedColormap(colors)
# Context county boundaries, derived by dissolving the complete PA tract layer.
all_m = tracts_all.to_crs(TARGET_CRS)
county_bounds = all_m.dissolve(by=["STATEFP", "COUNTYFP"])
view = county_geom.buffer(9000)
ctx = county_bounds.loc[county_bounds.intersects(view)]
ctx.boundary.plot(ax=ax, color="#c7cbd0", linewidth=0.65, zorder=1)
# Draw each poverty band separately for explicit fixed classes; no-data is distinct.
for i, lab in enumerate(labels):
    part = tracts_m.loc[tracts_m["poverty_class"] == lab]
    if len(part):
        part.plot(ax=ax, color=colors[i], edgecolor="white", linewidth=0.36, zorder=2)
missing = tracts_m.loc[tracts_m["poverty_rate_pct"].isna()]
if len(missing):
    missing.plot(ax=ax, color="#d9d9d9", edgecolor="white", linewidth=0.36, hatch="///", zorder=2)
# 5km circles; drawing full buffers intentionally shows service areas outside the county.
if len(hg):
    buffers = gpd.GeoSeries(hg["buffer_geometry"], crs=TARGET_CRS)
    buffers.plot(ax=ax, color="#3b82b8", edgecolor="#17618e", linewidth=0.8,
                 alpha=0.24, zorder=3)
# Emphasize county perimeter and tract boundaries over translucent neighborhood shading.
gpd.GeoSeries([county_geom], crs=TARGET_CRS).boundary.plot(ax=ax, color="#283747", linewidth=1.5, zorder=4)
tracts_m.boundary.plot(ax=ax, color="#65727e", linewidth=0.25, alpha=0.75, zorder=4)
# Facilities within county are circles; outside-county facilities are triangles.
inside = hg.loc[hg["within_centre_county"]]
outside = hg.loc[~hg["within_centre_county"]]
if len(inside):
    inside.plot(ax=ax, color="#132f4c", edgecolor="white", linewidth=0.65, markersize=42,
                marker="o", zorder=5)
if len(outside):
    outside.plot(ax=ax, color="#a33b20", edgecolor="white", linewidth=0.65, markersize=54,
                 marker="^", zorder=5)

# Extent provides neighboring context while centering Centre County.
minx, miny, maxx, maxy = county_geom.bounds
padx = max((maxx-minx)*0.12, 9000); pady = max((maxy-miny)*0.12, 9000)
ax.set_xlim(minx-padx, maxx+padx); ax.set_ylim(miny-pady, maxy+pady)
ax.set_aspect("equal")
ax.set_axis_off()
ax.set_title("Centre County, Pennsylvania\nPoverty rate and 5 km neighborhoods of recorded OPEN hospitals",
             loc="left", fontsize=16, fontweight="bold", pad=14)
# Compact multi-part legend, with explicit rate ranges and coverage meaning.
handles = [Patch(facecolor=colors[i], edgecolor="#999999", label=labels[i]) for i in range(5)]
handles.append(Patch(facecolor="#d9d9d9", edgecolor="#999999", hatch="///", label="No valid denominator"))
handles += [Patch(facecolor="#3b82b8", edgecolor="#17618e", alpha=0.24, label="5 km from recorded OPEN hospital"),
            Line2D([0],[0], marker="o", linestyle="", markerfacecolor="#132f4c", markeredgecolor="white", markersize=8, label="OPEN hospital inside county"),
            Line2D([0],[0], marker="^", linestyle="", markerfacecolor="#a33b20", markeredgecolor="white", markersize=8, label="OPEN hospital outside county")]
leg = ax.legend(handles=handles, title="Tract poverty rate (% below poverty) / facilities",
                loc="lower left", frameon=True, framealpha=0.96, fontsize=8.5, title_fontsize=9,
                ncol=1, borderpad=0.8, labelspacing=0.6)
leg.set_zorder(10)
# Scale bar in projected metres.
bar_len = 10000
x0 = minx - padx*0.68
y0 = miny - pady*0.68
ax.plot([x0, x0+bar_len], [y0, y0], color="#202020", linewidth=2.2, zorder=8)
ax.plot([x0, x0], [y0-450, y0+450], color="#202020", linewidth=1.4, zorder=8)
ax.plot([x0+bar_len, x0+bar_len], [y0-450, y0+450], color="#202020", linewidth=1.4, zorder=8)
ax.text(x0+bar_len/2, y0+1000, "10 km", ha="center", va="bottom", fontsize=8.5, color="#202020")
fig.text(0.012, 0.012,
         "Poverty = below_poverty_est / poverty_universe_est; ACS vintage not supplied. "
         "Hospital status reflects the supplied file; 5 km is a straight-line point buffer, not travel time. "
         "Sources: supplied ACS estimates, Pennsylvania tract geography, and hospital register.",
         ha="left", va="bottom", fontsize=7.8, color="#333333", wrap=True)
fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.07)
fig.savefig(OUT / "map.png", dpi=250, bbox_inches="tight", facecolor="white")
plt.close(fig)

# Checks: one row/map feature per geography, finite rates when defined, and all point
# buffers relevant to county included. Report concise validation summary.
assert len(tract_csv) == len(tracts) and tract_csv.GEOID.is_unique
assert tract_csv["poverty_rate_pct"].dropna().map(np.isfinite).all()
assert (tract_csv["area_in_5km_neighborhoods_pct"].between(0, 100 + 1e-6)).all()
assert len(hg) == 0 or (hg.geometry.distance(county_geom) <= RADIUS_M + 1e-6).all()
print(f"Wrote map.png, map_data.csv; {len(tracts)} tracts, {len(hg)} relevant recorded OPEN PA hospitals, "
      f"{int(tract_csv.any_5km_neighborhood_intersection.sum())} tracts intersect a 5km neighborhood, "
      f"{int(tract_csv.poverty_rate_pct.isna().sum())} missing poverty rates.")
'''
open(os.path.join(W,'analysis.py'),'w').write(script)
print('saved',len(script))