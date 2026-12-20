import os
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Build a comparable Maricopa/Pinal/Pima hospital and mapped-road profile.

Run with AGENT_DATA_DIR and AGENT_WORKSPACE set (as in the supplied environment).
Road stock is the sum of unique LINEARID feature geometries clipped to each county,
measured in EPSG:26912. Hospital county is assigned by point-in-county location;
source county labels are retained for discrepancy checks.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
TARGET = {"Maricopa": "04013", "Pinal": "04021", "Pima": "04019"}
METRIC_CRS = "EPSG:26912"  # UTM zone 12N, appropriate for the three counties

# County polygons: choose Arizona counties by GEOID, validate before measurement.
all_counties = gpd.read_file(DATA / "counties.geojson")
all_counties["GEOID"] = all_counties["GEOID"].astype(str).str.zfill(5)
az = all_counties[all_counties["GEOID"].str.startswith("04")].copy()
counties = az[az["GEOID"].isin(TARGET.values())].copy()
assert set(counties["GEOID"]) == set(TARGET.values())
assert counties.geometry.notna().all() and counties.geometry.is_valid.all()
county_by_geoid = counties.set_index("GEOID")

# Facilities: use only records explicitly marked OPEN. Locate coordinates within
# Arizona county boundaries; source county labels are separately tabulated.
hosp = pd.read_csv(DATA / "hospitals.csv", low_memory=False)
assert hosp["hospital_id"].notna().all() and hosp["hospital_id"].is_unique
assert hosp["status"].notna().all()
assert hosp["latitude"].notna().all() and hosp["longitude"].notna().all()
hosp["county_fips"] = hosp["county_fips"].astype(str).str.zfill(4)
pts = gpd.GeoDataFrame(
    hosp.copy(), geometry=gpd.points_from_xy(hosp.longitude, hosp.latitude), crs="EPSG:4326"
)
assigned = gpd.sjoin(pts, az[["GEOID", "geometry"]], how="left", predicate="within")
# Point-on-boundary fallback: retain only unique polygon match; no arbitrary county choice.
no_match = assigned[assigned["GEOID"].isna()].drop(columns=["index_right", "GEOID"], errors="ignore")
if len(no_match):
    boundary_matches = gpd.sjoin(no_match, az[["GEOID", "geometry"]], how="left", predicate="intersects")
    counts = boundary_matches.groupby("hospital_id")["GEOID"].nunique()
    unique_ids = counts[counts == 1].index
    unique_match = boundary_matches[boundary_matches.hospital_id.isin(unique_ids)].drop_duplicates("hospital_id")
    assigned = pd.concat([assigned[assigned.GEOID.notna()], unique_match], ignore_index=True)
else:
    assigned = assigned[assigned.GEOID.notna()].copy()
assert assigned["hospital_id"].is_unique, "Ambiguous or duplicate point-to-county assignment"

open_rows = assigned[assigned.status.astype(str).str.upper().eq("OPEN")].copy()
open_rows = open_rows[open_rows.GEOID.isin(TARGET.values())].copy()
source_open = hosp[hosp.status.astype(str).str.upper().eq("OPEN") & hosp.county.isin(TARGET)].copy()

# Roads: the input is a statewide set of LineStrings. LINEARID is unique
# identifying metadata; repeated rows for the same LINEARID have identical
# geometries, so retain one to avoid double-counting repeated county copies.
roads = gpd.read_file(DATA / "roads_az.gpkg", layer="roads",
                      columns=["LINEARID", "county_geoid"])
assert roads.crs is not None and roads.geometry.notna().all() and not roads.geometry.is_empty.any()
assert roads.LINEARID.notna().all()
repeat_ids = roads[roads.LINEARID.duplicated(keep=False)]
if len(repeat_ids):
    geom_counts = repeat_ids.groupby("LINEARID").geometry.nunique()
    assert (geom_counts <= 1).all(), "Repeated LINEARID with different geometries: inspect before deduplicating"
roads = roads.drop_duplicates("LINEARID").copy()

records = []
for name, geoid in TARGET.items():
    county = county_by_geoid.loc[geoid]
    poly = county.geometry
    area_km2 = gpd.GeoSeries([poly], crs=counties.crs).to_crs(METRIC_CRS).area.iloc[0] / 1e6
    hloc = open_rows[open_rows.GEOID.eq(geoid)]
    hsource = source_open[source_open.county.eq(name)]
    bed_known = hloc.beds.notna()

    # Query candidate features spatially, then clip their linework to this
    # county polygon. All Arizona features are eligible so cross-border lines
    # are measured on their within-county portions, regardless of source tag.
    candidates = roads.iloc[roads.sindex.query(poly, predicate="intersects")]
    clipped = gpd.clip(candidates, gpd.GeoDataFrame(geometry=[poly], crs=counties.crs))
    roads_km = clipped.to_crs(METRIC_CRS).geometry.length.sum() / 1000.0
    attributed_elsewhere = int((candidates.county_geoid.astype(str) != geoid).sum())

    poprow = pd.read_csv(DATA / "county_population.csv")
    popmatch = poprow[poprow.GEOID.astype(str).str.zfill(5).eq(geoid)]
    assert len(popmatch) == 1
    population = int(popmatch.population_2024.iloc[0])
    records.append({
        "county": name,
        "population_2024_persons": population,
        "county_area_km2": area_km2,
        "open_hospitals_location_assigned": len(hloc),
        "open_hospitals_source_county_label": len(hsource),
        "open_hospitals_with_reported_beds": int(bed_known.sum()),
        "open_hospitals_beds_missing": int((~bed_known).sum()),
        "reported_open_beds_total": float(hloc.loc[bed_known, "beds"].sum()),
        "open_hospitals_per_100k_population": len(hloc) / population * 100000,
        "reported_open_beds_per_1000_population": hloc.loc[bed_known, "beds"].sum() / population * 1000,
        "mapped_roads_km_clipped": roads_km,
        "mapped_road_km_per_100_km2": roads_km / area_km2 * 100,
        "mapped_road_km_per_1000_population": roads_km / population * 1000,
    })
    print(f"{name}: {len(hloc)} spatially assigned OPEN records ({len(hsource)} by source label); "
          f"{roads_km:.3f} road km; {attributed_elsewhere} intersecting road features tagged to another county")

result = pd.DataFrame(records)
assert len(result) == 3 and result.county.is_unique
assert (result.open_hospitals_location_assigned ==
        result.open_hospitals_with_reported_beds + result.open_hospitals_beds_missing).all()
assert result.population_2024_persons.gt(0).all() and result.county_area_km2.gt(0).all()
assert result.mapped_roads_km_clipped.gt(0).all()
result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print("wrote", OUT / "results.csv")
print(result.to_string(index=False))
'''
(w/'analysis.py').write_text(script)
print(w/'analysis.py')