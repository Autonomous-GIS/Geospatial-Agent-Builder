from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Build comparable hospital and road profiles for three Arizona counties.

Inputs are read-only files under AGENT_DATA_DIR. Outputs results.csv beside this
script (AGENT_WORKSPACE). Road lengths are spatially clipped to county land
polygons before measurement; hospital assignment uses supplied county FIPS.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
TARGET = {"04013": "Maricopa", "04021": "Pinal", "04019": "Pima"}
ORDER = ["04013", "04021", "04019"]
METRIC_CRS = "EPSG:5070"  # CONUS Albers, metres; suitable for AZ regional lengths/areas

# County land area is the supplied Census land-area attribute (square miles).
counties = gpd.read_file(DATA / "counties.geojson")
counties["GEOID"] = counties["GEOID"].astype(str).str.zfill(5)
counties = counties[counties["GEOID"].isin(TARGET)].copy()
if set(counties["GEOID"]) != set(TARGET):
    raise ValueError("County polygons missing or duplicated for target GEOIDs")
counties = counties.to_crs(METRIC_CRS).set_index("GEOID").loc[ORDER].reset_index()
counties["county"] = counties["GEOID"].map(TARGET)
counties["land_area_km2"] = counties["CENSUSAREA"].astype(float) * 2.589988110336
counties["geometry_area_km2"] = counties.geometry.area / 1_000_000
if (counties["CENSUSAREA"] <= 0).any() or counties.geometry.is_empty.any():
    raise ValueError("Invalid county area/geometry")
# The supplied land area and projected polygon area should be close in scale.
area_relative_difference = (counties.geometry_area_km2 / counties.land_area_km2 - 1).abs()
if (area_relative_difference > 0.02).any():
    raise ValueError("Projected polygon area differs from supplied land area by >2%")

# OPEN hospitals: preserve the provided FIPS/county assignment. Do not infer
# capacity for missing beds; observed bed sums are partial known totals.
h = pd.read_csv(DATA / "hospitals.csv")
h["county_fips5"] = h["county_fips"].astype(str).str.replace(r"\\.0$", "", regex=True).str.zfill(5)
hopen = h[(h["state"] == "AZ") & (h["status"].astype(str).str.upper() == "OPEN") & h["county_fips5"].isin(TARGET)].copy()
if hopen["hospital_id"].duplicated().any():
    raise ValueError("Duplicate hospital_id among target OPEN records")
if not (hopen["county"].eq(hopen["county_fips5"].map(TARGET))).all():
    raise ValueError("Hospital county label/FIPS mismatch in target records")
if hopen[["latitude", "longitude"]].isna().any().any():
    raise ValueError("Target OPEN hospital coordinate missing; location QA incomplete")

hsummary = {}
for geoid in ORDER:
    q = hopen[hopen["county_fips5"] == geoid]
    known = q["beds"].notna()
    hsummary[geoid] = {
        "open_hospitals_recorded": int(len(q)),
        "beds_recorded_sum": float(q.loc[known, "beds"].sum()),
        "open_hospitals_with_beds_n": int(known.sum()),
        "open_hospitals_beds_missing_n": int((~known).sum()),
    }

# Audit coordinate-in-polygon agreement, but retain supplied administrative
# assignment for the profile. A point mismatch is surfaced in results.csv.
points = gpd.GeoDataFrame(
    hopen.copy(), geometry=gpd.points_from_xy(hopen["longitude"], hopen["latitude"]),
    crs="EPSG:4326"
).to_crs(METRIC_CRS)
point_join = gpd.sjoin(points, counties[["GEOID", "geometry"]], how="left", predicate="within")
point_join["reported_geoid"] = point_join["county_fips5"]
point_join["coordinate_mismatch"] = point_join["GEOID"].isna() | (point_join["GEOID"] != point_join["reported_geoid"])
coord_mismatch = point_join.groupby("reported_geoid")["coordinate_mismatch"].sum().to_dict()

