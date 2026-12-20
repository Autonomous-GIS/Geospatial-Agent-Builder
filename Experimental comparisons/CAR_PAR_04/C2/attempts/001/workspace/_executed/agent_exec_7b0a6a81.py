import os,pathlib,textwrap
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Build a proportional-symbol map of OPEN hospital records in Pima County, AZ.
Inputs are assigned local files; outputs are map.png and map_data.csv in Workspace.
"""
import os, json
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle
from shapely.geometry import shape, Point

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
HOSPITALS = DATA / "hospitals.csv"
COUNTIES = DATA / "counties.geojson"
OUT_CSV = OUT / "map_data.csv"
OUT_PNG = OUT / "map.png"

# Filter at the supplied record grain; do not aggregate or collapse coincident records.
df = pd.read_csv(HOSPITALS)
need = {"hospital_id", "name", "state", "county", "county_fips", "latitude", "longitude", "beds", "status", "source"}
missing = need - set(df.columns)
if missing:
    raise ValueError(f"Missing required hospital columns: {sorted(missing)}")
sel = df.loc[(df.state == "AZ") & (df.county == "Pima") & (df.status == "OPEN")].copy()
if sel.empty or sel.hospital_id.duplicated().any():
    raise ValueError("Selected records are empty or hospital_id is not unique")
if not (sel.county_fips == 4019).all():
    raise ValueError("Selected county FIPS does not consistently identify Pima County")
if sel[["latitude", "longitude"]].isna().any().any() or not sel.latitude.between(-90,90).all() or not sel.longitude.between(-180,180).all():
    raise ValueError("Invalid/missing point coordinates")
sel["beds"] = pd.to_numeric(sel.beds, errors="raise")
if (sel.beds.dropna() < 0).any():
    raise ValueError("Negative capacity cannot be encoded as proportional area")
sel["capacity_status"] = np.select(
    [sel.beds.isna(), sel.beds.eq(0)], ["unknown", "recorded_zero"], default="known_positive")
# Keep original input attributes and add explicit null/zero/positive distinction.
sel.to_csv(OUT_CSV, index=False, na_rep="")

# County input explicitly declares CRS84 (lon/lat). Pima chosen by Census GEOID.
with open(COUNTIES, encoding="utf-8") as f:
    gj = json.load(f)
county_rows = []
for feat in gj["features"]:
    props = feat["properties"]
    if props.get("STATEFP") == "04":
        county_rows.append({**props, "geometry": shape(feat["geometry"])})
az = gpd.GeoDataFrame(county_rows, geometry="geometry", crs="OGC:CRS84")
pima = az.loc[az.GEOID == "04019"]
if len(pima) != 1:
    raise ValueError(f"Expected exactly one Arizona Pima boundary; found {len(pima)}")
crs_map = "EPSG:26912"  # NAD83 / UTM zone 12N, regional overview in southern Arizona.
az_m = az.to_crs(crs_map)
pima_m = az_m.loc[az_m.GEOID == "04019"]
points_ll = gpd.GeoDataFrame(sel.copy(), geometry=gpd.points_from_xy(sel.longitude, sel.latitude), crs="OGC:CRS84")
pts = points_ll.to_crs(crs_map)
# Geofalsification: all supplied hospital locations should fall in assigned county polygon.
inside = pts.geometry.map(lambda p: p.intersects(pima_m.geometry.iloc[0]))
if not inside.all():
    raise ValueError(f"{int((~inside).sum())} selected points fall outside Pima County boundary")

positive = pts.loc[pts.capacity_status == "known_positive"].copy()
unknown = pts.loc[pts.capacity_status == "unknown"].copy()
zero = pts.loc[pts.capacity_status == "recorded_zero"].copy()
MAX_AREA = 720.0  # Matplotlib scatter marker area, points squared, for max observed beds.
max_beds = float(positive.beds.max()) if len(positive) else 0.0
AREA_PER_BED = MAX_AREA / max_beds if max_beds else 0.0

def marker_area(value):
    """Literal proportional area in pt^2; no nonlinear transform or cap."""
    return AREA_PER_BED * float(value)

if max_beds:
    test_ratio = marker_area(4) / marker_area(1)
    assert np.isclose(test_ratio, 4.0)
assert np.isclose(marker_area(max_beds), MAX_AREA) if max_beds else True
assert all(np.isfinite([marker_area(v) for v in positive.beds]))

fig = plt.figure(figsize=(13, 9), facecolor="white")
ax = fig.add_axes([0.035, 0.075, 0.62, 0.84])
# County context first; boundaries and hospital marks share projected coordinates.
az_m.plot(ax=ax, color="#f1f3f4", edgecolor="#c2cbd0", linewidth=0.65, zorder=1)
pima_m.plot(ax=ax, color="#fbfaf5", edgecolor="#314b59", linewidth=1.7, zorder=2)

# Bubble area is proportional to recorded positive bed count. Largest first leaves
# smaller bubbles visible; no positional jitter is used. Unknown and zero have
# separate non-area symbols and are never treated as numeric zero.
if len(positive):
    positive = positive.assign(_s=positive.beds.map(marker_area)).sort_values("_s", ascending=False)
    ax.scatter(positive.geometry.x, positive.geometry.y, s=positive._s,
               facecolor="#2c7fb8", edgecolor="white", linewidth=0.7,
               alpha=0.86, zorder=4)
if len(zero):
    ax.scatter(zero.geometry.x, zero.geometry.y, marker="D", s=42,
               facecolor="white", edgecolor="#243746", linewidth=1.2, zorder=5)
if len(unknown):
    ax.scatter(unknown.geometry.x, unknown.geometry.y, marker="X", s=60,
               color="#c4512a", linewidth=1.5, zorder=6)

# Overview extent around county; inset enlarges the dense Tucson-area cluster without shifting marks.
minx, miny, maxx, maxy = pima_m.total_bounds
padx, pady = (maxx-minx)*0.045, (maxy-miny)*0.045
ax.set_xlim(minx-padx, maxx+padx); ax.set_ylim(miny-pady, maxy+pady)
ax.set_aspect("equal", adjustable="box")
ax.set_axis_off()
ax.set_title("Pima County, Arizona", fontsize=13, weight="bold", loc="left", pad=8)

# Tucson detail window is defined spatially, not by moving any records.
inset = fig.add_axes([0.675, 0.555, 0.295, 0.315], facecolor="white")
az_m.plot(ax=inset, color="#f1f3f4", edgecolor="#c2cbd0", linewidth=0.45, zorder=1)
pima_m.plot(ax=inset, color="#fbfaf5", edgecolor="#314b59", linewidth=1.0, zorder=2)
if len(positive):
    inset.scatter(positive.geometry.x, positive.geometry.y, s=positive._s,
                  facecolor="#2c7fb8", edgecolor="white", linewidth=0.7,
                  alpha=0.86, zorder=4)
if len(zero):
    inset.scatter(zero.geometry.x, zero.geometry.y, marker="D", s=42,
                  facecolor="white", edgecolor="#243746", linewidth=1.2, zorder=5)
if len(unknown):
    inset.scatter(unknown.geometry.x, unknown.geometry.y, marker="X", s=60,
                  color="#c4512a", linewidth=1.5, zorder=6)
inset.set_xlim(-111.17, -110.72) # UTM bounds derived from lon/lat window below.
inset.set_ylim(0,1)  # replaced after transforming the specified geographic window
# Project a geographic bounding window to same CRS; use its bounds.
window = gpd.GeoSeries([Point(-111.17,32.04),Point(-110.72,32.04),Point(-111.17,32.57),Point(-110.72,32.57)], crs="OGC:CRS84").to_crs(crs_map)
inset.set_xlim(window.x.min(), window.x.max()); inset.set_ylim(window.y.min(), window.y.max())
inset.set_aspect("equal", adjustable="box")
inset.set_xticks([]); inset.set_yticks([])
inset.set_title("Tucson area · detail", fontsize=10, weight="bold", loc="left", pad=4)
for spine in inset.spines.values():
    spine.set_edgecolor("#61747c"); spine.set_linewidth(0.8)

# Legend uses the same scatter s formula (circle diameter is sqrt(s) pt).
leg = fig.add_axes([0.685, 0.145, 0.29, 0.34]); leg.set_axis_off()
leg.text(0, 1.00, "RECORDED BEDS", fontsize=10, weight="bold", color="#263c48", va="top")
leg.text(0, 0.90, "Bubble area ∝ bed count", fontsize=9, color="#394c55", va="top")
legend_vals = [50, 250, 500]
legend_vals = [v for v in legend_vals if max_beds and v <= max_beds]
if max_beds and max_beds not in legend_vals:
    # retain useful representative levels but ensure largest example is <= observed maximum
    legend_vals.append(int(max_beds))
legend_vals = sorted(set(legend_vals))
# Circle examples are spaced vertically according to their rendered radius.
y0 = 0.76
for i, v in enumerate(legend_vals):
    rad_pt = np.sqrt(marker_area(v)) / 2.0
    y = y0 - i*0.17
    leg.add_patch(Circle((0.10, y), radius=rad_pt/72.0, transform=leg.transAxes,
                         facecolor="#2c7fb8", edgecolor="white", linewidth=0.7, alpha=0.86))
    leg.text(0.23, y, f"{v:,} beds", transform=leg.transAxes, va="center", fontsize=9)
leg.scatter([0.10], [0.19], transform=leg.transAxes, marker="X", s=60, color="#c4512a", clip_on=False)
leg.text(0.23, 0.19, f"Unknown capacity ({len(unknown)})", transform=leg.transAxes, va="center", fontsize=9)
leg.scatter([0.10], [0.07], transform=leg.transAxes, marker="D", s=42, facecolor="white", edgecolor="#243746", linewidth=1.2, clip_on=False)
zero_text = f"Recorded zero beds ({len(zero)} in data)"
leg.text(0.23, 0.07, zero_text, transform=leg.transAxes, va="center", fontsize=9)

fig.suptitle("OPEN hospital records · known bed capacity", x=0.04, y=0.975,
             ha="left", fontsize=19, weight="bold", color="#183744")
fig.text(0.04, 0.935,
         f"Pima County, Arizona  |  {len(sel)} records  ·  {len(positive)} positive, {len(unknown)} unknown, {len(zero)} recorded zero",
         fontsize=10, color="#455a64")
fig.text(0.04, 0.025,
         "Source: assigned hospitals.csv and counties.geojson. Status and locations are as supplied; extract date not provided. "
         "Symbols locate hospital records, not the distribution of patients. Positive-bed circles are display-area proportional; unknown and zero use distinct symbols.",
         fontsize=8, color="#4d5c62", ha="left", va="bottom", wrap=True)
fig.savefig(OUT_PNG, dpi=220, facecolor="white")
plt.close(fig)

# Machine-check output row count, status distinctions, and file existence.
re = pd.read_csv(OUT_CSV)
assert len(re) == len(sel) and re.hospital_id.is_unique
assert (re.capacity_status == "unknown").sum() == int(sel.beds.isna().sum())
assert (re.capacity_status == "recorded_zero").sum() == int(sel.beds.eq(0).sum())
assert OUT_PNG.exists() and OUT_PNG.stat().st_size > 10000
print({"records":len(sel), "positive":len(positive), "unknown":len(unknown), "zero":len(zero),
       "max_beds":max_beds, "area_per_bed_pt2":AREA_PER_BED,
       "png_bytes":OUT_PNG.stat().st_size, "csv_bytes":OUT_CSV.stat().st_size,
       "points_inside_county":int(inside.sum())})
'''
(ws/'analysis.py').write_text(script)
print('script bytes',len(script))