import os, textwrap, pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
script='''#!/usr/bin/env python3
"""Count OPEN hospital records within 5 km and 10 km of Pinal County tract points.

Inputs: tracts_az.gpkg and hospitals.csv in AGENT_DATA_DIR (or ../input).
Outputs: results.csv and decision_note.md beside this script (AGENT_WORKSPACE).
Distances are WGS84 ellipsoidal geodesic distances from Census tract internal
points (INTPTLAT/INTPTLON) to each hospital coordinate; radius is inclusive.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd
from pyproj import Geod

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get("AGENT_DATA_DIR", HERE.parent / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", HERE))
OUT.mkdir(parents=True, exist_ok=True)

tracts = gpd.read_file(DATA / "tracts_az.gpkg")
hospitals = pd.read_csv(DATA / "hospitals.csv")
# GEOID FIPS: Arizona = 04; Pinal County = 021.
pinal = tracts.loc[
    tracts["STATEFP"].astype(str).str.zfill(2).eq("04")
    & tracts["COUNTYFP"].astype(str).str.zfill(3).eq("021")
].copy()
if pinal.empty:
    raise ValueError("No Arizona (04), Pinal County (021) tracts found")
pinal = pinal.sort_values("GEOID").reset_index(drop=True)

status = hospitals["status"].astype("string").str.strip().str.upper()
open_hospitals = hospitals.loc[status.eq("OPEN")].copy()
# Count records, not unique facility names; require usable coordinates.
open_hospitals["latitude"] = pd.to_numeric(open_hospitals["latitude"], errors="coerce")
open_hospitals["longitude"] = pd.to_numeric(open_hospitals["longitude"], errors="coerce")
open_hospitals = open_hospitals.dropna(subset=["latitude", "longitude"])
if open_hospitals.empty:
    raise ValueError("No OPEN hospital records with usable coordinates")

lat = pd.to_numeric(pinal["INTPTLAT"].astype(str).str.replace("+", "", regex=False), errors="raise").to_numpy()
lon = pd.to_numeric(pinal["INTPTLON"], errors="raise").to_numpy()
hlat = open_hospitals["latitude"].to_numpy()
hlon = open_hospitals["longitude"].to_numpy()
geod = Geod(ellps="WGS84")
counts5, counts10 = [], []
for tract_lon, tract_lat in zip(lon, lat):
    _, _, meters = geod.inv(
        [tract_lon] * len(open_hospitals), [tract_lat] * len(open_hospitals), hlon, hlat
    )
    counts5.append(int((meters <= 5000).sum()))
    counts10.append(int((meters <= 10000).sum()))

result = pd.DataFrame({
    "GEOID": pinal["GEOID"].astype(str).to_numpy(),
    "tract_name": pinal["NAMELSAD"].astype(str).to_numpy(),
    "open_hospitals_within_5km": counts5,
    "open_hospitals_within_10km": counts10,
})
result["change_5km_to_10km"] = result["open_hospitals_within_10km"] - result["open_hospitals_within_5km"]
result["zero_to_positive"] = (
    result["open_hospitals_within_5km"].eq(0)
    & result["open_hospitals_within_10km"].gt(0)
)
result.to_csv(OUT / "results.csv", index=False)

n = len(result)
covered5 = int(result["open_hospitals_within_5km"].gt(0).sum())
covered10 = int(result["open_hospitals_within_10km"].gt(0).sum())
new_positive = int(result["zero_to_positive"].sum())
added = covered10 - covered5
note = f"""# Pinal County hospital proximity comparison

## Result

Across **{n}** Arizona Census tracts in Pinal County, {covered5} have at least one recorded OPEN hospital within 5 km, compared with {covered10} within 10 km. Widening the radius therefore makes **{added} additional tracts** positive; **{new_positive}** of those change specifically from zero hospitals at 5 km to at least one at 10 km. At the 10 km threshold, {int(result['open_hospitals_within_10km'].eq(0).sum())} tracts remain at zero.

## Method

Tract locations are the Census internal-point coordinates (`INTPTLAT`/`INTPTLON`) supplied with the tract polygons, not polygon centroids. Distances are WGS84 ellipsoidal geodesic distances to hospital latitude/longitude; a hospital exactly at the threshold is included. All rows in the supplied hospital file whose status, after trimming and case normalization, is `OPEN` are considered. Each record counts once; records lacking coordinates are excluded. Results include all Pinal County tracts and identify 0-to-positive changes with `zero_to_positive` in `results.csv`.

Counts describe proximity to records in the supplied file, not road travel distance or a measure of service capacity. The 10 km set is cumulative (it includes hospitals already within 5 km).
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote {OUT / 'results.csv'} ({n} tracts); {covered5} / {covered10} covered; {new_positive} zero-to-positive")
'''
(ws/'analysis.py').write_text(script)
os.chmod(ws/'analysis.py',0o755)
