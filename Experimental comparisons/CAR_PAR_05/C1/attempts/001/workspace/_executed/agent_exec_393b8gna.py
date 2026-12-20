import os, pathlib, textwrap
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Reproduce King County tract poverty maps from supplied local inputs.
Rates are unrounded for classification. Requires geopandas, pandas, mapclassify,
matplotlib, and shapely; input files remain read-only.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import mapclassify
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../Data"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
CSV = DATA / "acs_wa.csv"
GPKG = DATA / "tracts_wa.gpkg"

# Preserve FIPS identifiers as strings. Input estimates are counts, not rates.
df = pd.read_csv(CSV, dtype={"GEOID": str, "state": str, "county": str, "tract": str})
df = df.loc[(df["state"] == "53") & (df["county"] == "033")].copy()
df["GEOID"] = df["GEOID"].str.zfill(11)
if df["GEOID"].duplicated().any():
    raise ValueError("Duplicate King County GEOIDs in ACS table")
geom = gpd.read_file(GPKG, where="STATEFP = '53' AND COUNTYFP = '033'")
geom["GEOID"] = geom["GEOID"].astype(str).str.zfill(11)
if geom["GEOID"].duplicated().any():
    raise ValueError("Duplicate King County GEOIDs in polygon file")
# Strict 1:1 matching check; no silent loss from an inner join.
if set(df.GEOID) != set(geom.GEOID):
    raise ValueError(f"GEOID mismatch: table-only={len(set(df.GEOID)-set(geom.GEOID))}, polygon-only={len(set(geom.GEOID)-set(df.GEOID))}")
g = geom.merge(df, on="GEOID", how="left", validate="one_to_one", suffixes=("_shape", "_acs"))
g["poverty_rate_pct"] = np.where(
    g["poverty_universe_est"].gt(0) & g["below_poverty_est"].notna(),
    100 * g["below_poverty_est"] / g["poverty_universe_est"], np.nan)
valid = g["poverty_rate_pct"].notna()
if not valid.any():
    raise ValueError("No valid poverty rates")
values = g.loc[valid, "poverty_rate_pct"].to_numpy(dtype=float)
# Two defensible distribution-based schemes, both five classes, same direction.
q = mapclassify.Quantiles(values, k=5)
fj = mapclassify.FisherJenks(values, k=5)
g["quantile_class"] = pd.Series(pd.NA, index=g.index, dtype="Int64")
g["natural_breaks_class"] = pd.Series(pd.NA, index=g.index, dtype="Int64")
g.loc[valid, "quantile_class"] = q.yb + 1
g.loc[valid, "natural_breaks_class"] = fj.yb + 1

# Inclusive upper-bound labels; no rate rounding is used to assign categories.
def make_labels(minimum, bins):
    bounds = [float(minimum)] + [float(v) for v in bins]
    labels = []
    for i, hi in enumerate(bounds[1:]):
        lo = bounds[i]
        labels.append(f"{lo:.1f}–{hi:.1f}%")
    return labels
q_labels = make_labels(float(values.min()), q.bins)
fj_labels = make_labels(float(values.min()), fj.bins)
# CSV includes readable labels and both integer class IDs (1=lowest).
g["quantile_label"] = g["quantile_class"].map({i+1: s for i,s in enumerate(q_labels)})
g["natural_breaks_label"] = g["natural_breaks_class"].map({i+1: s for i,s in enumerate(fj_labels)})
g["estimate_status"] = np.where(valid, "available", "unavailable (zero/missing poverty universe or count)")

# Attribute deliverable, one row per King County tract.
out_cols = ["GEOID", "NAME_acs", "poverty_universe_est", "below_poverty_est", "poverty_rate_pct", "estimate_status", "quantile_class", "quantile_label", "natural_breaks_class", "natural_breaks_label"]
# Depending on merge suffixing, NAME_acs is present because both sources have NAME.
if "NAME_acs" not in g.columns:
    g["NAME_acs"] = g["NAME"]
g[out_cols].sort_values("GEOID").to_csv(OUT / "map_data.csv", index=False, na_rep="")

