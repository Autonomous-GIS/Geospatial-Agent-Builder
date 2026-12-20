import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare population-weighted nearest OPEN-hospital proximity by poverty group.

Inputs are read-only files in AGENT_DATA_DIR. Results are written to
AGENT_WORKSPACE. This is a descriptive association check, not a causal or
spatially independent inferential test.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

# Study area and sources
COUNTY_GEOID_PREFIX = "53033"  # King County, Washington
PROJECTION = "EPSG:5070"       # CONUS Albers; used only to construct interior points

acs = pd.read_csv(DATA / "acs_wa.csv", dtype={"GEOID": str}, low_memory=False)
tracts = gpd.read_file(DATA / "tracts_wa.gpkg")
hosp = pd.read_csv(DATA / "hospitals.csv", low_memory=False)

# Validate key fields and one-to-one tract linkage.
for frame, cols, label in [
    (acs, ["GEOID", "total_population_est", "poverty_universe_est", "below_poverty_est"], "ACS"),
    (tracts, ["GEOID", "geometry"], "tract geometry"),
    (hosp, ["hospital_id", "state", "status", "latitude", "longitude"], "hospital"),
]:
    missing = set(cols) - set(frame.columns)
    if missing:
        raise ValueError(f"{label} input missing required columns: {sorted(missing)}")
if acs["GEOID"].duplicated().any() or tracts["GEOID"].duplicated().any():
    raise ValueError("Tract GEOIDs must be unique in both inputs")
if not tracts.crs:
    raise ValueError("Tract layer has no CRS")

# Filter county tracts in both sources and ensure complete matching.
county_acs = acs.loc[acs["GEOID"].str.startswith(COUNTY_GEOID_PREFIX)].copy()
county_geo = tracts.loc[tracts["GEOID"].astype(str).str.startswith(COUNTY_GEOID_PREFIX)].copy()
if len(county_acs) == 0 or set(county_acs.GEOID) != set(county_geo.GEOID):
    raise ValueError("ACS and geometry tract GEOID sets do not match for King County")
county_geo = county_geo[["GEOID", "geometry"]].copy()
county = county_acs.merge(county_geo, on="GEOID", how="left", validate="one_to_one")
county = gpd.GeoDataFrame(county, geometry="geometry", crs=tracts.crs)

# Retain all recorded OPEN Washington hospitals, without filtering on service type.
wa_open = hosp.loc[
    hosp["state"].astype(str).str.strip().str.upper().eq("WA")
    & hosp["status"].astype(str).str.strip().str.upper().eq("OPEN")
].copy()
if wa_open.empty:
    raise ValueError("No OPEN Washington hospitals found")
if wa_open["hospital_id"].duplicated().any():
    raise ValueError("Duplicate hospital IDs among OPEN Washington hospitals")
wa_open["latitude"] = pd.to_numeric(wa_open["latitude"], errors="coerce")
wa_open["longitude"] = pd.to_numeric(wa_open["longitude"], errors="coerce")
valid_hosp = (
    wa_open["latitude"].between(-90, 90)
    & wa_open["longitude"].between(-180, 180)
    & wa_open["latitude"].notna() & wa_open["longitude"].notna()
)
if not valid_hosp.all():
    raise ValueError(f"Invalid coordinates for {int((~valid_hosp).sum())} OPEN WA hospitals")

# Explicit eligible analysis cohort: valid poverty rate, positive finite population,
# and usable tract geometry. Poverty rate is below-poverty / poverty universe.
for col in ["total_population_est", "poverty_universe_est", "below_poverty_est"]:
    county[col] = pd.to_numeric(county[col], errors="coerce")
county["poverty_rate"] = county["below_poverty_est"] / county["poverty_universe_est"].where(county["poverty_universe_est"] > 0)
valid_origin = (
    county["poverty_rate"].notna()
    & np.isfinite(county["poverty_rate"])
    & county["total_population_est"].notna()
    & np.isfinite(county["total_population_est"])
    & (county["total_population_est"] > 0)
    & county.geometry.notna()
    & ~county.geometry.is_empty
)
origins = county.loc[valid_origin].copy()
if origins.empty:
    raise ValueError("No eligible King County tracts")
