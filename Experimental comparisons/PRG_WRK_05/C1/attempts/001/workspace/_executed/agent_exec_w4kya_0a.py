import os, textwrap, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Reproducible Travis County tract poverty/proximity screening.

Run: python analysis.py [--data-dir PATH] [--output-dir PATH]
Input estimates and facility inventory are treated as supplied; this is a
relative screening analysis, not a travel-time or hospital-capacity measure.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

COUNTY_GEOID = "48453"  # Travis County, Texas
QUANTILE = 0.75
GEOD = Geod(ellps="WGS84")


def nearest_open_hospital(origins_lon, origins_lat, facilities: pd.DataFrame) -> pd.DataFrame:
    """Nearest eligible recorded OPEN facility by WGS84 ellipsoidal distance.

    Facility scope is the entire supplied inventory (not just Travis County),
    so a hospital just outside the county may be nearest. Distances are
    straight-line geodesic distances, not road/network travel distances.
    """
    f = facilities.copy()
    if f.empty:
        raise ValueError("No eligible OPEN facilities with valid coordinates")
    if f["hospital_id"].duplicated().any():
        raise ValueError("Duplicate hospital_id among eligible facilities")
    flon = f["longitude"].to_numpy(dtype=float)
    flat = f["latitude"].to_numpy(dtype=float)
    olon = np.asarray(origins_lon, dtype=float)
    olat = np.asarray(origins_lat, dtype=float)
    if not (np.isfinite(olon).all() and np.isfinite(olat).all()):
        raise ValueError("Origin coordinates must be finite")
    # Vectorize over origins; one matrix row per origin.
    _, _, d = GEOD.inv(np.repeat(olon[:, None], len(f), axis=1),
                       np.repeat(olat[:, None], len(f), axis=1),
                       np.repeat(flon[None, :], len(olon), axis=0),
                       np.repeat(flat[None, :], len(olon), axis=0))
    ix = np.argmin(d, axis=1)
    return pd.DataFrame({
        "nearest_hospital_id": f.iloc[ix]["hospital_id"].astype(str).to_numpy(),
        "nearest_hospital_name": f.iloc[ix]["name"].fillna("").astype(str).to_numpy(),
        "nearest_hospital_county": f.iloc[ix]["county"].fillna("").astype(str).to_numpy(),
        "nearest_hospital_county_fips": f.iloc[ix]["county_fips"].astype("Int64").astype(str).to_numpy(),
        "nearest_hospital_distance_km": d[np.arange(len(ix)), ix] / 1000.0,
    })


def prepare_facilities(hospitals: pd.DataFrame) -> pd.DataFrame:
    required = {"hospital_id", "name", "county", "county_fips", "latitude", "longitude", "status"}
    missing = required - set(hospitals.columns)
    if missing:
        raise ValueError(f"Hospital input missing columns: {sorted(missing)}")
    h = hospitals.copy()
    h["latitude"] = pd.to_numeric(h["latitude"], errors="coerce")
    h["longitude"] = pd.to_numeric(h["longitude"], errors="coerce")
    is_open = h["status"].astype("string").str.strip().str.upper().eq("OPEN").fillna(False)
    valid = (h.latitude.between(-90, 90) & h.longitude.between(-180, 180))
    return h.loc[is_open & valid].copy().reset_index(drop=True)