# Identical palette and map frame across schemes; unavailable is a distinct gray.
colors = ["#fff7bc", "#fee391", "#fec44f", "#fe9929", "#cc4c02"]
missing_color = "#bdbdbd"
projected = g.to_crs("EPSG:32610")
county_edge = projected.geometry.union_all()

def render(column, labels, title, subtitle, filename):
    fig, ax = plt.subplots(figsize=(9.0, 9.2))
    ax.set_facecolor("#f4f6f7")
    # Draw one class at a time, retaining polygons with unavailable estimates.
    for cls in range(1, 6):
        part = projected.loc[projected[column] == cls]
        if not part.empty:
            part.plot(ax=ax, color=colors[cls-1], edgecolor="white", linewidth=0.23, zorder=2)
    miss = projected.loc[projected[column].isna()]
    if not miss.empty:
        miss.plot(ax=ax, color=missing_color, edgecolor="white", linewidth=0.35, hatch="///", zorder=3)
    gpd.GeoSeries([county_edge], crs=projected.crs).boundary.plot(ax=ax, color="#555555", linewidth=0.8, zorder=4)
    minx, miny, maxx, maxy = projected.total_bounds
    padx, pady = (maxx-minx)*.035, (maxy-miny)*.035
    ax.set_xlim(minx-padx, maxx+padx); ax.set_ylim(miny-pady, maxy+pady)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=18, weight="bold", loc="left", pad=15)
    ax.text(0, 1.012, subtitle, transform=ax.transAxes, ha="left", va="bottom", fontsize=10.5, color="#444444")
    handles = [Patch(facecolor=colors[i], edgecolor="none", label=f"{i+1}. {labels[i]}") for i in range(5)]
    handles.append(Patch(facecolor=missing_color, edgecolor="white", hatch="///", label="Unavailable estimate"))
    ax.legend(handles=handles, title="Poverty rate (% of poverty universe)", loc="lower left",
              bbox_to_anchor=(0.015, 0.025), frameon=True, framealpha=.96,
              fontsize=9, title_fontsize=9.5, borderpad=.8, labelspacing=.5)
    fig.text(.015, .015, "Source: supplied ACS estimate table and tract polygons. Rates are point estimates; vintage/MOEs not supplied.", fontsize=8, color="#444")
    fig.subplots_adjust(left=.015, right=.985, top=.91, bottom=.035)
    fig.savefig(OUT / filename, dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)

render("quantile_class", q_labels, "King County tract poverty rate", "A · Five quantile classes — roughly equal numbers of tracts per class", "map_a.png")
render("natural_breaks_class", fj_labels, "King County tract poverty rate", "B · Five Fisher–Jenks natural-break classes — groups minimize within-class variation", "map_b.png")

# concise machine-readable classification diagnostics for reproducibility
print(f"tracts={len(g)} valid={int(valid.sum())} unavailable={int((~valid).sum())}")
print("quantile upper bounds (%):", [round(float(x), 6) for x in q.bins])
print("natural-break upper bounds (%):", [round(float(x), 6) for x in fj.bins])
print("class counts quantile:", g.quantile_class.value_counts(dropna=False).sort_index().to_dict())
print("class counts natural:", g.natural_breaks_class.value_counts(dropna=False).sort_index().to_dict())
qtop = set(g.loc[g.quantile_class == 5, "GEOID"])
jtop = set(g.loc[g.natural_breaks_class == 5, "GEOID"])
print(f"top-class overlap={len(qtop&jtop)}; quantile-only={len(qtop-jtop)}; natural-only={len(jtop-qtop)}")
print("quantile-only GEOIDs:", ",".join(sorted(qtop-jtop)))
print("natural-only GEOIDs:", ",".join(sorted(jtop-qtop)))
print("top rates quantiles:", g.loc[g.quantile_class == 5, "poverty_rate_pct"].min(), g.loc[g.quantile_class == 5, "poverty_rate_pct"].max())
print("top rates natural:", g.loc[g.natural_breaks_class == 5, "poverty_rate_pct"].min(), g.loc[g.natural_breaks_class == 5, "poverty_rate_pct"].max())
'''
(ws/'analysis.py').write_text(script)
print('wrote',ws/'analysis.py')