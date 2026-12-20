import os, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Create Pima County tract poverty-rate map and rounding sensitivity table.
Inputs are read-only files in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

geo = gpd.read_file(DATA / "tracts_az.gpkg")
acs = pd.read_csv(DATA / "acs_az.csv", dtype={"GEOID": str})
# Source tract GEOIDs are fixed-width identifiers: preserve leading zeroes.
geo["GEOID"] = geo["GEOID"].astype(str).str.zfill(11)
acs["GEOID"] = acs["GEOID"].astype(str).str.zfill(11)
assert geo["GEOID"].is_unique and acs["GEOID"].is_unique
assert geo.crs is not None and geo.geom_type.isin(["Polygon", "MultiPolygon"]).all()
assert set(geo.GEOID) == set(acs.GEOID), "Geography/data GEOID populations differ"

pgeo = geo.loc[(geo.STATEFP.astype(str).str.zfill(2) == "04") &
               (geo.COUNTYFP.astype(str).str.zfill(3) == "019")].copy()
pdata = acs.loc[acs.GEOID.str.startswith("04019")].copy()
assert len(pgeo) == len(pdata) == 270
p = pgeo.merge(pdata, on="GEOID", how="left", validate="one_to_one", suffixes=("_geo", "_acs"))
assert len(p) == 270 and p["poverty_universe_est"].notna().all()

num = pd.to_numeric(p["below_poverty_est"], errors="coerce")
den = pd.to_numeric(p["poverty_universe_est"], errors="coerce")
invalid = den.isna() | num.isna() | (den <= 0) | (num < 0) | (num > den)
p["poverty_rate_pct"] = np.where(~invalid, num / den * 100.0, np.nan)
# Rates are nonnegative, so floor(x+0.5) explicitly implements nearest integer,
# half-up (rather than Python's ties-to-even round).
p["rate_rounded_pct"] = np.where(np.isfinite(p.poverty_rate_pct),
                                  np.floor(p.poverty_rate_pct + 0.5), np.nan)
labels = ["Below 10%", "10–under 20%", "20–under 30%", "30% or higher"]
bins = [-np.inf, 10, 20, 30, np.inf]
p["class_exact"] = pd.cut(p.poverty_rate_pct, bins=bins, labels=labels, right=False).astype(object)
p["class_rounded"] = pd.cut(p.rate_rounded_pct, bins=bins, labels=labels, right=False).astype(object)
p.loc[~np.isfinite(p.poverty_rate_pct), ["class_exact", "class_rounded"]] = "No data"
p["class_changed_by_rounding"] = np.where(
    p.class_exact.eq("No data"), pd.NA, p.class_exact.ne(p.class_rounded))

# The exported table contains the exact inputs/measure and both classifications;
# no-data remains distinct from a true zero rate.
columns = ["GEOID", "NAME_acs", "poverty_universe_est", "below_poverty_est",
           "poverty_rate_pct", "rate_rounded_pct", "class_exact", "class_rounded",
           "class_changed_by_rounding"]
out = p[columns].rename(columns={"NAME_acs": "tract_name"}).copy()
out["class_changed_by_rounding"] = out["class_changed_by_rounding"].astype("string")
out.to_csv(OUT / "map_data.csv", index=False, float_format="%.6f")

# Fixed, meaningful policy-threshold classes; sequential light-to-dark fill.
colors = ["#fff7bc", "#fec44f", "#fe9929", "#cc4c02"]
fig, ax = plt.subplots(figsize=(9, 9), constrained_layout=True)
plot = p.to_crs("EPSG:26912")
for label, color in zip(labels, colors):
    subset = plot.loc[plot.class_exact == label]
    if len(subset):
        subset.plot(ax=ax, color=color, edgecolor="white", linewidth=0.20)
missing = plot.loc[plot.class_exact == "No data"]
if len(missing):
    missing.plot(ax=ax, color="#d9d9d9", edgecolor="#777777", linewidth=0.25, hatch="///")
handles = [Patch(facecolor=c, edgecolor="#777777", label=l) for l,c in zip(labels,colors)]
if len(missing):
    handles.append(Patch(facecolor="#d9d9d9", edgecolor="#777777", hatch="///", label="No data (zero/invalid denominator)"))
ax.legend(handles=handles, title="Tract poverty rate", loc="lower left", frameon=True, fontsize=9, title_fontsize=10)
ax.set_title("Pima County, Arizona\nTract poverty rate", fontsize=16, pad=12)
ax.set_axis_off()
fig.text(0.01, 0.01,
         "Below-poverty estimate ÷ poverty-universe estimate × 100. "
         "ACS reference period not identified in supplied file. "
         "Fixed classes: <10%, 10–<20%, 20–<30%, ≥30%. "
         "Tract-level estimates; no within-tract detail implied.", fontsize=8, ha="left")
fig.savefig(OUT / "map.png", dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)

# Independent validation of assignments, counts, and rounding sensitivity.
valid = np.isfinite(p.poverty_rate_pct)
assert int(valid.sum()) == 264 and int((~valid).sum()) == 6
assert p.loc[valid, "class_exact"].notna().all() and p.loc[valid, "class_rounded"].notna().all()
assert p.loc[valid, "poverty_rate_pct"].ge(0).all()
assert (p.loc[valid, "class_changed_by_rounding"].sum() ==
        p.loc[valid, "class_exact"].ne(p.loc[valid, "class_rounded"]).sum())
print("features", len(p), "valid", int(valid.sum()), "no_data", int((~valid).sum()))
print("exact_classes", p.class_exact.value_counts().reindex(labels + ["No data"], fill_value=0).to_dict())
print("rounded_classes", p.class_rounded.value_counts().reindex(labels + ["No data"], fill_value=0).to_dict())
print("changed", int(p.loc[valid, "class_exact"].ne(p.loc[valid, "class_rounded"]).sum()))
print("transitions")
print(pd.crosstab(p.class_exact, p.class_rounded).reindex(index=labels, columns=labels, fill_value=0).to_string())
print("boundary_crossers")
print(p.loc[valid & p.class_exact.ne(p.class_rounded), ["GEOID", "poverty_rate_pct", "rate_rounded_pct", "class_exact", "class_rounded"]].sort_values("poverty_rate_pct").to_string(index=False))
print("map", OUT / "map.png", "csv", OUT / "map_data.csv")
'''
(w/'analysis.py').write_text(script)
print(w/'analysis.py')