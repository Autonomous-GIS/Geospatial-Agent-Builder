import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare tract centroids and interior representative points with nearby open hospitals.

Reads AGENT_DATA_DIR/tracts_az.gpkg and hospitals.csv (read-only); writes the
requested CSV and decision note to AGENT_WORKSPACE. Distances are ellipsoidal
geodesic kilometers. Geometric centroids are calculated after projection to
NAD83 / UTM zone 12N (EPSG:26912), then points are transformed back to WGS84.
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

tracts = gpd.read_file(DATA / "tracts_az.gpkg")
tracts = tracts.loc[(tracts["STATEFP"].astype(str).str.zfill(2) == "04") &
                    (tracts["COUNTYFP"].astype(str).str.zfill(3) == "013")].copy()
if tracts.empty:
    raise RuntimeError("No Maricopa County, Arizona tracts found")
if tracts.crs is None:
    raise RuntimeError("Tract layer has no CRS")
# Work in a local metric CRS for geometric operations.
metric = tracts.to_crs("EPSG:26912")
centroids_m = metric.geometry.centroid
representatives_m = metric.geometry.representative_point()
centroids = gpd.GeoSeries(centroids_m, crs=metric.crs).to_crs("EPSG:4326")
representatives = gpd.GeoSeries(representatives_m, crs=metric.crs).to_crs("EPSG:4326")

hospitals = pd.read_csv(DATA / "hospitals.csv")
hospitals = hospitals.loc[(hospitals["state"].astype(str).str.upper() == "AZ") &
                          (hospitals["status"].astype(str).str.upper() == "OPEN")].copy()
hospitals["latitude"] = pd.to_numeric(hospitals["latitude"], errors="coerce")
hospitals["longitude"] = pd.to_numeric(hospitals["longitude"], errors="coerce")
hospitals = hospitals.dropna(subset=["latitude", "longitude"]).reset_index(drop=True)
if hospitals.empty:
    raise RuntimeError("No Arizona OPEN hospital records with valid coordinates")

geod = Geod(ellps="WGS84")
hlon = hospitals["longitude"].to_numpy(dtype=float)
hlat = hospitals["latitude"].to_numpy(dtype=float)
def nearest(lon, lat):
    # Vectorized ellipsoidal inverse-geodesic distances from one point to all hospitals.
    _, _, meters = geod.inv(np.full(len(hlon), lon), np.full(len(hlat), lat), hlon, hlat)
    i = int(np.argmin(meters))
    return hospitals.iloc[i], float(meters[i]) / 1000.0

def inside(pt, geom):
    # True means strictly in the polygon interior (boundary points count as false).
    return bool(geom.contains(pt))

rows = []
for ix, (_, tr) in enumerate(tracts.iterrows()):
    c = centroids.iloc[ix]
    r = representatives.iloc[ix]
    ch, cd = nearest(c.x, c.y)
    rh, rd = nearest(r.x, r.y)
    _, _, move_m = geod.inv(c.x, c.y, r.x, r.y)
    rows.append({
        "GEOID": tr["GEOID"], "NAME": tr["NAMELSAD"],
        "centroid_lon": c.x, "centroid_lat": c.y,
        "centroid_inside_tract": inside(centroids_m.iloc[ix], metric.geometry.iloc[ix]),
        "centroid_nearest_hospital_id": ch["hospital_id"],
        "centroid_nearest_hospital_name": ch["name"],
        "centroid_nearest_distance_km": cd,
        "representative_lon": r.x, "representative_lat": r.y,
        "representative_inside_tract": inside(representatives_m.iloc[ix], metric.geometry.iloc[ix]),
        "representative_nearest_hospital_id": rh["hospital_id"],
        "representative_nearest_hospital_name": rh["name"],
        "representative_nearest_distance_km": rd,
        "distance_change_rep_minus_centroid_km": rd - cd,
        "absolute_distance_change_km": abs(rd - cd),
        "nearest_hospital_changed": bool(str(ch["hospital_id"]) != str(rh["hospital_id"])),
        "centroid_to_representative_km": float(move_m) / 1000.0,
    })

result = pd.DataFrame(rows).sort_values("GEOID").reset_index(drop=True)
# Round presentation values without changing the computed summary metrics.
coord_cols = ["centroid_lon", "centroid_lat", "representative_lon", "representative_lat"]
km_cols = [c for c in result.columns if c.endswith("_km")]
result[coord_cols] = result[coord_cols].round(6)
result[km_cols] = result[km_cols].round(3)
csv_path = OUT / "tract_location_check.csv"
result.to_csv(csv_path, index=False)

# Summary statistics use unrounded full-precision values for distance deltas.
abs_delta = np.array([r["absolute_distance_change_km"] for r in rows], dtype=float)
delta = np.array([r["distance_change_rep_minus_centroid_km"] for r in rows], dtype=float)
switches = sum(r["nearest_hospital_changed"] for r in rows)
centroid_out = sum(not r["centroid_inside_tract"] for r in rows)
rep_out = sum(not r["representative_inside_tract"] for r in rows)
max_ix = int(np.argmax(abs_delta))
max_row = rows[max_ix]
n = len(rows)
mean_abs = float(abs_delta.mean())
median_abs = float(np.median(abs_delta))
mean_delta = float(delta.mean())
less = int((delta < -1e-9).sum())
more = int((delta > 1e-9).sum())
equal = n - less - more
note = f"""# Decision note: tract point choice and hospital proximity

**Scope and method.** Compared {n:,} Maricopa County, Arizona tracts (GEOID county prefix 04013) with {len(hospitals):,} Arizona hospital records marked OPEN and having coordinates. The hospital search is statewide within the supplied file, not restricted to Maricopa County. Tract geometric centroids were computed in NAD83 / UTM zone 12N (EPSG:26912); interior representative points were calculated on the same projected geometries. Coordinates are reported in WGS84. Point-in-tract checks use strict polygon containment. Nearest distances are straight-line WGS84 ellipsoidal geodesic distances, not driving distances.

**Findings.** Centroids fell outside their tract in {centroid_out:,} of {n:,} cases; representative points were outside in {rep_out:,}. Nearest OPEN hospital identity differed between the two point choices for {switches:,} tracts ({switches/n:.1%}). Using representative point instead of centroid changed the nearest-hospital distance by a mean absolute {mean_abs:.3f} km (median {median_abs:.3f} km); signed changes were lower for {less:,}, higher for {more:,}, and effectively unchanged for {equal:,} tracts. Largest absolute difference was {abs_delta[max_ix]:.3f} km for tract {result.iloc[max_ix]['GEOID']}.

**Decision.** For a point intended to represent a location within each tract, use the representative point: it is an interior point by construction and avoids the outside-tract centroid cases. Retain the centroid only when the geometric center itself is specifically wanted. Hospital proximity is sensitive to the point choice for some tracts; use the supplied point-specific distances and interpret them as proximity estimates, not travel/access times. Results are limited to the records and OPEN status in the supplied hospital file.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {csv_path} ({len(result):,} rows), decision_note.md, and analysis.py")
print(f"centroid outside={centroid_out}; representative outside={rep_out}; changed hospital={switches}; mean/median abs delta={mean_abs:.3f}/{median_abs:.3f} km; max={abs_delta[max_ix]:.3f} km")
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('script bytes',len(script))