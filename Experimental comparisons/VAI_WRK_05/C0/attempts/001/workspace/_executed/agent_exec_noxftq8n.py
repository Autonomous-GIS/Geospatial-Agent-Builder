import os, textwrap, pathlib
W=os.environ['AGENT_WORKSPACE']
p=pathlib.Path(W)/'analysis.py'
p.write_text(r'''#!/usr/bin/env python3
"""Compare mapped road provision and tract proximity to recorded OPEN hospitals.
Inputs are read-only files under AGENT_DATA_DIR; outputs go beside this script.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = os.environ.get("AGENT_DATA_DIR", "../input")
OUT = os.environ.get("AGENT_WORKSPACE", ".")
COUNTIES = {"53033": "King", "53053": "Pierce"}
CRS_M = "EPSG:32610"  # suitable local metric CRS for King/Pierce counties

def main():
    tracts = gpd.read_file(os.path.join(DATA, "tracts_wa.gpkg"))
    tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
    tracts = tracts[tracts.GEOID.str[:5].isin(COUNTIES)].copy()
    tracts["county_geoid"] = tracts.GEOID.str[:5]

    acs = pd.read_csv(os.path.join(DATA, "acs_wa.csv"), dtype={"GEOID": str})
    acs["GEOID"] = acs.GEOID.str.zfill(11)
    acs = acs[["GEOID", "total_population_est"]].drop_duplicates("GEOID")
    tracts = tracts.merge(acs, on="GEOID", how="left", validate="one_to_one")

    # Representative points are guaranteed to lie within each tract. This is
    # straight-line distance, not a road-network travel distance.
    trm = tracts.to_crs(CRS_M)
    reps = trm.geometry.representative_point()
    hospitals = pd.read_csv(os.path.join(DATA, "hospitals.csv"))
    hospitals = hospitals[(hospitals.state == "WA") & (hospitals.status == "OPEN")].copy()
    hospitals = hospitals.dropna(subset=["latitude", "longitude"])
    hpts = gpd.GeoDataFrame(hospitals,
        geometry=gpd.points_from_xy(hospitals.longitude, hospitals.latitude), crs="EPSG:4326").to_crs(CRS_M)
    hxy = np.column_stack([hpts.geometry.x.to_numpy(), hpts.geometry.y.to_numpy()])
    rxy = np.column_stack([reps.x.to_numpy(), reps.y.to_numpy()])
    # Small point sets: an exact vectorized Euclidean distance matrix is clear and reproducible.
    d_km = np.sqrt(((rxy[:, None, :] - hxy[None, :, :]) ** 2).sum(axis=2)).min(axis=1) / 1000.0
    tracts["nearest_open_hospital_km"] = d_km

    roads = gpd.read_file(os.path.join(DATA, "roads_wa.gpkg"))
    roads["county_geoid"] = roads.county_geoid.astype(str).str.zfill(5)
    roads = roads[roads.county_geoid.isin(COUNTIES)].copy()
    roads_m = roads.to_crs(CRS_M)
    roads_m["length_km"] = roads_m.geometry.length / 1000.0
    road_stats = roads_m.groupby("county_geoid").agg(
        mapped_road_km=("length_km", "sum"), mapped_road_feature_count=("length_km", "size"))

    boundaries = gpd.read_file(os.path.join(DATA, "counties.geojson"))
    boundaries["GEOID"] = boundaries.GEOID.astype(str).str.zfill(5)
    area = boundaries[boundaries.GEOID.isin(COUNTIES)].set_index("GEOID")["CENSUSAREA"] * 2.589988110336
    pop = pd.read_csv(os.path.join(DATA, "county_population.csv"), dtype={"GEOID": str})
    pop = pop[pop.GEOID.isin(COUNTIES)].set_index("GEOID")["population_2024"]
    open_by_county = hospitals.assign(county_geoid=hospitals.county_fips.astype(str).str.zfill(5)).groupby("county_geoid").size()

    summaries = []
    outrows = []
    for geoid, county in COUNTIES.items():
        ts = tracts[tracts.county_geoid == geoid].copy()
        rd_km = float(road_stats.loc[geoid, "mapped_road_km"])
        land_km2 = float(area.loc[geoid])
        county_pop = int(pop.loc[geoid])
        tpop = ts.total_population_est.fillna(0).clip(lower=0).to_numpy(dtype=float)
        dist = ts.nearest_open_hospital_km.to_numpy(dtype=float)
        w = tpop
        thresholds = {k: float((w[dist <= k].sum() / w.sum()) * 100) if w.sum() else np.nan for k in (5, 10, 20)}
        s = dict(level="county_summary", county=county, county_geoid=geoid,
            tract_geoid="", tract_population_est=np.nan, county_population_2024=county_pop,
            mapped_road_km=rd_km, land_area_km2=land_km2,
            road_km_per_km2=rd_km / land_km2,
            road_km_per_1000_county_population=rd_km / county_pop * 1000,
            mapped_road_feature_count=int(road_stats.loc[geoid, "mapped_road_feature_count"]),
            tracts_n=len(ts), open_hospitals_in_county=int(open_by_county.get(geoid, 0)),
            nearest_open_hospital_km=np.nan,
            tract_distance_min_km=float(np.min(dist)), tract_distance_p10_km=float(np.quantile(dist,.1)),
            tract_distance_median_km=float(np.median(dist)), tract_distance_p90_km=float(np.quantile(dist,.9)),
            tract_distance_max_km=float(np.max(dist)),
            tract_pop_pct_within_5km=thresholds[5], tract_pop_pct_within_10km=thresholds[10],
            tract_pop_pct_within_20km=thresholds[20])
        summaries.append(s)
        outrows.append(s)
        for _, t in ts.iterrows():
            outrows.append(dict(level="tract", county=county, county_geoid=geoid,
                tract_geoid=t.GEOID, tract_population_est=t.total_population_est,
                county_population_2024=county_pop, mapped_road_km=rd_km,
                land_area_km2=land_km2, road_km_per_km2=rd_km/land_km2,
                road_km_per_1000_county_population=rd_km/county_pop*1000,
                mapped_road_feature_count=int(road_stats.loc[geoid,"mapped_road_feature_count"]),
                tracts_n=len(ts), open_hospitals_in_county=int(open_by_county.get(geoid,0)),
                nearest_open_hospital_km=float(t.nearest_open_hospital_km),
                tract_distance_min_km=np.nan, tract_distance_p10_km=np.nan,
                tract_distance_median_km=np.nan, tract_distance_p90_km=np.nan,
                tract_distance_max_km=np.nan, tract_pop_pct_within_5km=np.nan,
                tract_pop_pct_within_10km=np.nan, tract_pop_pct_within_20km=np.nan))
    result = pd.DataFrame(outrows)
    result.to_csv(os.path.join(OUT, "results.csv"), index=False, float_format="%.4f")
    print(pd.DataFrame(summaries)[["county","mapped_road_km","road_km_per_km2",
        "road_km_per_1000_county_population","open_hospitals_in_county","tracts_n",
        "tract_distance_median_km","tract_distance_p10_km","tract_distance_p90_km",
        "tract_pop_pct_within_5km","tract_pop_pct_within_10km","tract_pop_pct_within_20km"]].to_string(index=False))
    print("tract rows", len(result[result.level == "tract"]), "output rows",len(result),
          "WA OPEN hospitals with coordinates",len(hospitals))

if __name__ == "__main__":
    main()
''')
print(p, p.stat().st_size)
