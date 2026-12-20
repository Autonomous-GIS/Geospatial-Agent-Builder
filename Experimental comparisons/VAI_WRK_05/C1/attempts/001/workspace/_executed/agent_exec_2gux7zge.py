from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Compare clipped county road inventory with tract-to-OPEN-hospital proximity.

Run: python analysis.py [input_dir] [output_dir]
Inputs are read-only. Outputs results.csv and QA summary to output directory.
"""
from pathlib import Path
import sys, json
import numpy as np
import pandas as pd
import geopandas as gpd

COUNTIES = {"53033": "King", "53053": "Pierce"}
ROAD_CRS = "EPSG:5070"       # equal-area projection for county length/area
DISTANCE_CRS = "EPSG:32610"  # local UTM for western Washington distances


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
    counties["area_km2"] = counties.to_crs(ROAD_CRS).geometry.area / 1e6

    # Read source linework and intersect with actual county polygon, so no full
    # cross-border feature length is allocated to multiple counties.
    roads = gpd.read_file(indir / "roads_wa.gpkg")
    if roads.crs is None: raise ValueError("Road CRS missing")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any():
        raise ValueError("Null/empty road geometries need resolution")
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
        road_qa[crow.GEOID] = {"candidate_features": int(len(candidate)),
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

    # Valid OPEN records in Washington, regardless of recorded facility type.
    hosp = pd.read_csv(indir / "hospitals.csv")
    hosp = hosp[(hosp.state.astype(str).str.upper() == "WA") &
                (hosp.status.astype(str).str.strip().str.upper() == "OPEN")].copy()
    hosp["latitude"] = pd.to_numeric(hosp.latitude, errors="coerce")
    hosp["longitude"] = pd.to_numeric(hosp.longitude, errors="coerce")
    hosp = hosp.dropna(subset=["latitude", "longitude"])
    hosp = hosp[hosp.latitude.between(45, 50) & hosp.longitude.between(-125, -116)]
    if hosp.empty: raise ValueError("No valid WA OPEN hospital records")
    hosp_geo = gpd.GeoDataFrame(hosp, geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs="EPSG:4326").to_crs(DISTANCE_CRS)

    tracts = gpd.read_file(indir / "tracts_wa.gpkg")
    if tracts.crs is None: raise ValueError("Tract CRS missing")
    tracts["GEOID"] = tracts.GEOID.astype(str).str.zfill(11)
    tracts = tracts[tracts.GEOID.str[:5].isin(COUNTIES)].copy()
    if tracts.geometry.isna().any() or tracts.geometry.is_empty.any(): raise ValueError("Invalid tract geometry")
    tracts["representative_point"] = tracts.geometry.representative_point()
    points = gpd.GeoDataFrame(tracts[["GEOID", "COUNTYFP"]].copy(),
                              geometry=tracts.representative_point(), crs=tracts.crs).to_crs(DISTANCE_CRS)
    # Use nearest join to all recorded OPEN facilities, including possible ties;
    # minimum distance is invariant to ties.
    nearest = gpd.sjoin_nearest(points, hosp_geo[["hospital_id", "geometry"]],
                                how="left", distance_col="nearest_m")
    mindist = nearest.groupby("GEOID", as_index=False).nearest_m.min()
    tract_df = tracts.drop(columns="geometry").merge(mindist, on="GEOID", how="left", validate="one_to_one")
    tract_df["nearest_hospital_km"] = tract_df.nearest_m / 1000
    tract_df = tract_df.merge(acs[["GEOID", "total_population_est"]], on="GEOID", how="left", validate="one_to_one")
    if tract_df.nearest_hospital_km.isna().any(): raise ValueError("Missing nearest facility distance")

    records = []
    qa = {"roads": road_qa, "tracts": {}, "hospital_records_open_wa_valid_coordinates": int(len(hosp_geo)),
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
        "all_target_roads_clipped_and_clipped_length_within_candidates": all(x["length_not_exceed_candidate"] for x in road_qa.values()),
        "tracts_match_acs_one_to_one": bool(len(tract_df) == len(tracts) and tract_df.total_population_est.notna().all()),
        "all_tract_distances_finite_nonnegative": bool(np.isfinite(tract_df.nearest_hospital_km).all() and (tract_df.nearest_hospital_km >= 0).all()),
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
'''
# add os import: script main uses os env
script=script.replace('import sys, json','import sys, json, os')
(w/'analysis.py').write_text(script)
print(w/'analysis.py',len(script))