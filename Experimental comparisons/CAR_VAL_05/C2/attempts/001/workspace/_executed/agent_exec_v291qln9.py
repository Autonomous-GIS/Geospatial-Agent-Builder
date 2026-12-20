from pathlib import Path
import os
script=r'''#!/usr/bin/env python3
"""Validate and map 2024 Pennsylvania PM2.5 monitor site-year summaries.

Inputs (read-only): pm25_daily.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE.
The concentration estimand is an equal-weight mean of eligible site-day means:
average the reported 24-hour values over POCs within each site-day, then average
those observed site-days. 1 HOUR rows are not treated as daily means.
"""
from __future__ import annotations
import json, os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Patch
from pyproj import Transformer
from shapely.geometry import Point, shape, Polygon as ShapelyPolygon, MultiPolygon, GeometryCollection
from shapely.ops import transform, unary_union

DATA = Path(os.environ.get("AGENT_DATA_DIR", "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
CSV_PATH, GEO_PATH = DATA / "pm25_daily.csv", DATA / "counties.geojson"
YEAR = 2024
KEY = ["state_fips", "county_fips", "site_num"]
DAILY_DURATIONS = {"24-HR BLK AVG", "24 HOUR"}
UNITS_EXPECTED = "Micrograms/cubic meter (LC)"
BINS = [-np.inf, 6, 7, 8, 9, np.inf]
LABELS = ["< 6", "6 to < 7", "7 to < 8", "8 to < 9", "≥ 9"]
COLORS = ["#2c7bb6", "#abd9e9", "#ffffbf", "#fdae61", "#d7191c"]

# Read identifiers as strings to preserve FIPS/site keys and validate numeric fields.
df = pd.read_csv(CSV_PATH, dtype={c: str for c in ["state_fips", "county_fips", "site_num", "poc"]})
required = set(KEY + ["poc", "latitude", "longitude", "date_local", "pm25_daily_mean", "units", "observation_count", "sample_duration"])
assert required.issubset(df.columns), f"Missing input columns: {required-set(df.columns)}"
for c, width in [("state_fips", 2), ("county_fips", 3), ("site_num", 4), ("poc", 2)]:
    df[c] = df[c].str.zfill(width)
df["date_local"] = pd.to_datetime(df.date_local, errors="coerce")
df["pm25_daily_mean"] = pd.to_numeric(df.pm25_daily_mean, errors="coerce")
assert df.date_local.notna().all(), "Unparseable observation dates"

pa = df.loc[(df.state_fips == "42") & (df.date_local.dt.year == YEAR)].copy()
assert not pa.empty, "No PA observations for requested year"
assert pa.units.nunique() == 1 and pa.units.iloc[0] == UNITS_EXPECTED, "Unexpected/mixed units"
assert set(pa.sample_duration.unique()).issubset({"1 HOUR", *DAILY_DURATIONS}), "Unexpected sample duration present"
# Source grain: one row per site, channel (POC), and date. Multiple POCs are channels,
# not additional physical locations. Validate coordinates stable across all source years.
assert not df.duplicated(KEY + ["poc", "date_local"]).any(), "Duplicate site/POC/day rows"
coord_consistency = df.groupby(KEY).agg(lat_n=("latitude", "nunique"), lon_n=("longitude", "nunique"))
assert ((coord_consistency.lat_n == 1) & (coord_consistency.lon_n == 1)).all(), "Coordinates vary within a site key"
assert pa.latitude.between(-90, 90).all() and pa.longitude.between(-180, 180).all(), "Invalid coordinate range"

# Select daily-scale durations and finite values only. Average channels equally per site-day,
# preventing sites with more POCs from receiving more weight in the annual statistic.
eligible = pa.loc[pa.sample_duration.isin(DAILY_DURATIONS)].copy()
assert eligible.pm25_daily_mean.notna().all() and np.isfinite(eligible.pm25_daily_mean).all()
assert eligible.pm25_daily_mean.ge(0).all(), "Negative concentration found; investigate before mapping"
site_day = (eligible.groupby(KEY + ["date_local"], as_index=False)
    .agg(site_day_mean=("pm25_daily_mean", "mean"),
         daily_rows=("poc", "size"), daily_pocs=("poc", "nunique")))
annual = (site_day.groupby(KEY, as_index=False)
    .agg(pm25_2024_mean=("site_day_mean", "mean"),
         valid_site_days=("date_local", "nunique"),
         first_valid_day=("date_local", "min"), last_valid_day=("date_local", "max"),
         contributing_rows=("daily_rows", "sum"),
         max_pocs_on_a_day=("daily_pocs", "max")))
site_meta = (pa.groupby(KEY, as_index=False)
    .agg(latitude=("latitude", "first"), longitude=("longitude", "first")))
site_meta["eligible_24h_rows"] = eligible.groupby(KEY).size().reindex(
    pd.MultiIndex.from_frame(site_meta[KEY])).to_numpy()
site_meta["one_hour_rows_excluded"] = pa.loc[pa.sample_duration == "1 HOUR"].groupby(KEY).size().reindex(
    pd.MultiIndex.from_frame(site_meta[KEY])).fillna(0).astype(int).to_numpy()
site_meta["poc_count_2024_all_durations"] = pa.groupby(KEY).poc.nunique().reindex(
    pd.MultiIndex.from_frame(site_meta[KEY])).to_numpy()

# County polygons explicitly declare CRS84 (lon/lat). Point-in-polygon audit uses those
# coordinates without reprojection; map rendering later uses a documented Albers projection.
gj = json.loads(GEO_PATH.read_text(encoding="utf-8"))
crs_name = gj.get("crs", {}).get("properties", {}).get("name", "")
assert "CRS84" in crs_name or "4326" in crs_name, f"Unrecognized county CRS declaration: {crs_name}"
pa_features = [f for f in gj["features"] if f["properties"].get("STATEFP", "").zfill(2) == "42"]
assert len(pa_features) == 67, f"Expected 67 PA county polygons, found {len(pa_features)}"
county_geoms = {f["properties"]["GEOID"].zfill(5): shape(f["geometry"]) for f in pa_features}
assert len(county_geoms) == 67 and all(g.is_valid for g in county_geoms.values()), "Invalid/missing PA county geometry"
assignments = []
for row in site_meta.itertuples(index=False):
    pt = Point(float(row.longitude), float(row.latitude))
    hits = [geoid for geoid, geom in county_geoms.items() if geom.covers(pt)]
    assert len(hits) == 1, f"Site {row.state_fips}-{row.county_fips}-{row.site_num}: point in {len(hits)} PA polygons"
    assignments.append(hits[0])
site_meta["spatial_county_geoid"] = assignments
site_meta["county_match"] = site_meta.spatial_county_geoid.eq(site_meta.state_fips + site_meta.county_fips)
assert site_meta.county_match.all(), "At least one coordinate disagrees with reported state/county"

# Reconcile site count and keys between all PA 2024 records and eligible daily summaries.
all_keys = pa[KEY].drop_duplicates().sort_values(KEY).reset_index(drop=True)
site_meta = site_meta.merge(annual, on=KEY, how="inner", validate="one_to_one")
assert len(all_keys) == len(site_meta) == len(annual), "Source-to-summary site count/key mismatch"
assert site_meta[KEY].drop_duplicates().shape[0] == len(site_meta)
assert site_meta.valid_site_days.between(1, 366).all()
site_meta["coverage_pct"] = 100 * site_meta.valid_site_days / 366
site_meta["concentration_class"] = pd.cut(site_meta.pm25_2024_mean, bins=BINS, labels=LABELS, right=False).astype(str)
assert site_meta.concentration_class.ne("nan").all()

# Explicitly recalculate each mapped site's annual mean from the aggregated daily table.
check = site_day.groupby(KEY).site_day_mean.mean().rename("recalc")
verify = site_meta.set_index(KEY).pm25_2024_mean.to_frame().join(check)
assert np.allclose(verify.pm25_2024_mean, verify.recalc, rtol=0, atol=1e-12)
# All sites here have distinct reported coordinates; do not jitter or shift measurements.
assert site_meta.groupby(["latitude", "longitude"]).size().max() == 1, "Coincident locations require a symbol overlap treatment"

out_cols = KEY + ["latitude", "longitude", "spatial_county_geoid", "county_match",
    "pm25_2024_mean", "concentration_class", "valid_site_days", "coverage_pct",
    "first_valid_day", "last_valid_day", "eligible_24h_rows", "contributing_rows",
    "poc_count_2024_all_durations", "max_pocs_on_a_day", "one_hour_rows_excluded"]
site_meta[out_cols].sort_values(KEY).to_csv(OUT / "map_data.csv", index=False, float_format="%.8f", date_format="%Y-%m-%d")

# Reproject boundaries and points from geographic coordinates to NAD83 / CONUS Albers (EPSG:5070).
project = Transformer.from_crs("EPSG:4326", "EPSG:5070", always_xy=True)
projected = {geoid: transform(project.transform, geom) for geoid, geom in county_geoms.items()}
pa_union = unary_union(list(projected.values()))
fig = plt.figure(figsize=(12.2, 9.2), facecolor="white")
ax = fig.add_axes([0.06, 0.10, 0.69, 0.79])
for geom in projected.values():
    geoms = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    for part in geoms:
        if isinstance(part, ShapelyPolygon):
            ax.add_patch(Polygon(np.asarray(part.exterior.coords), closed=True,
                facecolor="#f5f5f1", edgecolor="#aab2b8", linewidth=0.55, zorder=1))
# Stronger state outline
outlines = list(pa_union.geoms) if isinstance(pa_union, MultiPolygon) else [pa_union]
for part in outlines:
    ax.plot(*part.exterior.xy, color="#47515a", linewidth=1.25, zorder=2)
x, y = project.transform(site_meta.longitude.to_numpy(), site_meta.latitude.to_numpy())
site_meta["plot_x_5070"] = x
site_meta["plot_y_5070"] = y
color_for = dict(zip(LABELS, COLORS))
for label, color in zip(LABELS, COLORS):
    sel = site_meta.concentration_class.eq(label)
    if sel.any():
        ax.scatter(x[sel.to_numpy()], y[sel.to_numpy()], s=58, c=color,
            edgecolors="#24313a", linewidths=0.75, zorder=4, label=label)

minx, miny, maxx, maxy = pa_union.bounds
padx, pady = (maxx-minx)*0.055, (maxy-miny)*0.055
ax.set_xlim(minx-padx, maxx+padx)
ax.set_ylim(miny-pady, maxy+pady)
ax.set_aspect("equal")
ax.set_axis_off()
ax.set_title("Pennsylvania PM₂.₅ monitoring sites | 2024", loc="left", fontsize=18, weight="bold", pad=14, color="#19252e")
fig.text(0.06, 0.895,
    "Site-year mean of reported 24-hour daily values  ·  µg/m³  ·  50 sites",
    fontsize=11.2, color="#43515b")

# Separate legend and transparent method/caveat panel; no interpolated surface is drawn.
fig.legend(handles=[Patch(facecolor=c, edgecolor="#24313a", label=l) for l,c in zip(LABELS,COLORS)],
    title="Annual site mean (µg/m³)", loc="upper left", bbox_to_anchor=(0.785, 0.79),
    frameon=False, fontsize=10, title_fontsize=10.5, labelspacing=0.8)
min_val, max_val = site_meta.pm25_2024_mean.min(), site_meta.pm25_2024_mean.max()
min_days, max_days = site_meta.valid_site_days.min(), site_meta.valid_site_days.max()
panel = (f"SUMMARY\n50 plotted site summaries\n50 distinct coordinates\n"
         f"Observed site-days: {min_days}–{max_days} of 366\n"
         f"Concentration range: {min_val:.2f}–{max_val:.2f}\n\n"
         "METHOD\n24-HR BLK AVG and 24 HOUR\nrows retained; 1 HOUR rows\nexcluded. POC values are\naveraged within site-day, then\nobserved site-days averaged\nequally for each site.\n\n"
         "READ WITH CARE\nPoints show monitor locations,\nnot individual exposures.\nNo values are interpolated;\ncounty outlines provide context,\nnot county-level estimates.\nSome site-years have incomplete\nobservation coverage.")
fig.text(0.785, 0.57, panel, va="top", fontsize=9.5, linespacing=1.45, color="#27343d")
# Scale bar (projected metres)
bar_len = 100_000
bx, by = minx + 0.045*(maxx-minx), miny + 0.05*(maxy-miny)
ax.plot([bx,bx+bar_len],[by,by],color="#26343c",lw=2.2,zorder=5)
ax.plot([bx,bx],[by-5000,by+5000],color="#26343c",lw=1,zorder=5)
ax.plot([bx+bar_len,bx+bar_len],[by-5000,by+5000],color="#26343c",lw=1,zorder=5)
ax.text(bx+bar_len/2,by+11500,"100 km",ha="center",va="bottom",fontsize=8.5,color="#26343c")
fig.text(0.06, 0.035,
    "Source: supplied PM2.5 daily observations and county boundaries. Coordinates interpreted as lon/lat (CRS84); map projected to EPSG:5070.",
    fontsize=8.2, color="#5b666d")
fig.savefig(OUT / "map.png", dpi=220, facecolor="white", bbox_inches="tight")
plt.close(fig)

# Reproducibility/validation summary for the decision note and CI-like checks.
print(json.dumps({
    "pa_2024_rows": int(len(pa)), "pa_2024_source_sites": int(len(all_keys)),
    "eligible_24h_rows": int(len(eligible)), "excluded_1h_rows": int((pa.sample_duration == "1 HOUR").sum()),
    "site_days": int(len(site_day)), "mapped_sites": int(len(site_meta)),
    "distinct_coordinates": int(site_meta.groupby(["latitude","longitude"]).ngroups),
    "county_matches": int(site_meta.county_match.sum()),
    "county_mismatches": int((~site_meta.county_match).sum()),
    "site_day_rows_with_multiple_POCs": int((site_day.daily_pocs > 1).sum()),
    "min_days": int(min_days), "median_days": float(site_meta.valid_site_days.median()), "max_days": int(max_days),
    "mean_range": [float(min_val), float(max_val)],
    "class_counts": site_meta.concentration_class.value_counts().reindex(LABELS, fill_value=0).to_dict(),
    "outputs": [str(OUT/"map.png"), str(OUT/"map_data.csv")]
}, indent=2, default=str))
'''
path=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py'
path.write_text(script)
print(path, len(script))