#!/usr/bin/env python3
"""Reproducible King County hospital proximity / recorded-bed screening."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
COUNTY_FIPS = "033"
RADII_KM = (5, 10, 20)

# Census tract polygons are WGS84; retain King County tracts and exact GEOID.
tracts = gpd.read_file(DATA / "tracts_wa.gpkg")
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
tracts["COUNTYFP"] = tracts["COUNTYFP"].astype(str).str.zfill(3)
tracts = tracts.loc[(tracts["STATEFP"].astype(str).str.zfill(2) == "53") &
                    (tracts["COUNTYFP"] == COUNTY_FIPS)].copy()
tracts = tracts.to_crs("EPSG:26910")
# Representative point is guaranteed inside polygon; it is a tract-origin proxy.
origins = tracts.geometry.representative_point()

acs = pd.read_csv(DATA / "acs_wa.csv", dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].str.zfill(11)
if acs["GEOID"].duplicated().any():
    raise ValueError("ACS GEOID is not unique")
acs = acs.loc[acs.GEOID.str.startswith("53"), ["GEOID", "total_population_est"]]
base = tracts[["GEOID", "NAMELSAD"]].rename(columns={"NAMELSAD": "tract_name"}).merge(acs, on="GEOID", how="left", validate="one_to_one")
if len(base) != len(tracts) or base.total_population_est.isna().any():
    raise ValueError("Tract/population join incomplete")
if (base.total_population_est < 0).any():
    raise ValueError("Negative population denominator found")
# Zero-population tracts remain in output; per-capita rates are undefined there.

h = pd.read_csv(DATA / "hospitals.csv", low_memory=False)
h["county_fips"] = pd.to_numeric(h["county_fips"], errors="coerce")
h["latitude"] = pd.to_numeric(h["latitude"], errors="coerce")
h["longitude"] = pd.to_numeric(h["longitude"], errors="coerce")
# Use every in-state OPEN record, not just King County, so the county boundary
# does not act as a false barrier. Keep facility types as supplied.
h = h.loc[(h.state == "WA") & (h.status == "OPEN") &
          h.latitude.between(-90, 90) & h.longitude.between(-180, 180)].copy()
if h.empty:
    raise ValueError("No eligible WA OPEN facilities with valid coordinates")
fac = gpd.GeoDataFrame(h, geometry=gpd.points_from_xy(h.longitude, h.latitude), crs="EPSG:4326").to_crs("EPSG:26910")
# One row per source facility record; repeated coordinates are not deduplicated.
xy_o = np.column_stack([origins.x.to_numpy(), origins.y.to_numpy()])
xy_f = np.column_stack([fac.geometry.x.to_numpy(), fac.geometry.y.to_numpy()])
dist_km = np.sqrt(((xy_o[:, None, :] - xy_f[None, :, :]) ** 2).sum(axis=2)) / 1000.0
beds = pd.to_numeric(fac["beds"], errors="coerce").to_numpy(dtype=float)
valid_beds = np.isfinite(beds) & (beds >= 0)
if np.any(np.isfinite(beds) & (beds < 0)):
    raise ValueError("Negative bed count found; inspect source before use")

out = base.copy()
out["nearest_open_hospital_km"] = dist_km.min(axis=1)
for r in RADII_KM:
    near = dist_km <= r
    out[f"open_hospitals_{r}km"] = near.sum(axis=1).astype(int)
    known_near = near & valid_beds[None, :]
    unknown_near = near & ~valid_beds[None, :]
    sums = np.where(known_near, beds[None, :], 0).sum(axis=1)
    n_known = known_near.sum(axis=1)
    out[f"facilities_with_beds_{r}km"] = n_known.astype(int)
    out[f"facilities_missing_beds_{r}km"] = unknown_near.sum(axis=1).astype(int)
    out[f"known_beds_{r}km"] = sums
    pop = out.total_population_est.to_numpy(dtype=float)
    out[f"known_beds_per_10000_{r}km"] = np.divide(sums * 10000, pop, out=np.full(len(pop), np.nan), where=pop > 0)

# Relative low-capacity flag, eligible only where at least one nearby facility
# has a recorded bed value. Missing values remain unknown, never zero-imputed.
rate = out["known_beds_per_10000_10km"]
eligible = ((out.open_hospitals_10km > 0) & (out.facilities_with_beds_10km > 0) &
            (out.total_population_est > 0))
threshold = rate.loc[eligible].quantile(0.25)
out["capacity_rank_percentile_10km"] = np.nan
out.loc[eligible, "capacity_rank_percentile_10km"] = rate.loc[eligible].rank(method="average", pct=True) * 100
flag = pd.Series(pd.NA, index=out.index, dtype="boolean")
flag.loc[eligible] = rate.loc[eligible] <= threshold
out["low_known_bed_rate_bottom_quartile_10km"] = flag
out["capacity_screen_eligible_10km"] = eligible
out["bottom_quartile_threshold_beds_per_10000"] = threshold

# Preserve ID, population, primary measure, alternative proximity / choice
# measures, and sensitivity radii; all columns retain the diagnostics needed to
# interpret unknown capacity and the denominator.
out = out.sort_values("GEOID")
out.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print(f"tracts={len(out)} facilities={len(fac)} missing_bed_facilities={int((~valid_beds).sum())}")
print(f"eligible={int(eligible.sum())} Q1_threshold={threshold:.6f} bottom_quartile_flagged={int((flag == True).sum())}")
print("population_total=", int(out.total_population_est.sum()))
print("nearest_km_quantiles=", out.nearest_open_hospital_km.quantile([0,.25,.5,.75,1]).round(3).to_dict())
print("10km_facility_count_distribution=", out.open_hospitals_10km.value_counts().sort_index().to_dict())
print("10km_known_beds_rate_quantiles_eligible=", rate[eligible].quantile([0,.25,.5,.75,1]).round(3).to_dict())
print("10km_open_facilities_missing_beds_near_any_tract=", int((out.facilities_missing_beds_10km > 0).sum()))
print("top_flagged_by_rate=", out.loc[flag.fillna(False)].nsmallest(5,"known_beds_per_10000_10km")[["GEOID","known_beds_per_10000_10km","open_hospitals_10km","facilities_missing_beds_10km"]].to_dict("records"))