def build_results(tracts: gpd.GeoDataFrame, acs: pd.DataFrame,
                  hospitals: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Join target tracts to ACS and calculate comparative screen."""
    if tracts.crs is None:
        raise ValueError("Tract layer must declare a CRS")
    if "GEOID" not in tracts or "GEOID" not in acs:
        raise ValueError("Both tract geometry and ACS data require GEOID")
    t = tracts.copy()
    t["GEOID"] = t.GEOID.astype(str).str.zfill(11)
    a = acs.copy()
    a["GEOID"] = a.GEOID.astype(str).str.zfill(11)
    if t.GEOID.duplicated().any() or a.GEOID.duplicated().any():
        raise ValueError("GEOID must be unique in both tract and ACS inputs")
    target = t[t.GEOID.str.startswith(COUNTY_GEOID)].copy()
    if target.empty:
        raise ValueError(f"No geometry for county GEOID {COUNTY_GEOID}")
    target_ids = set(target.GEOID)
    a_target = a[a.GEOID.isin(target_ids)].copy()
    if set(a_target.GEOID) != target_ids:
        raise ValueError(f"ACS/geometry GEOID mismatch: {len(target_ids-set(a_target.GEOID))} missing ACS, "
                         f"{len(set(a_target.GEOID)-target_ids)} unmatched ACS")
    # Audit that the ACS county scope agrees with identifier filtering.
    if not a_target.state.astype(str).str.zfill(2).eq("48").all() or not a_target.county.astype(str).str.zfill(3).eq("453").all():
        raise ValueError("ACS state/county codes do not agree with GEOID 48453")
    fields = ["GEOID", "NAME", "total_population_est", "poverty_universe_est", "below_poverty_est"]
    a_target = a_target[fields].copy()
    for col in fields[2:]:
        a_target[col] = pd.to_numeric(a_target[col], errors="coerce")
    if (a_target[["total_population_est", "poverty_universe_est", "below_poverty_est"]] < 0).any().any():
        raise ValueError("Population estimates cannot be negative")
    bad = a_target.below_poverty_est.notna() & a_target.poverty_universe_est.notna() & (a_target.below_poverty_est > a_target.poverty_universe_est)
    if bad.any():
        raise ValueError("Below-poverty estimate exceeds poverty universe")
    a_target["poverty_rate"] = a_target.below_poverty_est / a_target.poverty_universe_est.where(a_target.poverty_universe_est > 0)

    # A point guaranteed inside each tract, computed in a local metric CRS then
    # transformed to geographic coordinates for ellipsoidal distance.
    pts = target.to_crs("EPSG:26914").geometry.representative_point().to_crs("EPSG:4326")
    facilities = prepare_facilities(hospitals)
    if facilities.empty:
        raise ValueError("No recorded OPEN hospitals with valid coordinates")
    geo = nearest_open_hospital(pts.x.to_numpy(), pts.y.to_numpy(), facilities)
    out = a_target.merge(pd.DataFrame({"GEOID": target.GEOID.to_numpy()}), on="GEOID", validate="one_to_one")
    out = pd.concat([out.reset_index(drop=True), geo.reset_index(drop=True)], axis=1)
    poverty_cut = out.poverty_rate.quantile(QUANTILE, interpolation="linear")
    distance_cut = out.nearest_hospital_distance_km.quantile(QUANTILE, interpolation="linear")
    out["high_poverty"] = out.poverty_rate.ge(poverty_cut)
    out["limited_proximity"] = out.nearest_hospital_distance_km.ge(distance_cut)
    out["priority_both"] = out.high_poverty & out.limited_proximity
    out["poverty_rate_p75_threshold"] = poverty_cut
    out["distance_km_p75_threshold"] = distance_cut
    out["comparison_group"] = "Travis County census tracts"
    out = out.sort_values("GEOID").reset_index(drop=True)
    summary = {
        "county_geoid": COUNTY_GEOID,
        "tract_count": int(len(out)),
        "facility_count_open_valid": int(len(facilities)),
        "poverty_rate_p75": float(poverty_cut),
        "nearest_distance_km_p75": float(distance_cut),
        "priority_tract_count": int(out.priority_both.sum()),
        "priority_total_population_est": float(out.loc[out.priority_both, "total_population_est"].sum()),
        "county_total_population_est": float(out.total_population_est.sum()),
        "priority_below_poverty_est": float(out.loc[out.priority_both, "below_poverty_est"].sum()),
        "priority_poverty_universe_est": float(out.loc[out.priority_both, "poverty_universe_est"].sum()),
        "priority_mean_poverty_rate": float(out.loc[out.priority_both, "poverty_rate"].mean()),
        "priority_mean_nearest_distance_km": float(out.loc[out.priority_both, "nearest_hospital_distance_km"].mean()),
    }
    return out, summary


def run(data_dir: Path, output_dir: Path) -> tuple[pd.DataFrame, dict]:
    acs = pd.read_csv(data_dir / "acs_tx.csv", dtype={"GEOID": str, "state": str, "county": str})
    hospitals = pd.read_csv(data_dir / "hospitals.csv", dtype={"hospital_id": str})
    tracts = gpd.read_file(data_dir / "tracts_tx.gpkg")
    results, summary = build_results(tracts, acs, hospitals)
    output_dir.mkdir(parents=True, exist_ok=True)
    columns = ["GEOID", "NAME", "total_population_est", "poverty_universe_est", "below_poverty_est",
               "poverty_rate", "nearest_hospital_id", "nearest_hospital_name", "nearest_hospital_county",
               "nearest_hospital_county_fips", "nearest_hospital_distance_km", "high_poverty",
               "limited_proximity", "priority_both", "poverty_rate_p75_threshold",
               "distance_km_p75_threshold", "comparison_group"]
    results[columns].to_csv(output_dir / "results.csv", index=False, float_format="%.6f")
    return results, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path(__import__("os").environ.get("AGENT_DATA_DIR", "Data")))
    parser.add_argument("--output-dir", type=Path, default=Path(__import__("os").environ.get("AGENT_WORKSPACE", ".")))
    args = parser.parse_args()
    _, summary = run(args.data_dir, args.output_dir)
    for key, value in summary.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(script)
print('written', w/'analysis.py')