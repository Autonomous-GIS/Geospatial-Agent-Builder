#!/usr/bin/env python3
"""Compare clipped county road inventory with tract-to-OPEN-hospital proximity.

Run: python analysis.py [input_dir] [output_dir]
Inputs are read-only. Outputs results.csv and QA summary to output directory.
"""
from pathlib import Path
import sys, json, os
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely

COUNTIES = {"53033": "King", "53053": "Pierce"}
ROAD_CRS = "EPSG:5070"       # equal-area projection for county length/area


def weighted_median(values, weights):
    v = np.asarray(values, dtype=float); w = np.asarray(weights, dtype=float)
    ok = np.isfinite(v) & np.isfinite(w) & (w > 0)
    if not ok.any(): return np.nan
    v, w = v[ok], w[ok]
    order = np.argsort(v); v, w = v[order], w[order]
    return float(v[np.searchsorted(np.cumsum(w), .5*w.sum(), side="left")])


def main(indir: Path, outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    # County boundaries; retain only target county geometries.
    county_all = gpd.read_file(indir / "counties.geojson")
    county_all["GEOID"] = county_all["GEOID"].astype(str).str.zfill(5)
    counties = county_all[county_all.GEOID.isin(COUNTIES)].copy()
    if set(counties.GEOID) != set(COUNTIES):
        raise ValueError("King/Pierce county boundaries not found")
    if counties.crs is None: raise ValueError("County CRS missing")
    if not counties.geometry.is_valid.all(): raise ValueError("Invalid county geometry")
    # CENSUSAREA is the supplied Census land-area field in square miles;
    # avoid treating water area in polygon geometries as land area.
    counties["area_km2"] = pd.to_numeric(counties.CENSUSAREA) * 2.589988110336

    # Read source linework and intersect with actual county polygon, so no full
    # cross-border feature length is allocated to multiple counties.
    roads = gpd.read_file(indir / "roads_wa.gpkg")
    if roads.crs is None: raise ValueError("Road CRS missing")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any():
        raise ValueError("Null/empty road geometries need resolution")
    if not roads.geometry.is_valid.all(): raise ValueError("Invalid road geometry")
    road_rows_source = len(roads)
    # The inventory repeats some identical physical lines (including across
    # county IDs). Deduplicate normalized geometry globally before clipping.
    roads["_geom_key"] = roads.geometry.map(lambda g: shapely.normalize(g).wkb)
    duplicate_geometry_rows = int(roads._geom_key.duplicated().sum())
    roads = roads.drop_duplicates("_geom_key", keep="first").drop(columns="_geom_key").reset_index(drop=True)
    unique_road_geometries = bool(roads.geometry.map(lambda g: shapely.normalize(g).wkb).is_unique)
    if not unique_road_geometries: raise ValueError("Road geometry de-duplication failed")
    roads_proj = roads.to_crs(ROAD_CRS)
    sindex = roads_proj.sindex
    county_road_km = {}
    road_qa = {}
    for _, crow in counties.iterrows():
        boundary = gpd.GeoSeries([crow.geometry], crs=counties.crs).to_crs(ROAD_CRS).iloc[0]
        idx = sindex.query(boundary, predicate="intersects")
        candidate = roads_proj.iloc[idx]
        clipped = candidate.geometry.intersection(boundary)
        length_m = clipped.length
        county_road_km[crow.GEOID] = float(length_m.sum() / 1000)
        candidate_len = float(candidate.geometry.length.sum())
        road_qa[crow.GEOID] = {"candidate_features_unique_geometry": int(len(candidate)),
            "clipped_features_nonzero": int((length_m > 0).sum()),
            "candidate_length_km": candidate_len/1000,
            "clipped_length_km": float(length_m.sum()/1000),
            "length_not_exceed_candidate": bool(length_m.sum() <= candidate_len + 1e-5)}

    # Population denominators and ACS population for tract weighting/reconciliation.
    cp = pd.read_csv(indir / "county_population.csv", dtype={"GEOID": str})
    cp["GEOID"] = cp.GEOID.str.zfill(5)
    cp = cp[(cp.GEOID.isin(COUNTIES)) & (cp.state_name == "Washington")].set_index("GEOID")
    acs = pd.read_csv(indir / "acs_wa.csv", dtype={"GEOID": str})
    acs["GEOID"] = acs.GEOID.str.zfill(11)
    acs["total_population_est"] = pd.to_numeric(acs.total_population_est, errors="coerce")

    # All valid-coordinate recorded OPEN hospitals nationally, regardless of
    # facility type. Geodesic calculations allow cross-state candidates and
    # avoid projection distortion for the nationwide inventory.
    hosp = pd.read_csv(indir / "hospitals.csv")
    hosp = hosp[hosp.status.astype(str).str.strip().str.upper() == "OPEN"].copy()
    hosp["latitude"] = pd.to_numeric(hosp.latitude, errors="coerce")
    hosp["longitude"] = pd.to_numeric(hosp.longitude, errors="coerce")
    hosp = hosp.dropna(subset=["latitude", "longitude"])
    hosp = hosp[hosp.latitude.between(-90, 90) & hosp.longitude.between(-180, 180)].reset_index(drop=True)
    open_count = int((pd.read_csv(indir / "hospitals.csv").status.astype(str).str.strip().str.upper() == "OPEN").sum())
    if hosp.empty: raise ValueError("No valid-coordinate OPEN hospital records")
    from pyproj import Geod
    geod = Geod(ellps="WGS84")

    tracts = gpd.read_file(indir / "tracts_wa.gpkg")
    if tracts.crs is None: raise ValueError("Tract CRS missing")
    tracts["GEOID"] = tracts.GEOID.astype(str).str.zfill(11)
    tracts = tracts[tracts.GEOID.str[:5].isin(COUNTIES)].copy()
    if tracts.geometry.isna().any() or tracts.geometry.is_empty.any() or not tracts.geometry.is_valid.all(): raise ValueError("Invalid tract geometry")
    rep = tracts.geometry.representative_point()
    # Exact nearest geodesic distance over every OPEN record. The full national
    # inventory is retained; nearest-state QA reveals whether border providers matter.
    lon = np.asarray([p.x for p in rep], dtype=float)
    lat = np.asarray([p.y for p in rep], dtype=float)
    h_lon = hosp.longitude.to_numpy(dtype=float); h_lat = hosp.latitude.to_numpy(dtype=float)
    nearest_m_values = np.empty(len(tracts), dtype=float)
    nearest_states = []
    for i, (x, y) in enumerate(zip(lon, lat)):
        _, _, dist = geod.inv(np.full(len(hosp), x), np.full(len(hosp), y), h_lon, h_lat)
        j = int(np.argmin(dist))
        nearest_m_values[i] = float(dist[j])
        nearest_states.append(str(hosp.iloc[j].state))
    tract_df = tracts.drop(columns="geometry").copy()
    tract_df["nearest_m"] = nearest_m_values
    tract_df["nearest_state"] = nearest_states
    tract_df["nearest_hospital_km"] = tract_df.nearest_m / 1000
    tract_df = tract_df.merge(acs[["GEOID", "total_population_est"]], on="GEOID", how="left", validate="one_to_one")
    if tract_df.nearest_hospital_km.isna().any(): raise ValueError("Missing nearest facility distance")

    records = []
    qa = {"roads": road_qa, "road_rows_source": road_rows_source,
          "duplicate_geometries_removed": duplicate_geometry_rows,
          "road_rows_after_geometry_dedup": int(len(roads)),
          "tracts": {}, "hospital_records_open_national": open_count,
          "hospital_records_open_valid_coordinates_national": int(len(hosp)),
          "hospital_records_open_without_valid_coordinates": int(open_count-len(hosp)),
          "nearest_hospital_states": tract_df.nearest_state.value_counts().to_dict(),
          "hospital_types_included": sorted(hosp.type.dropna().astype(str).unique().tolist())}
    for geoid, name in COUNTIES.items():
        pop = int(cp.loc[geoid, "population_2024"])
        area = float(counties.loc[counties.GEOID == geoid, "area_km2"].iloc[0])
        county_tracts = tract_df[tract_df.GEOID.str[:5] == geoid].copy()
        acs_sum = float(county_tracts.total_population_est.sum(min_count=1))
        ds = county_tracts.nearest_hospital_km
        weights = county_tracts.total_population_est
        rec = {"county_geoid": geoid, "county": name,
            "road_centerline_km_clipped": county_road_km[geoid],
            "county_population_2024": pop,
            "road_km_per_1000_residents_2024": county_road_km[geoid] / pop * 1000,
            "county_land_area_km2": area,
            "road_km_per_100_km2": county_road_km[geoid] / area * 100,
            "tract_count": int(len(county_tracts)),
            "tract_acs_population_sum_est": acs_sum,
            "tract_acs_vs_county_pop_pct_diff": (acs_sum / pop - 1) * 100,
            "nearest_open_hospital_km_tract_median": float(ds.median()),
            "nearest_open_hospital_km_tract_p90": float(ds.quantile(.90)),
            "nearest_open_hospital_km_tract_max": float(ds.max()),
            "nearest_open_hospital_km_tract_min": float(ds.min()),
            "nearest_open_hospital_km_population_weighted_median": weighted_median(ds, weights),
            "tract_pct_over_5km": float((ds > 5).mean()*100),
            "tract_pct_over_10km": float((ds > 10).mean()*100),
            "tract_pct_over_20km": float((ds > 20).mean()*100),
            "acs_population_pct_over_5km": float(weights[ds > 5].sum()/weights.sum()*100),
            "acs_population_pct_over_10km": float(weights[ds > 10].sum()/weights.sum()*100),
            "acs_population_pct_over_20km": float(weights[ds > 20].sum()/weights.sum()*100)}
        records.append(rec)
        qa["tracts"][name] = {"count":len(county_tracts), "acs_population_missing":int(weights.isna().sum()),
            "distance_min_km":float(ds.min()), "distance_max_km":float(ds.max()),
            "population_weight_sum":float(weights.sum())}
    results = pd.DataFrame(records)
    results.to_csv(outdir / "results.csv", index=False, float_format="%.6f")
    qa["validations"] = {
        "both_target_counties_present": True,
        "road_geometry_unique_after_dedup": unique_road_geometries,
        "all_target_roads_clipped_and_clipped_length_within_candidates": all(x["length_not_exceed_candidate"] for x in road_qa.values()),
        "tracts_match_acs_one_to_one": bool(len(tract_df) == len(tracts) and tract_df.total_population_est.notna().all()),
        "all_tract_distances_finite_nonnegative": bool(np.isfinite(tract_df.nearest_hospital_km).all() and (tract_df.nearest_hospital_km >= 0).all()),
        "all_nearest_facilities_in_WA": bool((tract_df.nearest_state == "WA").all()),
        "county_population_inputs_present": bool(len(cp) == 2),
        "tract_population_sum_diff_within_5pct": bool((results.tract_acs_vs_county_pop_pct_diff.abs() <= 5).all()),
    }
    (outdir / "qa_summary.json").write_text(json.dumps(qa, indent=2))
    print(results.to_string(index=False))
    print("VALIDATIONS", json.dumps(qa["validations"], sort_keys=True))

if __name__ == "__main__":
    default_in = Path(os.environ.get("AGENT_DATA_DIR", "input"))
    default_out = Path(os.environ.get("AGENT_WORKSPACE", "."))
    inp = Path(sys.argv[1]) if len(sys.argv) > 1 else default_in
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else default_out
    main(inp, out)