if ((origins["poverty_rate"] < 0) | (origins["poverty_rate"] > 1)).any():
    raise ValueError("Poverty rates outside [0, 1]; check ACS inputs")

# Use a point-on-surface inside each tract (in a projected CRS), then compute
# ellipsoidal geodesic distances to all hospital coordinates. These are straight-
# line proximity distances, not road/network travel distances or travel times.
projected = origins.to_crs(PROJECTION)
inside_points = projected.geometry.representative_point().to_crs("EPSG:4326")
origin_lon = inside_points.x.to_numpy(dtype=float)
origin_lat = inside_points.y.to_numpy(dtype=float)
hosp_lon = wa_open["longitude"].to_numpy(dtype=float)
hosp_lat = wa_open["latitude"].to_numpy(dtype=float)
geod = Geod(ellps="WGS84")
# Broadcast all tract-to-hospital pairs and keep the minimum geodesic distance.
_, _, dist_m = geod.inv(
    origin_lon[:, None], origin_lat[:, None],
    hosp_lon[None, :], hosp_lat[None, :]
)
nearest_m = np.min(dist_m, axis=1)
if not np.isfinite(nearest_m).all() or (nearest_m < 0).any():
    raise ValueError("Nearest distances must be finite and nonnegative")
origins["nearest_hospital_km"] = nearest_m / 1000.0

# Median is unweighted across eligible tract poverty rates; higher = rate >= median.
poverty_median = float(origins["poverty_rate"].median())
origins["poverty_group"] = np.where(
    origins["poverty_rate"] >= poverty_median,
    "higher_or_equal_to_median", "lower_than_median"
)
summary = {}
for group in ["lower_than_median", "higher_or_equal_to_median"]:
    d = origins.loc[origins["poverty_group"].eq(group)]
    if d.empty:
        raise ValueError(f"No eligible tracts in group {group}")
    w = d["total_population_est"].to_numpy(dtype=float)
    x = d["nearest_hospital_km"].to_numpy(dtype=float)
    summary[group] = {
        "tracts": int(len(d)),
        "population": float(w.sum()),
        "weighted_mean_km": float(np.average(x, weights=w)),
    }
low = summary["lower_than_median"]
high = summary["higher_or_equal_to_median"]
diff = high["weighted_mean_km"] - low["weighted_mean_km"]
ratio = high["weighted_mean_km"] / low["weighted_mean_km"]

# Single-row, machine-readable comparison. No p-value is reported: the requested
# estimand is a population-weighted descriptive contrast over these tracts, and
# tract spatial dependence makes a naive independent-tract test misleading.
result = pd.DataFrame([{
    "geography": "King County, Washington",
    "county_geoid": "53033",
    "eligible_tracts": int(len(origins)),
    "excluded_county_tracts": int(len(county) - len(origins)),
    "poverty_split": "unweighted median tract poverty rate; higher group >= median",
    "county_tract_median_poverty_rate": poverty_median,
    "lower_group_tracts": low["tracts"],
    "higher_group_tracts": high["tracts"],
    "lower_group_population_weight": low["population"],
    "higher_group_population_weight": high["population"],
    "lower_group_population_weighted_nearest_km": low["weighted_mean_km"],
    "higher_group_population_weighted_nearest_km": high["weighted_mean_km"],
    "higher_minus_lower_km": diff,
    "higher_to_lower_distance_ratio": ratio,
    "higher_poverty_group_farther": bool(diff > 0),
    "open_wa_hospitals_used": int(len(wa_open)),
    "distance_definition": "WGS84 ellipsoidal straight-line distance from tract point-on-surface to nearest recorded OPEN WA hospital",
    "population_weight": "ACS total_population_est",
    "poverty_rate_definition": "below_poverty_est / poverty_universe_est",
    "inferential_test": "Not performed; descriptive population-weighted association; tract spatial dependence",
}])
result.to_csv(OUT / "association_check.csv", index=False, float_format="%.8g")
print(result.to_string(index=False))
print(f"Wrote {OUT / 'association_check.csv'}")
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('script saved',os.path.join(ws,'analysis.py'))