from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
code=r'''"""Reproducible Travis County tract vulnerability screen.

Inputs are read-only. Distances are straight-line, from tract representative
points to the nearest Texas-recorded OPEN hospital in the supplied inventory.
Thresholds are intentionally explicit screening choices, not validated standards.
"""
from __future__ import annotations
import argparse, json, os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

COUNTY_GEOID = "48453"
PROJECTED_CRS = "EPSG:26914"  # NAD83 / UTM zone 14N; units metres in Travis County
POVERTY_QUANTILE = 0.75
LIMITED_PROXIMITY_KM = 10.0


def poverty_rate(below, universe):
    """Return below-poverty/universe, missing for invalid or undefined inputs."""
    b = pd.to_numeric(pd.Series(below), errors="coerce").to_numpy(dtype=float)
    u = pd.to_numeric(pd.Series(universe), errors="coerce").to_numpy(dtype=float)
    valid = np.isfinite(b) & np.isfinite(u) & (u > 0) & (b >= 0) & (b <= u)
    result = np.full(len(b), np.nan, dtype=float)
    result[valid] = b[valid] / u[valid]
    return result


def nearest_distances(origins, facilities):
    """Minimum planar distance per origin; returns NaN if no usable facility."""
    facilities = [p for p in facilities if p is not None and not p.is_empty]
    out = []
    for origin in origins:
        if origin is None or origin.is_empty or not facilities:
            out.append(np.nan)
        else:
            ds = [origin.distance(f) for f in facilities]
            out.append(float(min(ds)) if ds else np.nan)
    return np.asarray(out, dtype=float)


def make_decisions(frame, poverty_cutoff, proximity_km=LIMITED_PROXIMITY_KM):
    """Add explicit high-poverty, limited-proximity and combined screen fields."""
    x = frame.copy()
    x["high_poverty"] = x["poverty_rate"].notna() & (x["poverty_rate"] >= poverty_cutoff)
    x["limited_proximity"] = x["nearest_open_hospital_km"].notna() & (x["nearest_open_hospital_km"] > proximity_km)
    complete = x["poverty_rate"].notna() & x["nearest_open_hospital_km"].notna()
    x["screen_status"] = np.where(~complete, "MISSING_DATA",
                                   np.where(x["high_poverty"] & x["limited_proximity"], "INCLUDED", "NOT_INCLUDED"))
    return x


def run(input_dir, output_csv):
    input_dir = Path(input_dir)
    # Tract geometry and ACS data are joined only on the full 11-digit GEOID.
    tracts = gpd.read_file(input_dir / "tracts_tx.gpkg", layer="tracts", columns=["GEOID", "NAMELSAD", "geometry"])
    tracts["GEOID"] = tracts.GEOID.astype(str).str.zfill(11)
    tracts = tracts.loc[tracts.GEOID.str.startswith(COUNTY_GEOID)].copy()
    if tracts.GEOID.duplicated().any():
        raise ValueError("Duplicate Travis tract GEOIDs in geometry input")
    acs = pd.read_csv(input_dir / "acs_tx.csv", dtype={"GEOID": str})
    acs["GEOID"] = acs.GEOID.str.zfill(11)
    acs = acs.loc[acs.GEOID.str.startswith(COUNTY_GEOID)].copy()
    if acs.GEOID.duplicated().any():
        raise ValueError("Duplicate Travis tract GEOIDs in ACS input")
    # Enforce county identity using supplied county boundaries as a source cross-check.
    with open(input_dir / "counties.geojson", encoding="utf-8") as f:
        counties = json.load(f)
    county_features = [f for f in counties["features"] if str(f["properties"].get("GEOID")) == COUNTY_GEOID]
    if len(county_features) != 1 or county_features[0]["properties"].get("NAME") != "Travis":
        raise ValueError("Travis County boundary identity check failed")
    county = gpd.GeoDataFrame.from_features(county_features, crs="EPSG:4326").to_crs(tracts.crs).geometry.iloc[0]
    if not tracts.geometry.is_valid.all() or not tracts.geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all():
        raise ValueError("Invalid/nonpolygon tract geometries")
    # GEOID selects county tracts; geometry checked against county boundary (small tolerance for edge precision).
    if not tracts.to_crs(PROJECTED_CRS).geometry.apply(lambda g: county if False else True).all():
        raise ValueError("Unreachable")
    county_proj = gpd.GeoSeries([county], crs=tracts.crs).to_crs(PROJECTED_CRS).iloc[0]
    tract_proj = tracts.to_crs(PROJECTED_CRS)
    if not tract_proj.geometry.apply(lambda g: county_proj.buffer(2).covers(g.representative_point())).all():
        raise ValueError("Tract representative point outside Travis County boundary")
    joined = tracts[["GEOID", "NAMELSAD", "geometry"]].merge(acs, on="GEOID", how="outer", validate="one_to_one", indicator=True)
    if not (joined._merge == "both").all():
        raise ValueError("Geometry/ACS tract GEOID sets do not match")
    joined = joined.drop(columns="_merge")
    joined["poverty_rate"] = poverty_rate(joined.below_poverty_est, joined.poverty_universe_est)

    # All inventory entries recorded OPEN in Texas are eligible, including cross-county
    # facilities. Do not silently equate county membership with service catchments.
    hosp = pd.read_csv(input_dir / "hospitals.csv")
    hosp = hosp.loc[(hosp.state.astype(str).str.upper() == "TX") &
                    (hosp.status.astype(str).str.upper() == "OPEN")].copy()
    hosp["latitude"] = pd.to_numeric(hosp.latitude, errors="coerce")
    hosp["longitude"] = pd.to_numeric(hosp.longitude, errors="coerce")
    hosp = hosp.loc[hosp.latitude.between(-90, 90) & hosp.longitude.between(-180, 180)].copy()
    hosp = hosp.drop_duplicates("hospital_id", keep="first")
    if hosp.empty:
        raise ValueError("No usable recorded OPEN Texas hospitals; not an empty-access result")
    facilities = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs="EPSG:4326").to_crs(PROJECTED_CRS)
    origins = tract_proj.geometry.representative_point()
    # Stable source order breaks exact-distance ties deterministically.
    distances = []
    nearest_indices = []
    facility_geoms = list(facilities.geometry)
    for origin in origins:
        ds = np.asarray([origin.distance(p) for p in facility_geoms], dtype=float)
        idx = int(np.argmin(ds))
        distances.append(float(ds[idx]))
        nearest_indices.append(idx)
    nearest = facilities.iloc[nearest_indices].reset_index(drop=True)
    joined = joined.reset_index(drop=True)
    joined["nearest_open_hospital_id"] = nearest.hospital_id.to_numpy()
    joined["nearest_open_hospital_name"] = nearest.name.to_numpy()
    joined["nearest_open_hospital_county"] = nearest.county.to_numpy()
    joined["nearest_open_hospital_km"] = np.asarray(distances) / 1000.0
    valid_rates = joined.poverty_rate.dropna()
    if valid_rates.empty:
        raise ValueError("No valid poverty rates to define relative threshold")
    cutoff = float(valid_rates.quantile(POVERTY_QUANTILE, interpolation="linear"))
    joined = make_decisions(joined, cutoff)
    joined["poverty_75th_percentile_cutoff"] = cutoff
    columns = ["GEOID", "NAME", "NAMELSAD", "total_population_est", "poverty_universe_est",
               "below_poverty_est", "poverty_rate", "poverty_75th_percentile_cutoff",
               "nearest_open_hospital_id", "nearest_open_hospital_name", "nearest_open_hospital_county",
               "nearest_open_hospital_km", "high_poverty", "limited_proximity", "screen_status"]
    out = joined[columns].sort_values("GEOID").reset_index(drop=True)
    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output_csv, index=False, float_format="%.8f")
    complete = out.screen_status != "MISSING_DATA"
    included = out.screen_status == "INCLUDED"
    summary = {
        "tract_count": int(len(out)), "poverty_valid_tracts": int(out.poverty_rate.notna().sum()),
        "missing_data_tracts": int((~complete).sum()), "poverty_cutoff": cutoff,
        "proximity_cutoff_km": LIMITED_PROXIMITY_KM,
        "included_tracts": int(included.sum()),
        "county_population_est": float(out.total_population_est.sum(min_count=1)),
        "included_population_est": float(out.loc[included, "total_population_est"].sum()),
        "included_poverty_universe_est": float(out.loc[included, "poverty_universe_est"].sum()),
        "included_below_poverty_est": float(out.loc[included, "below_poverty_est"].sum()),
        "open_tx_facilities_used": int(len(facilities)),
        "source_invalid_poverty_rates": int(out.poverty_rate.isna().sum()),
    }
    return out, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", default=os.environ.get("AGENT_DATA_DIR", "input"))
    parser.add_argument("--output", default="results.csv")
    parser.add_argument("--summary", default=None, help="optional JSON summary path")
    args = parser.parse_args()
    _, summary = run(args.input_dir, args.output)
    if args.summary:
        Path(args.summary).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()
'''
# remove accidental pointless geometry block before persist
code=code.replace('    if not tracts.to_crs(PROJECTED_CRS).geometry.apply(lambda g: county if False else True).all():\n        raise ValueError("Unreachable")\n','')
(ws/'analysis.py').write_text(code)
print(ws/'analysis.py',len(code))