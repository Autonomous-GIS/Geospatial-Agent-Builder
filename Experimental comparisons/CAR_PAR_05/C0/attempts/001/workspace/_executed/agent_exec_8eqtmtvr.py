import os, textwrap, pathlib, subprocess, sys
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Create King County poverty-rate maps using quantile and Fisher-Jenks classes.
Inputs: tracts_wa.gpkg and acs_wa.csv in AGENT_DATA_DIR; outputs in AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import mapclassify
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parent.parent / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
GPKG, CSV = DATA / "tracts_wa.gpkg", DATA / "acs_wa.csv"
COLORS = ["#fff7ec", "#fdd49e", "#fc8d59", "#e34a33", "#990000"]
NO_DATA = "#b8bec5"

# Join by full tract GEOID; preserve every King County geometry, even when
# the poverty denominator is zero or an estimate is otherwise unavailable.
tracts = gpd.read_file(GPKG)
acs = pd.read_csv(CSV, dtype={"GEOID": str})
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
acs["GEOID"] = acs["GEOID"].astype(str).str.zfill(11)
king = tracts.loc[tracts["COUNTYFP"].astype(str).str.zfill(3).eq("033")].copy()
if king["GEOID"].duplicated().any() or acs["GEOID"].duplicated().any():
    raise ValueError("GEOID must be unique in each input")
king = king.merge(acs, on="GEOID", how="left", validate="one_to_one", suffixes=("_geo", "_acs"))
king["poverty_rate_pct"] = np.where(
    king["poverty_universe_est"].gt(0),
    100 * king["below_poverty_est"] / king["poverty_universe_est"], np.nan)
# Treat missing numerator/denominator or nonpositive universe as unavailable.
king.loc[king["poverty_universe_est"].isna() | king["below_poverty_est"].isna() |
         king["poverty_universe_est"].le(0), "poverty_rate_pct"] = np.nan
if king["total_population_est"].isna().any():
    raise ValueError("Some King County tracts did not join to ACS rows")
valid = king["poverty_rate_pct"].dropna().to_numpy()
if len(valid) == 0:
    raise ValueError("No valid poverty rates")
classifiers = {
    "quantile": mapclassify.Quantiles(valid, k=5),
    "jenks": mapclassify.FisherJenks(valid, k=5),
}

# Bound labels make classification thresholds transparent; bins are inclusive.
def label_bounds(bins):
    labels = []
    for i, upper in enumerate(bins):
        up = f"{upper:.1f}%"
        labels.append(f"≤ {up}" if i == 0 else f"> {bins[i-1]:.1f}% – ≤ {up}")
    return labels

for key, classifier in classifiers.items():
    bins = np.asarray(classifier.bins, dtype=float)
    labels = label_bounds(bins)
    col = f"class_{key}"
    labelcol = f"class_{key}_label"
    king[col] = pd.Series(pd.NA, index=king.index, dtype="Int64")
    mask = king["poverty_rate_pct"].notna()
    king.loc[mask, col] = np.searchsorted(bins, king.loc[mask, "poverty_rate_pct"], side="left") + 1
    king[labelcol] = king[col].map({i+1: lab for i, lab in enumerate(labels)}).fillna("Unavailable")
    king[f"{key}_break_upper_pct"] = np.nan
    king.loc[mask, f"{key}_break_upper_pct"] = bins[np.searchsorted(bins, king.loc[mask, "poverty_rate_pct"], side="left")]

# A shared projected extent and layout allow visual comparison.
mapg = king.to_crs("EPSG:26910")
outline = mapg.geometry.union_all()
minx, miny, maxx, maxy = mapg.total_bounds
padx, pady = (maxx-minx)*.035, (maxy-miny)*.035
xlim, ylim = (minx-padx, maxx+padx), (miny-pady, maxy+pady)

