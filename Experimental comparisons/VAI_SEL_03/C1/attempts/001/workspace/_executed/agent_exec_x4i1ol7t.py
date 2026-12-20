import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare tract centroids and interior representative points with open hospitals.

Reads tracts_az.gpkg and hospitals.csv from AGENT_DATA_DIR; writes
tract_location_check.csv and decision_note.md to AGENT_WORKSPACE.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from pyproj import Geod

DATA_DIR = Path(os.environ.get("AGENT_DATA_DIR", "input"))
OUT_DIR = Path(os.environ.get("AGENT_WORKSPACE", "."))
TRACT_FILE = DATA_DIR / "tracts_az.gpkg"
HOSPITAL_FILE = DATA_DIR / "hospitals.csv"
TRACT_CRS = "EPSG:4326"
WORK_CRS = "EPSG:26912"  # NAD83 / UTM zone 12N, suitable for Maricopa County
COUNTY_GEOID = "04013"


def main():
    tracts = gpd.read_file(TRACT_FILE, layer="tracts")
    if tracts.crs is None:
        raise ValueError("Tract layer has no CRS.")
    tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
    maricopa = tracts.loc[
        tracts["STATEFP"].astype(str).str.zfill(2).eq("04")
        & tracts["COUNTYFP"].astype(str).str.zfill(3).eq("013")
    ].copy()
    if maricopa.empty:
        raise ValueError("No Maricopa County tracts found.")
    if maricopa.geometry.isna().any() or maricopa.geometry.is_empty.any():
        raise ValueError("Maricopa tracts include missing/empty geometries.")
    if (~maricopa.geometry.is_valid).any():
        raise ValueError("Maricopa tracts include invalid geometries; inspect before analysis.")
    if not maricopa.geom_type.isin(["Polygon", "MultiPolygon"]).all():
        raise ValueError("Unexpected non-polygon tract geometry.")

    # All area and point computations occur in the local projected CRS.
    work = maricopa.to_crs(WORK_CRS)
    work["centroid"] = work.geometry.centroid
    work["interior_point"] = work.geometry.representative_point()

    hospitals = pd.read_csv(HOSPITAL_FILE)
    required = {"hospital_id", "name", "county", "status", "latitude", "longitude"}
    missing = required.difference(hospitals.columns)
    if missing:
        raise ValueError(f"Hospital file missing required fields: {sorted(missing)}")
    hospitals["status"] = hospitals["status"].astype("string").str.strip().str.upper()
    hospitals["latitude"] = pd.to_numeric(hospitals["latitude"], errors="coerce")
    hospitals["longitude"] = pd.to_numeric(hospitals["longitude"], errors="coerce")
    open_hospitals = hospitals.loc[
        hospitals["status"].eq("OPEN")
        & hospitals["latitude"].between(-90, 90)
        & hospitals["longitude"].between(-180, 180)
    ].copy().reset_index(drop=True)
    if open_hospitals.empty:
        raise ValueError("No valid hospital rows with status OPEN.")

    # Return WGS84 coordinates for points. Distances use ellipsoidal geodesics,
    # so hospital records outside the local projection do not distort results.
    cent_wgs = gpd.GeoSeries(work["centroid"], crs=WORK_CRS).to_crs(TRACT_CRS)
    rep_wgs = gpd.GeoSeries(work["interior_point"], crs=WORK_CRS).to_crs(TRACT_CRS)
    geod = Geod(ellps="WGS84")
    hosp_lon = open_hospitals["longitude"].to_numpy(dtype=float)
    hosp_lat = open_hospitals["latitude"].to_numpy(dtype=float)

    def nearest(point):
        # Geod.inv is vectorized over candidate hospitals. Distances are metres.
        _, _, metres = geod.inv(
            np.full(len(hosp_lon), point.x), np.full(len(hosp_lat), point.y),
            hosp_lon, hosp_lat,
        )
        i = int(np.argmin(metres))
        row = open_hospitals.iloc[i]
        return row, float(metres[i]) / 1000.0

    rows = []
    for pos, (_, tract) in enumerate(work.iterrows()):
        geom = tract.geometry
        c_proj, r_proj = tract["centroid"], tract["interior_point"]
        c_hosp, c_km = nearest(cent_wgs.iloc[pos])
        r_hosp, r_km = nearest(rep_wgs.iloc[pos])
        rows.append({
            "GEOID": tract["GEOID"],
            "NAMELSAD": tract.get("NAMELSAD", ""),
            "centroid_inside": bool(geom.covers(c_proj)),
            "representative_inside": bool(geom.covers(r_proj)),
            "centroid_latitude": cent_wgs.iloc[pos].y,
            "centroid_longitude": cent_wgs.iloc[pos].x,
            "representative_latitude": rep_wgs.iloc[pos].y,
            "representative_longitude": rep_wgs.iloc[pos].x,
            "centroid_nearest_open_hospital_id": c_hosp["hospital_id"],
            "centroid_nearest_open_hospital_name": c_hosp["name"],
            "centroid_nearest_open_hospital_county": c_hosp["county"],
            "centroid_nearest_open_hospital_distance_km": c_km,
            "representative_nearest_open_hospital_id": r_hosp["hospital_id"],
            "representative_nearest_open_hospital_name": r_hosp["name"],
            "representative_nearest_open_hospital_county": r_hosp["county"],
            "representative_nearest_open_hospital_distance_km": r_km,
            "distance_difference_km_rep_minus_centroid": r_km - c_km,
            "nearest_hospital_changed": bool(str(c_hosp["hospital_id"]) != str(r_hosp["hospital_id"])),
        })

    result = pd.DataFrame(rows).sort_values("GEOID").reset_index(drop=True)
    csv_path = OUT_DIR / "tract_location_check.csv"
    result.to_csv(csv_path, index=False, float_format="%.8f")

    n = len(result)
    c_inside = int(result["centroid_inside"].sum())
    r_inside = int(result["representative_inside"].sum())
    changed = int(result["nearest_hospital_changed"].sum())
    delta = result["distance_difference_km_rep_minus_centroid"]
    abs_delta = delta.abs()
    note = f'''# Tract location comparison: Maricopa County, Arizona

## Method

Analyzed {n:,} tracts (GEOID county prefix {COUNTY_GEOID}) from `tracts_az.gpkg`. Computed geometric area centroids and Shapely interior representative points after projecting tract polygons to {WORK_CRS} (NAD83 / UTM zone 12N). Each point's containment was checked against its own projected tract with `covers`. For each point, selected the closest row marked `OPEN` in the supplied `hospitals.csv` (all counties; {len(open_hospitals):,} valid open records), using WGS84 ellipsoidal straight-line distance. Distances are kilometres, not road/network travel distances. Hospital records remain as supplied; no external validation was performed.

## Findings

- Centroids lie within their tract for **{c_inside:,}/{n:,} ({100*c_inside/n:.1f}%)**; representative points lie within **{r_inside:,}/{n:,} ({100*r_inside/n:.1f}%)**.
- The nearest recorded hospital differs between the two point methods in **{changed:,}/{n:,} ({100*changed/n:.1f}%)** tracts.
- Representative-point nearest-hospital distance minus centroid distance: median **{delta.median():+.3f} km**, mean **{delta.mean():+.3f} km**; median absolute difference **{abs_delta.median():.3f} km**, maximum absolute difference **{abs_delta.max():.3f} km**.

## Decision

Use the interior representative point when the location must be inside its tract (as verified here). Use the centroid when the area-weighted geometric center is the intended measure, while retaining an explicit outside-tract flag; it is not a safe default for an in-polygon marker. Distance differences are point-to-record straight-line comparisons and should not be interpreted as changes in access by road or as evidence of hospital service availability.
'''
    note_path = OUT_DIR / "decision_note.md"
    note_path.write_text(note, encoding="utf-8")
    print(f"tracts={n}; open hospitals={len(open_hospitals)}; centroid inside={c_inside}; representative inside={r_inside}; nearest changed={changed}")
    print(f"median delta km={delta.median():.6f}; mean delta km={delta.mean():.6f}; max abs km={abs_delta.max():.6f}")
    print(csv_path)
    print(note_path)

if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('saved',len(script))