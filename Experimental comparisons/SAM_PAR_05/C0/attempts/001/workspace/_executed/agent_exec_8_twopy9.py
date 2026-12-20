import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Estimate King County tract poverty versus road-length density.

Reads read-only source files from AGENT_DATA_DIR and writes results.csv in
AGENT_WORKSPACE. Road context is either the tract itself or the 1-km external
ring around that tract. Densities are clipped road length (km) / polygon area
(km2), computed in UTM zone 10N.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
RADIUS_M = 1000
PROJECTED_CRS = "EPSG:32610"  # UTM zone 10N, metres

tracts = gpd.read_file(DATA / "tracts_wa.gpkg")
roads = gpd.read_file(DATA / "roads_wa.gpkg")
acs = pd.read_csv(DATA / "acs_wa.csv", dtype={"GEOID": "string"})

# Census tract GEOIDs are 11-character strings; CSV inference can drop leading zeroes.
tracts["GEOID"] = tracts["GEOID"].astype("string").str.zfill(11)
acs["GEOID"] = acs["GEOID"].str.zfill(11)
tracts = tracts.loc[(tracts["STATEFP"] == "53") & (tracts["COUNTYFP"] == "033")].copy()
tracts = tracts.merge(
    acs[["GEOID", "poverty_universe_est", "below_poverty_est"]],
    on="GEOID", how="left", validate="one_to_one",
)
tracts["poverty_pct"] = (
    100 * tracts["below_poverty_est"] / tracts["poverty_universe_est"].where(tracts["poverty_universe_est"] > 0)
)
tracts = tracts.to_crs(PROJECTED_CRS)
roads = roads.to_crs(PROJECTED_CRS)

# Include all Washington road features intersecting King County or its 1-km surroundings.
minx, miny, maxx, maxy = tracts.total_bounds
roads = roads.cx[minx - RADIUS_M:maxx + RADIUS_M, miny - RADIUS_M:maxy + RADIUS_M].copy().reset_index(drop=True)
road_index = roads.sindex
within_density, ring_density = [], []
for geom in tracts.geometry:
    ring = geom.buffer(RADIUS_M).difference(geom)
    candidate_ix = np.unique(np.concatenate((
        road_index.query(geom, predicate="intersects"),
        road_index.query(ring, predicate="intersects"),
    )))
    candidates = roads.iloc[candidate_ix]
    inside_km = candidates.geometry.intersection(geom).length.sum() / 1000
    ring_km = candidates.geometry.intersection(ring).length.sum() / 1000
    within_density.append(inside_km / (geom.area / 1e6))
    ring_density.append(ring_km / (ring.area / 1e6))

tracts["within_road_km_per_km2"] = within_density
tracts["surrounding_1km_ring_road_km_per_km2"] = ring_density
valid = tracts.dropna(subset=["poverty_pct"]).copy()

specs = [
    ("within_tract", "within_road_km_per_km2"),
    ("surrounding_1km_external_ring", "surrounding_1km_ring_road_km_per_km2"),
]
rows = []
for context, col in specs:
    x, y = valid["poverty_pct"], valid[col]
    slope = np.polyfit(x.to_numpy(), y.to_numpy(), 1)[0] * 10
    rows.append({
        "context": context,
        "n_tracts": int(len(valid)),
        "tracts_missing_poverty_estimate": int(len(tracts) - len(valid)),
        "neighborhood_ring_width_m": RADIUS_M if context != "within_tract" else 0,
        "poverty_measure": "below_poverty_est / poverty_universe_est * 100",
        "road_measure": "clipped road length km / geometry area km2",
        "pearson_r": x.corr(y, method="pearson"),
        "spearman_rho": x.corr(y, method="spearman"),
        "ols_density_change_km_per_km2_per_10pp_poverty": slope,
        "mean_road_density_km_per_km2": y.mean(),
        "median_road_density_km_per_km2": y.median(),
        "poverty_density_pair_correlation": valid[specs[0][1]].corr(valid[specs[1][1]]),
    })
results = pd.DataFrame(rows)
results.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print(f"Wrote {OUT / 'results.csv'} ({len(results)} context rows; {len(valid)} complete tracts)")
print(results[["context", "pearson_r", "spearman_rho", "ols_density_change_km_per_km2_per_10pp_poverty"]].to_string(index=False))
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('wrote',os.path.join(w,'analysis.py'))