for key, classifier in classifiers.items():
    bins = np.asarray(classifier.bins, dtype=float)
    labels = label_bounds(bins)
    fig, ax = plt.subplots(figsize=(10.5, 9), facecolor="white")
    ax.set_facecolor("#edf2f4")
    class_values = mapg[f"class_{key}"].astype("Float64").to_numpy(dtype=float, na_value=np.nan)
    for i in range(1, 6):
        subset = mapg.loc[class_values == i]
        if len(subset):
            subset.plot(ax=ax, color=COLORS[i-1], edgecolor="white", linewidth=.22, zorder=2)
    missing = mapg.loc[~np.isfinite(class_values)]
    if len(missing):
        missing.plot(ax=ax, color=NO_DATA, edgecolor="white", linewidth=.35, hatch="///", zorder=3)
    gpd.GeoSeries([outline], crs=mapg.crs).boundary.plot(ax=ax, color="#273746", linewidth=1.1, zorder=4)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    is_q = key == "quantile"
    title = "Poverty rate by census tract | King County, Washington"
    subtitle = ("A · Quintiles (relative rank): five groups with approximately equal tract counts" if is_q else
                "B · Fisher–Jenks natural breaks: groups minimize within-class variation")
    fig.suptitle(title, x=.08, y=.965, ha="left", fontsize=17, fontweight="bold", color="#142b3a")
    fig.text(.08, .925, subtitle, ha="left", fontsize=10.5, color="#425563")
    fig.text(.08, .895, "Population below poverty level ÷ poverty-universe estimate × 100", ha="left", fontsize=9.5, color="#425563")
    counts = mapg[f"class_{key}"].value_counts(dropna=True).to_dict()
    handles = [Patch(facecolor=COLORS[i], edgecolor="none", label=f"{labels[i]}  (n={counts.get(i+1, 0)})") for i in range(5)]
    if len(missing):
        handles.append(Patch(facecolor=NO_DATA, edgecolor="#7d8790", hatch="///", label=f"Unavailable  (n={len(missing)})"))
    leg = ax.legend(handles=handles, title="Poverty rate", loc="lower left", bbox_to_anchor=(.02, .015),
                    frameon=True, framealpha=.97, facecolor="white", edgecolor="#ccd3d8",
                    fontsize=9, title_fontsize=9.5, labelspacing=.55, borderpad=.8)
    leg._legend_box.align = "left"
    # North arrow and scale bar (map projected in metres).
    ax.annotate("N", xy=(.94, .91), xytext=(.94, .84), xycoords="axes fraction", textcoords="axes fraction",
                ha="center", va="center", fontsize=10, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="#273746", lw=1.1))
    bar_m = 20000
    x0, y0 = xlim[0] + .66*(xlim[1]-xlim[0]), ylim[0] + .045*(ylim[1]-ylim[0])
    ax.plot([x0, x0+bar_m], [y0, y0], color="#273746", lw=3, solid_capstyle="butt", zorder=5)
    ax.plot([x0, x0], [y0-1800, y0+1800], color="#273746", lw=1, zorder=5)
    ax.plot([x0+bar_m, x0+bar_m], [y0-1800, y0+1800], color="#273746", lw=1, zorder=5)
    ax.text(x0+bar_m/2, y0+4000, "20 km", ha="center", fontsize=8.5, color="#273746")
    fig.text(.08, .035, "Gray hatched tracts have no usable rate estimate. Estimates are tract-level; small-area uncertainty is not shown.",
             ha="left", fontsize=8.5, color="#425563")
    fig.text(.08, .015, "Source: supplied acs_wa.csv and tracts_wa.gpkg · ACS vintage/uncertainty metadata not supplied", ha="left", fontsize=8, color="#667782")
    fig.subplots_adjust(left=.03, right=.97, top=.86, bottom=.075)
    fig.savefig(OUT / ("map_a.png" if is_q else "map_b.png"), dpi=220, facecolor="white", bbox_inches="tight")
    plt.close(fig)

# Deliver a geometry-free, tract-level analysis table with both class assignments.
keep = ["GEOID", "NAME_acs", "poverty_universe_est", "below_poverty_est", "poverty_rate_pct",
        "class_quantile", "class_quantile_label", "class_jenks", "class_jenks_label"]
out = king[keep].rename(columns={"NAME_acs":"tract_name"}).sort_values("GEOID")
out.to_csv(OUT / "map_data.csv", index=False, na_rep="")
print(f"Wrote maps/table for {len(king)} tracts; usable rates={king.poverty_rate_pct.notna().sum()}, unavailable={king.poverty_rate_pct.isna().sum()}")
for key, clf in classifiers.items():
    print(f"{key}: bins={np.round(clf.bins, 3).tolist()}, counts={clf.counts.tolist()}")
'''
(ws/'analysis.py').write_text(script)
res=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True,env=os.environ.copy(),timeout=120)
print(res.stdout); print('stderr',res.stderr[-2000:]); print('exit',res.returncode)
print([(x.name,x.stat().st_size) for x in ws.iterdir() if x.name in ['analysis.py','map_a.png','map_b.png','map_data.csv']])