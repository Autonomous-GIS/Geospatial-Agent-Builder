import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Population-weighted association check for King County poverty and hospital distance."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)

# Poverty rate is computed from ACS estimates; Census tract GEOID is the join key.
acs = pd.read_csv(DATA / "acs_wa.csv", dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.zfill(11)
tracts = gpd.read_file(DATA / "tracts_wa.gpkg", columns=["GEOID", "INTPTLAT", "INTPTLON"])
tracts["GEOID"] = tract["GEOID"].astype(str).str.zfill(11)
king = acs.loc[(acs["state"] == 53) & (acs["county"] == 33)].copy()
king = king.merge(tracts[["GEOID", "INTPTLAT", "INTPTLON"]], on="GEOID", how="left", validate="one_to_one")
king["poverty_rate"] = king["below_poverty_est"] / king["poverty_universe_est"]
# Only valid poverty rates and positive population weights contribute to the comparison.
king = king.loc[
    king["poverty_rate"].between(0, 1, inclusive="both")
    & king["total_population_est"].gt(0)
    & king["INTPTLAT"].notna() & king["INTPTLON"].notna()
].copy()
if king.empty:
    raise ValueError("No eligible King County tracts")
poverty_median = float(king["poverty_rate"].median())
king["poverty_group"] = np.where(king["poverty_rate"] >= poverty_median,
                                 "higher_poverty", "lower_poverty")

hosp = pd.read_csv(DATA / "hospitals.csv")
hosp = hosp.loc[(hosp["state"] == "WA") & (hosp["status"].astype(str).str.upper() == "OPEN")].copy()
hosp = hosp.dropna(subset=["latitude", "longitude"])
if hosp.empty:
    raise ValueError("No geocoded OPEN Washington hospitals")

# Calculate ellipsoidal (WGS84) geodesic distance from each Census tract internal
# point to every recorded OPEN WA hospital; nearest of those distances is used.
geod = Geod(ellps="WGS84")
tract_lat = king["INTPTLAT"].astype(float).to_numpy()
tract_lon = king["INTPTLON"].astype(float).to_numpy()
hosp_lat = hosp["latitude"].astype(float).to_numpy()
hosp_lon = hosp["longitude"].astype(float).to_numpy()
_, _, distances_m = geod.inv(
    np.broadcast_to(tract_lon[:, None], (len(king), len(hosp))),
    np.broadcast_to(tract_lat[:, None], (len(king), len(hosp))),
    np.broadcast_to(hosp_lon[None, :], (len(king), len(hosp))),
    np.broadcast_to(hosp_lat[None, :], (len(king), len(hosp))),
)
king["nearest_hospital_km"] = np.min(np.asarray(distances_m), axis=1) / 1000.0


def weighted_mean(values, weights):
    return float(np.average(np.asarray(values, dtype=float), weights=np.asarray(weights, dtype=float)))


def weighted_median(values, weights):
    values, weights = np.asarray(values, dtype=float), np.asarray(weights, dtype=float)
    order = np.argsort(values)
    values, weights = values[order], weights[order]
    return float(values[np.searchsorted(np.cumsum(weights), weights.sum() / 2, side="left")])

rows = []
for group in ("lower_poverty", "higher_poverty"):
    d = king.loc[king["poverty_group"] == group]
    w = d["total_population_est"]
    rows.append({
        "group": group,
        "tract_count": int(len(d)),
        "population_weight_sum": float(w.sum()),
        "poverty_median_cutoff_rate": poverty_median,
        "population_weighted_mean_nearest_distance_km": weighted_mean(d["nearest_hospital_km"], w),
        "population_weighted_median_nearest_distance_km": weighted_median(d["nearest_hospital_km"], w),
        "unweighted_mean_nearest_distance_km": float(d["nearest_hospital_km"].mean()),
        "population_weighted_poverty_rate": weighted_mean(d["poverty_rate"], w),
    })
summary = pd.DataFrame(rows)
low, high = summary.iloc[0], summary.iloc[1]
diff = {
    "group": "higher_minus_lower",
    "tract_count": int(high.tract_count - low.tract_count),
    "population_weight_sum": float(high.population_weight_sum - low.population_weight_sum),
    "poverty_median_cutoff_rate": poverty_median,
    "population_weighted_mean_nearest_distance_km": float(high.population_weighted_mean_nearest_distance_km - low.population_weighted_mean_nearest_distance_km),
    "population_weighted_median_nearest_distance_km": float(high.population_weighted_median_nearest_distance_km - low.population_weighted_median_nearest_distance_km),
    "unweighted_mean_nearest_distance_km": float(high.unweighted_mean_nearest_distance_km - low.unweighted_mean_nearest_distance_km),
    "population_weighted_poverty_rate": float(high.population_weighted_poverty_rate - low.population_weighted_poverty_rate),
}
summary = pd.concat([summary, pd.DataFrame([diff])], ignore_index=True)
summary.to_csv(OUT / "association_check.csv", index=False, float_format="%.6f")

# Keep a simple script run audit in stdout; deliverables are the requested files.
print(f"eligible_tracts={len(king)}; median_poverty_rate={poverty_median:.6f}; "
      f"open_WA_hospitals={len(hosp)}; weighted_mean_difference_km="
      f"{diff['population_weighted_mean_nearest_distance_km']:.6f}")
'''
# Fix typo intentional check
script=script.replace('tracts["GEOID"] = tract["GEOID"]','tracts["GEOID"] = tracts["GEOID"]')
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('wrote',os.path.join(ws,'analysis.py'))