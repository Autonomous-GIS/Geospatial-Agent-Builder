import os, pathlib, textwrap, json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""King County hospital proximity screen using supplied local files.

Method: every King County tract Census internal point to nearest recorded OPEN
hospital coordinate (all hospital types, including nearby counties), straight-line
WGS84 geodesic miles. General-acute-care sensitivity is reported separately.
Requires pandas, geopandas, scikit-learn, pyproj.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from sklearn.neighbors import BallTree
from pyproj import Geod

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_FIPS = "53033"
GEOD = Geod(ellps="WGS84")

h = pd.read_csv(DATA / "hospitals.csv")
h["county_fips_norm"] = pd.to_numeric(h["county_fips"], errors="coerce").astype("Int64").astype("string").str.zfill(5)
h["status_norm"] = h["status"].astype("string").str.strip().str.upper()
valid_coord = (h["latitude"].between(-90, 90) & h["longitude"].between(-180, 180))
open_h = h.loc[h.status_norm.eq("OPEN") & valid_coord].copy()

tracts = gpd.read_file(DATA / "tracts_wa.gpkg")
tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
king = tracts.loc[(tracts.STATEFP.astype(str).str.zfill(2) == "53") &
                  (tracts.COUNTYFP.astype(str).str.zfill(3) == "033")].copy()
acs = pd.read_csv(DATA / "acs_wa.csv", dtype={"GEOID": str})
acs["GEOID"] = acs["GEOID"].astype(str).str.zfill(11)
assert acs.GEOID.is_unique and king.GEOID.is_unique
king = king.merge(acs[["GEOID", "total_population_est"]], on="GEOID", how="left", validate="one_to_one")
assert len(king) == 495 and king.total_population_est.notna().all()

# Confirm county-coded hospital inventory and point placement independently.
county_records = h.loc[h.county_fips_norm.eq(COUNTY_FIPS)]
county_open = county_records.loc[county_records.status_norm.eq("OPEN")]
county_closed = county_records.loc[county_records.status_norm.eq("CLOSED")]
county_open_acute = county_open.loc[county_open.type.astype(str).str.upper().eq("GENERAL ACUTE CARE")]
counties = gpd.read_file(DATA / "counties.geojson")
counties["GEOID_norm"] = counties.GEOID.astype(str).str.zfill(5)
king_poly = counties.loc[counties.GEOID_norm.eq(COUNTY_FIPS)].to_crs("EPSG:4326").geometry.iloc[0]
pts = gpd.GeoSeries(gpd.points_from_xy(county_open.longitude, county_open.latitude), crs="EPSG:4326")
assert len(pts) == len(county_open) and pts.map(king_poly.covers).all()
assert h.hospital_id.is_unique

# Spherical BallTree proposes nearest candidate; WGS84 ellipsoidal inverse
# gives final distance for the selected candidate. Coordinates are tract
# Census internal points, not resident addresses or population-weighted centroids.
def nearest(origin_latlon, facilities):
    if facilities.empty:
        raise ValueError("No eligible facilities")
    fcoords = np.deg2rad(facilities[["latitude", "longitude"]].to_numpy(float))
    ocoords = np.deg2rad(origin_latlon.astype(float))
    angular, index = BallTree(fcoords, metric="haversine").query(ocoords, k=1)
    selected = facilities.iloc[index[:, 0]].reset_index(drop=True)
    _, _, meters = GEOD.inv(origin_latlon[:, 1], origin_latlon[:, 0],
                            selected.longitude.to_numpy(float), selected.latitude.to_numpy(float))
    return selected, np.asarray(meters) / 1609.344

origin = king[["INTPTLAT", "INTPTLON"]].astype(float).to_numpy()
selected, miles = nearest(origin, open_h)
acute = open_h.loc[open_h.type.astype(str).str.upper().eq("GENERAL ACUTE CARE")]
selected_acute, acute_miles = nearest(origin, acute)

res = pd.DataFrame({
    "GEOID": king.GEOID.to_numpy(),
    "tract_name": king.NAMELSAD.to_numpy(),
    "tract_internal_point_lat": origin[:, 0],
    "tract_internal_point_lon": origin[:, 1],
    "population_est": king.total_population_est.to_numpy(),
    "nearest_open_hospital_id": selected.hospital_id.to_numpy(),
    "nearest_open_hospital_county": selected.county.to_numpy(),
    "nearest_open_hospital_county_fips": selected.county_fips_norm.to_numpy(),
    "nearest_open_hospital_type": selected.type.to_numpy(),
    "nearest_open_straightline_miles": miles,
    "nearest_general_acute_hospital_id": selected_acute.hospital_id.to_numpy(),
    "nearest_general_acute_county": selected_acute.county.to_numpy(),
    "nearest_general_acute_straightline_miles": acute_miles,
})
for t in (5, 10, 15, 20):
    res[f"all_types_over_{t}mi"] = res.nearest_open_straightline_miles.gt(t)
    res[f"acute_over_{t}mi"] = res.nearest_general_acute_straightline_miles.gt(t)
# County inventory fields are repeated to make each tract row interpretable.
res["county_recorded_total_hospitals"] = len(county_records)
res["county_recorded_open_hospitals_all_types"] = len(county_open)
res["county_recorded_closed_hospitals"] = len(county_closed)
res["county_recorded_open_general_acute"] = len(county_open_acute)
res["distance_method"] = "WGS84 ellipsoidal straight-line from Census tract internal point"
res.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

# Validation: inventory and tract/ACS joins; all 495 tract rows; monotonic flags.
assert len(res) == 495 and res.GEOID.is_unique
assert len(county_open) == 29 and len(county_open_acute) == 16
assert res.population_est.sum() == 2_287_171
assert res.all_types_over_5mi.sum() >= res.all_types_over_10mi.sum() >= res.all_types_over_15mi.sum() >= res.all_types_over_20mi.sum()
print(f"tracts={len(res)} population={res.population_est.sum():.0f}; county open all-types={len(county_open)}; acute={len(county_open_acute)}")
print("all-types distance miles:", res.nearest_open_straightline_miles.describe(percentiles=[.5,.75,.9,.95,.99]).round(3).to_dict())
for threshold in (5, 10, 15, 20):
    m = res[f"all_types_over_{threshold}mi"]
    pm = res.loc[m, "population_est"].sum()
    print(f">{threshold} mi all types: tracts={int(m.sum())} ({m.mean():.1%}), pop={pm:.0f} ({pm/res.population_est.sum():.1%})")
print("acute distance miles:", res.nearest_general_acute_straightline_miles.describe(percentiles=[.5,.75,.9,.95,.99]).round(3).to_dict())
for threshold in (10, 20):
    m = res[f"acute_over_{threshold}mi"]
    pm = res.loc[m, "population_est"].sum()
    print(f">{threshold} mi acute: tracts={int(m.sum())} ({m.mean():.1%}), pop={pm:.0f} ({pm/res.population_est.sum():.1%})")
print("furthest tracts:")
print(res.nlargest(5, "nearest_open_straightline_miles")[["GEOID","population_est","nearest_open_straightline_miles","nearest_open_hospital_id","nearest_open_hospital_type"]].to_string(index=False))
'''
(W/'analysis.py').write_text(script)
print(W/'analysis.py',len(script))