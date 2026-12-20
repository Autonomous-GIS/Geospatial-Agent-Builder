import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Compare Centre County tract hospital proximity classifications at 10 vs 5 km.
Inputs are read-only in AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
Distance is WGS84 ellipsoidal geodesic from Census tract internal point to hospital
coordinate, nearest among recorded PA hospitals with status OPEN; inclusive <=.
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

hosp = pd.read_csv(DATA / "hospitals.csv", dtype={"hospital_id": "string"})
acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": "string", "state": "string", "county": "string"})
tracts = gpd.read_file(DATA / "tracts_pa.gpkg")

# Stable Census GEOID join; retain the supplied Centre County tract universe.
for frame in (acs, tracts):
    frame["GEOID"] = frame["GEOID"].astype("string").str.zfill(11)
centre_geo = tracts.loc[(tracts["STATEFP"] == "42") & (tracts["COUNTYFP"] == "027")].copy()
centre_acs = acs.loc[(acs["state"].str.zfill(2) == "42") & (acs["county"].str.zfill(3) == "027")].copy()
assert len(centre_geo) == len(centre_acs) and centre_geo.GEOID.is_unique and centre_acs.GEOID.is_unique
assert set(centre_geo.GEOID) == set(centre_acs.GEOID)
assert str(tracts.crs).upper() == "EPSG:4326"

# The supplied Census internal-point coordinates are representative points, not population centroids.
centre_geo["point_lat"] = pd.to_numeric(centre_geo["INTPTLAT"], errors="raise")
centre_geo["point_lon"] = pd.to_numeric(centre_geo["INTPTLON"], errors="raise")
open_pa = hosp.loc[hosp["state"].eq("PA") & hosp["status"].astype("string").str.upper().eq("OPEN")].copy()
open_pa["latitude"] = pd.to_numeric(open_pa["latitude"], errors="raise")
open_pa["longitude"] = pd.to_numeric(open_pa["longitude"], errors="raise")
assert open_pa.hospital_id.notna().all() and open_pa.hospital_id.is_unique
assert len(open_pa) > 0 and open_pa[["latitude", "longitude"]].notna().all().all()
assert open_pa.latitude.between(-90, 90).all() and open_pa.longitude.between(-180, 180).all()
assert len(centre_geo) > 0 and centre_acs.total_population_est.notna().all()
assert (centre_acs.total_population_est >= 0).all()

# WGS84 inverse geodesic, not planar degrees or network travel distance.
geod = Geod(ellps="WGS84")
lat = centre_geo.point_lat.to_numpy(dtype=float)
lon = centre_geo.point_lon.to_numpy(dtype=float)
hlat = open_pa.latitude.to_numpy(dtype=float)
hlon = open_pa.longitude.to_numpy(dtype=float)
_, _, meters = geod.inv(lon[:, None], lat[:, None], hlon[None, :], hlat[None, :])
nearest_ix = np.argmin(meters, axis=1)
nearest_m = meters[np.arange(len(centre_geo)), nearest_ix]
nearest_h = open_pa.iloc[nearest_ix].reset_index(drop=True)

result = pd.DataFrame({
    "GEOID": centre_geo.GEOID.to_numpy(),
    "tract_name": centre_geo.NAMELSAD.to_numpy(),
    "population_est": centre_acs.set_index("GEOID").loc[centre_geo.GEOID, "total_population_est"].to_numpy(dtype=float),
    "nearest_open_pa_hospital_id": nearest_h.hospital_id.astype(str).to_numpy(),
    "nearest_open_pa_hospital_name": nearest_h.name.astype(str).to_numpy(),
    "nearest_distance_km": nearest_m / 1000.0,
})
# Threshold membership is inclusive (distance <= threshold); do not round before classifying.
result["within_10km"] = result.nearest_distance_km <= 10.0
result["within_5km"] = result.nearest_distance_km <= 5.0
result["class_10km"] = np.where(result.within_10km, "within_threshold", "outside_threshold")
result["class_5km"] = np.where(result.within_5km, "within_threshold", "outside_threshold")
result["classification_change"] = np.where(result.within_10km & ~result.within_5km, "lost_with_5km", "unchanged")
result["population_reclassified"] = np.where(result.classification_change.eq("lost_with_5km"), result.population_est, 0.0)
result["distance_to_nearest_km_rounded"] = result.nearest_distance_km.round(3)
result = result.drop(columns="nearest_distance_km").rename(columns={"distance_to_nearest_km_rounded": "nearest_distance_km"})
result = result.sort_values("GEOID").reset_index(drop=True)

# Validation: all tract IDs retained exactly once; no gains possible under nested thresholds.
assert len(result) == len(centre_geo) and result.GEOID.is_unique
assert (result.within_5km <= result.within_10km).all()
assert (result.population_reclassified >= 0).all()
assert np.isclose(result.population_reclassified.sum(), result.loc[result.classification_change.eq("lost_with_5km"), "population_est"].sum())
# Hand-check nearest distance for first GEOID via an independent scalar geodesic call.
check = result.iloc[0]
pt = centre_geo.set_index("GEOID").loc[check.GEOID]
raw = []
for _, hh in open_pa.iterrows():
    raw.append(geod.inv(float(pt.point_lon), float(pt.point_lat), float(hh.longitude), float(hh.latitude))[2])
assert abs(min(raw) / 1000.0 - float(check.nearest_distance_km)) < 0.00051

result.to_csv(OUT / "threshold_check.csv", index=False)
print(f"centre_tracts={len(result)} open_pa_hospitals={len(open_pa)}")
print(f"population={result.population_est.sum():.0f}")
for km, col in ((10, "within_10km"), (5, "within_5km")):
    selected = result[col]
    print(f"within_{km}km_tracts={int(selected.sum())} population={result.loc[selected, 'population_est'].sum():.0f}")
lost = result.classification_change.eq("lost_with_5km")
print(f"lost_tracts={int(lost.sum())} affected_population={result.loc[lost, 'population_est'].sum():.0f}")
print(f"min_distance_km={result.nearest_distance_km.min():.3f} max_distance_km={result.nearest_distance_km.max():.3f}")
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py')