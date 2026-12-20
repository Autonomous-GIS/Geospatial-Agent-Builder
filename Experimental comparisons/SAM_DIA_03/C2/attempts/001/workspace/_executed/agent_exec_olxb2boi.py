import os, json, textwrap
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); w.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Compare nearest recorded OPEN hospitals from Centre County tracts.

Inputs are read-only under AGENT_DATA_DIR. Output results.csv is written to
AGENT_WORKSPACE. Distances are WGS84 geodesic point-to-point distances in km,
not route distance or travel time.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod
from shapely.geometry import Point

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)

h = pd.read_csv(DATA / "hospitals.csv", dtype={"state": "string", "status": "string"})
tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
counties = gpd.read_file(DATA / "counties.geojson")

# Confirm the coordinate reference and required data; do not guess/assign a CRS.
assert tracts.crs is not None and counties.crs is not None
assert tracts.crs.to_epsg() == 4326 and counties.crs.to_epsg() == 4326
required_h = {"hospital_id", "state", "county_fips", "latitude", "longitude", "status", "type", "county"}
required_t = {"STATEFP", "COUNTYFP", "GEOID", "INTPTLAT", "INTPTLON", "geometry"}
assert required_h.issubset(h.columns) and required_t.issubset(tracts.columns)

# Centre County, Pennsylvania = state/county FIPS 42/027.
t = tracts[(tracts["STATEFP"].astype(str).str.zfill(2) == "42") &
           (tracts["COUNTYFP"].astype(str).str.zfill(3) == "027")].copy()
assert len(t) > 0 and t["GEOID"].is_unique

# Destination populations: every record marked OPEN in PA, with no hospital-type
# filter. County subset is recorded Centre FIPS, and is checked against geometry.
h["state_norm"] = h["state"].astype("string").str.strip().str.upper()
h["status_norm"] = h["status"].astype("string").str.strip().str.upper()
h["county_fips_norm"] = pd.to_numeric(h["county_fips"], errors="coerce").astype("Int64").astype("string").str.zfill(5)
h["latitude"] = pd.to_numeric(h["latitude"], errors="coerce")
h["longitude"] = pd.to_numeric(h["longitude"], errors="coerce")
pa = h[(h.state_norm == "PA") & (h.status_norm == "OPEN")].copy()
pa = pa[np.isfinite(pa.latitude) & np.isfinite(pa.longitude) &
        pa.latitude.between(-90, 90) & pa.longitude.between(-180, 180)].copy()
assert pa.hospital_id.notna().all() and pa.hospital_id.is_unique
county_rows = counties[counties["GEOID"].astype(str) == "42027"]
assert len(county_rows) == 1
county_geom = county_rows.geometry.iloc[0]
# Audit the recorded county label against the actual county boundary; retain only
# records whose FIPS says Centre and whose point is covered by the boundary.
fips_centre = pa[pa.county_fips_norm == "42027"].copy()
fips_centre["inside_centre_geometry"] = [
    county_geom.covers(Point(x, y)) for x, y in zip(fips_centre.longitude, fips_centre.latitude)
]
assert fips_centre.inside_centre_geometry.all(), "Centre FIPS hospital outside county geometry"
inside = fips_centre.copy()
assert len(inside) > 0 and len(pa) >= len(inside)

# Census internal-point coordinates are the tract origins (one per tract; not
# population-weighted). WGS84 inverse geodesics preserve metric units globally.
t["origin_lat"] = pd.to_numeric(t["INTPTLAT"], errors="coerce")
t["origin_lon"] = pd.to_numeric(t["INTPTLON"], errors="coerce")
assert t.origin_lat.notna().all() and t.origin_lon.notna().all()
assert t.origin_lat.between(-90, 90).all() and t.origin_lon.between(-180, 180).all()

def nearest_matrix(origins, destinations):
    """Return WGS84 ellipsoidal distances (km), shape origins x destinations."""
    geod = Geod(ellps="WGS84")
    out = np.empty((len(origins), len(destinations)), dtype=float)
    dx = destinations.longitude.to_numpy(dtype=float)
    dy = destinations.latitude.to_numpy(dtype=float)
    for i, row in enumerate(origins.itertuples()):
        _, _, metres = geod.inv(np.full(len(destinations), row.origin_lon),
                                np.full(len(destinations), row.origin_lat), dx, dy)
        out[i, :] = np.asarray(metres) / 1000.0
    return out

D_county = nearest_matrix(t, inside)
D_pa = nearest_matrix(t, pa)
ci = D_county.argmin(axis=1)
pi = D_pa.argmin(axis=1)
rows = []
for i, (_, origin) in enumerate(t.iterrows()):
    c = inside.iloc[ci[i]]
    p = pa.iloc[pi[i]]
    cd = float(D_county[i, ci[i]])
    pdist = float(D_pa[i, pi[i]])
    rows.append({
        "GEOID": str(origin.GEOID),
        "tract_name": str(origin.get("NAMELSAD", origin.get("NAME", ""))),
        "origin_latitude": float(origin.origin_lat),
        "origin_longitude": float(origin.origin_lon),
        "origin_definition": "Census tract internal point (INTPTLAT/INTPTLON)",
        "county_nearest_hospital_id": str(c.hospital_id),
        "county_nearest_hospital_county": str(c.county),
        "county_nearest_hospital_type": str(c.type),
        "county_nearest_distance_km": cd,
        "pa_nearest_hospital_id": str(p.hospital_id),
        "pa_nearest_hospital_county": str(p.county),
        "pa_nearest_hospital_type": str(p.type),
        "pa_nearest_distance_km": pdist,
        "distance_reduction_including_pa_km": cd - pdist,
        "nearest_hospital_changed": str(c.hospital_id) != str(p.hospital_id),
        "distance_method": "WGS84 ellipsoidal straight-line; km",
    })
result = pd.DataFrame(rows).sort_values("GEOID")
assert len(result) == len(t) and result.GEOID.is_unique
assert (result.distance_reduction_including_pa_km >= -1e-9).all()
assert (result.county_nearest_distance_km >= 0).all() and (result.pa_nearest_distance_km >= 0).all()
# Independent direct recomputation for a selected origin/destination pair.
geod = Geod(ellps="WGS84")
r0 = result.iloc[0]
fac = inside[inside.hospital_id.astype(str) == r0.county_nearest_hospital_id].iloc[0]
_, _, check_m = geod.inv(r0.origin_longitude, r0.origin_latitude, fac.longitude, fac.latitude)
assert abs(check_m / 1000 - r0.county_nearest_distance_km) < 1e-9
result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")

print(f"Centre County tracts: {len(t)}")
print(f"PA OPEN records with valid coordinates: {len(pa)}; Centre FIPS and in-boundary: {len(inside)}")
print(f"County-only mean/median/max km: {result.county_nearest_distance_km.mean():.2f} / {result.county_nearest_distance_km.median():.2f} / {result.county_nearest_distance_km.max():.2f}")
print(f"All-PA mean/median/max km: {result.pa_nearest_distance_km.mean():.2f} / {result.pa_nearest_distance_km.median():.2f} / {result.pa_nearest_distance_km.max():.2f}")
print(f"Different nearest facility: {int(result.nearest_hospital_changed.sum())}; reductions >0: {int((result.distance_reduction_including_pa_km > 1e-8).sum())}")
print("Outside-Centre statewide nearest county counts:")
print(result[result.pa_nearest_hospital_county != "Centre"].pa_nearest_hospital_county.value_counts().to_dict())
'''
(w/'analysis.py').write_text(script)
os.chmod(w/'analysis.py',0o644)
print(w/'analysis.py')