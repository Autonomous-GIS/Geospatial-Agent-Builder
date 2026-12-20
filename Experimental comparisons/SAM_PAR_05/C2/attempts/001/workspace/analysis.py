#!/usr/bin/env python3
"""Assess tract poverty and mapped-road density in King County, WA.
Run: python analysis.py [input_dir] [output_dir]
Inputs are read-only; outputs results.csv and an association summary on stdout.
"""
import os, sys
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.stats import pearsonr, spearmanr

IN = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("AGENT_DATA_DIR", "../input")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("AGENT_WORKSPACE", ".")
os.makedirs(OUT, exist_ok=True)
CRS_METRIC = "EPSG:32610"  # UTM zone 10N, meters, suitable for King County

tracts = gpd.read_file(os.path.join(IN, "tracts_wa.gpkg"), layer="tracts",
                       where="STATEFP = '53' AND COUNTYFP = '033'")
tracts["GEOID"] = tracts.GEOID.astype(str).str.zfill(11)
if tracts.GEOID.duplicated().any():
    raise ValueError("Duplicate King County tract GEOID")
acs = pd.read_csv(os.path.join(IN, "acs_wa.csv"), dtype={"GEOID": str})
acs["GEOID"] = acs.GEOID.str.zfill(11)
acs = acs.loc[acs.GEOID.str.startswith("53033")].copy()
if acs.GEOID.duplicated().any() or set(acs.GEOID) != set(tracts.GEOID):
    raise ValueError("Tract/ACS join is not one-to-one and complete")
acs["poverty_rate_pct"] = 100 * acs.below_poverty_est / acs.poverty_universe_est.replace(0, np.nan)
if (acs.poverty_universe_est < 0).any() or (acs.below_poverty_est > acs.poverty_universe_est).any():
    raise ValueError("Invalid poverty counts")
# A zero-universe special tract is retained in the output but cannot have a rate.

# Select all mapped roads within the county extent plus 5 km, including cross-county roads
# in the surrounding context. Read in source CRS, then measure/intersect in meters.
b = tracts.total_bounds
pad = 0.10  # degrees; deliberately exceeds 5 km at this latitude
roads = gpd.read_file(os.path.join(IN, "roads_wa.gpkg"), layer="roads",
                      bbox=(b[0]-pad, b[1]-pad, b[2]+pad, b[3]+pad))
if roads.empty:
    raise ValueError("No roads loaded")
tracts = tracts.to_crs(CRS_METRIC).reset_index(drop=True)
roads = roads.to_crs(CRS_METRIC)
roads = roads.loc[~roads.geometry.is_empty & roads.geometry.notna()].reset_index(drop=True)
sidx = roads.sindex

# Each support is evaluated independently; overlapping buffers intentionally share roads.
def intersected_length_km(poly):
    candidates = sidx.query(poly, predicate="intersects")
    if len(candidates) == 0:
        return 0.0
    # Exact line/polygon intersections avoid counting outside portions of boundary-crossing roads.
    return float(roads.geometry.iloc[candidates].intersection(poly).length.sum() / 1000.0)

def density(poly):
    area_km2 = poly.area / 1_000_000.0
    return intersected_length_km(poly) / area_km2 if area_km2 > 0 else np.nan

rows = []
for row in tracts.itertuples():
    geom = row.geometry
    rows.append({"GEOID": row.GEOID,
                 "road_km_within_tract": intersected_length_km(geom),
                 "area_km2_within_tract": geom.area / 1_000_000.0,
                 "road_density_within_tract_km_per_km2": density(geom),
                 "road_density_1km_buffer_km_per_km2": density(geom.buffer(1000)),
                 "road_density_5km_buffer_km_per_km2": density(geom.buffer(5000))})
metrics = pd.DataFrame(rows)
out = acs[["GEOID", "poverty_universe_est", "below_poverty_est", "poverty_rate_pct"]].merge(
    metrics, on="GEOID", validate="one_to_one").sort_values("GEOID")
if out[metrics.columns.drop("GEOID")].isna().any().any():
    raise ValueError("Unexpected missing road metric")
analysis = out.dropna(subset=["poverty_rate_pct"]).copy()

measures = ["road_density_within_tract_km_per_km2",
            "road_density_1km_buffer_km_per_km2",
            "road_density_5km_buffer_km_per_km2"]
def assoc(frame, x):
    r, p = pearsonr(frame.poverty_rate_pct, frame[x])
    rho, sp = spearmanr(frame.poverty_rate_pct, frame[x])
    return {"n": len(frame), "pearson_r": r, "pearson_p_descriptive_only": p,
            "spearman_rho": rho, "spearman_p_descriptive_only": sp}

summary = {m: assoc(analysis, m) for m in measures}
# Influence check: omit five smallest-area tracts; deliberately diagnostic, not preferred estimate.
smallest = analysis.nsmallest(5, "area_km2_within_tract")
without_small = analysis.loc[~analysis.GEOID.isin(smallest.GEOID)]
summary_without_small = {m: assoc(without_small, m) for m in measures}
out.to_csv(os.path.join(OUT, "results.csv"), index=False, float_format="%.8g")
print("King County tract count:", len(out), "; complete poverty denominators:", len(analysis))
print("Road features loaded in expanded extent:", len(roads))
print("Association (unweighted tract-level):")
for m in measures:
    print(m, summary[m])
print("Excluding five smallest-area tracts:")
for m in measures:
    print(m, summary_without_small[m])
print("Five smallest-area tracts:", list(zip(smallest.GEOID, smallest.area_km2_within_tract)))
print("Density maxima:", analysis.nlargest(5, "road_density_within_tract_km_per_km2")[["GEOID", "poverty_rate_pct", "road_density_within_tract_km_per_km2"]].to_dict("records"))