# Roads: query spatial candidates then intersect with each polygon. This avoids
# attributing a full crossing feature to multiple counties. No road county tag
# is used as a substitute for territorial clipping.
roads = gpd.read_file(DATA / "roads_az.gpkg").to_crs(METRIC_CRS)
if roads.geometry.isna().any() or roads.geometry.is_empty.any():
    raise ValueError("Road input has null/empty geometry")
road_index = roads.sindex
road_summary = {}
for _, county in counties.iterrows():
    candidate_ix = road_index.query(county.geometry, predicate="intersects")
    candidates = roads.iloc[candidate_ix]
    clipped_length_m = candidates.geometry.intersection(county.geometry).length
    positive = clipped_length_m > 0
    road_summary[county["GEOID"]] = {
        "mapped_road_length_km_clipped": float(clipped_length_m.sum() / 1000),
        "road_features_intersecting_n": int(positive.sum()),
    }
# Conservation check: individual county clips sum to the clip against the
# union. Counties are non-overlapping; boundary-only coincidences add no length.
county_union = counties.geometry.union_all()
union_ix = road_index.query(county_union, predicate="intersects")
union_length_km = float(roads.iloc[union_ix].geometry.intersection(county_union).length.sum() / 1000)
county_length_sum_km = sum(x["mapped_road_length_km_clipped"] for x in road_summary.values())
if not np.isclose(county_length_sum_km, union_length_km, rtol=1e-9, atol=1e-5):
    raise ValueError("County road lengths fail union conservation check")

pop = pd.read_csv(DATA / "county_population.csv")
pop["GEOID"] = pop["GEOID"].astype(str).str.zfill(5)
pop = pop[(pop["state_name"] == "Arizona") & pop["GEOID"].isin(TARGET)]
if pop["GEOID"].duplicated().any() or set(pop["GEOID"]) != set(TARGET):
    raise ValueError("Population denominator missing/duplicated for target counties")

rows = []
for _, county in counties.iterrows():
    geoid = county["GEOID"]
    population = int(pop.loc[pop.GEOID == geoid, "population_2024"].iloc[0])
    if population <= 0:
        raise ValueError("Population denominator must be positive")
    hs, rs = hsummary[geoid], road_summary[geoid]
    rows.append({
        "county": TARGET[geoid], "county_fips": geoid,
        "population_2024_persons": population,
        "land_area_km2": county["land_area_km2"],
        **hs,
        "open_hospital_beds_missing_pct": 100 * hs["open_hospitals_beds_missing_n"] / hs["open_hospitals_recorded"],
        "open_hospitals_per_100k_population": hs["open_hospitals_recorded"] / population * 100_000,
        "recorded_beds_per_1000_population": hs["beds_recorded_sum"] / population * 1_000,
        "open_hospital_points_outside_reported_county_n": int(coord_mismatch.get(geoid, 0)),
        **rs,
        "road_km_per_sq_km_land": rs["mapped_road_length_km_clipped"] / county["land_area_km2"],
        "road_km_per_1000_population": rs["mapped_road_length_km_clipped"] / population * 1_000,
    })
result = pd.DataFrame(rows)
# Reduce floating presentation noise while retaining useful precision.
for col in ["land_area_km2", "open_hospital_beds_missing_pct", "open_hospitals_per_100k_population",
            "recorded_beds_per_1000_population", "mapped_road_length_km_clipped",
            "road_km_per_sq_km_land", "road_km_per_1000_population"]:
    result[col] = result[col].round(4)
result.to_csv(OUT / "results.csv", index=False)
print(f"Wrote {OUT / 'results.csv'}")
print(f"Road length sum={county_length_sum_km:.6f} km; union={union_length_km:.6f} km")
print(f"Hospital point/reporting county mismatches={int(point_join.coordinate_mismatch.sum())}")
print(result.to_string(index=False))
'''
(W/'analysis.py').write_text(script)
print('saved',W/'analysis.py')