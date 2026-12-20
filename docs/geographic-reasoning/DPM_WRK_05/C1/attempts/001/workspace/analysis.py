#!/usr/bin/env python3
"""Build Washington county road-length/population inventory from supplied files.

Requires GeoPandas, pandas, Fiona and Shapely. Reads only AGENT_DATA_DIR and
writes county_roads.csv / county_roads.gpkg to AGENT_WORKSPACE.
"""
from __future__ import annotations
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd
from pyproj import Geod

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTIES = DATA / "counties.geojson"
POPULATION = DATA / "county_population.csv"
ROADS = DATA / "roads_wa.gpkg"
LENGTH_CRS = "EPSG:5070"  # county-overlap QA only
GEOD = Geod(ellps="WGS84")  # ellipsoidal lengths in metres

def geodesic_km(geometries):
    """Sum ellipsoidal lengths of clipped line geometries, ignoring empty parts."""
    return sum(GEOD.geometry_length(geom) for geom in geometries
               if geom is not None and not geom.is_empty) / 1000.0

# County polygons and population are matched by five-character Census GEOID.
c = gpd.read_file(COUNTIES)
required_c = {"GEOID", "STATEFP", "NAME", "geometry"}
if not required_c.issubset(c.columns):
    raise ValueError(f"County file missing {required_c - set(c.columns)}")
c = c.loc[c["STATEFP"].astype(str).str.zfill(2).eq("53")].copy()
c["GEOID"] = c["GEOID"].astype(str).str.zfill(5)
if c["GEOID"].duplicated().any() or len(c) != 39:
    raise ValueError("Expected 39 unique Washington county GEOIDs")
if c.geometry.isna().any() or c.geometry.is_empty.any() or not c.geometry.is_valid.all():
    raise ValueError("Missing, empty, or invalid Washington county geometry")

p = pd.read_csv(POPULATION, dtype={"GEOID": str, "state_fips": str, "county_fips": str})
p["GEOID"] = p["GEOID"].str.zfill(5)
p = p.loc[p["state_fips"].str.zfill(2).eq("53")].copy()
if p["GEOID"].duplicated().any() or p["population_2024"].isna().any():
    raise ValueError("Duplicate GEOID or missing 2024 population")
if set(p.GEOID) != set(c.GEOID):
    raise ValueError("County/population GEOID sets do not match")

# The input is a WA-wide layer but retains its state_code attribute. Do not
# use its county_geoid to allocate whole lines: all features are clipped by
# actual county polygon, so cross-boundary segments are apportioned by length.
r = gpd.read_file(ROADS, layer="roads", where="state_code = 'WA'", engine="fiona")
if r.crs is None or r.geometry.isna().any() or r.geometry.is_empty.any():
    raise ValueError("Road layer has missing CRS or null/empty geometry")
if not r.geom_type.eq("LineString").all():
    raise ValueError("Expected a line-only input roads layer")

c = c.to_crs("EPSG:4326").reset_index(drop=True)
r = r.to_crs("EPSG:4326").reset_index(drop=True)
road_sindex = r.sindex
lengths = []
for _, county in c.iterrows():
    # Spatial index narrows candidates; exact intersection allocates only the
    # portion within this county. Shared boundaries are governed by polygon
    # intersection semantics (see decision note and reconciliation test).
    candidates = list(road_sindex.intersection(county.geometry.bounds))
    clipped = r.geometry.iloc[candidates].intersection(county.geometry)
    km = geodesic_km(clipped)
    lengths.append(km)

metrics = pd.DataFrame({"GEOID": c["GEOID"].values, "road_length_km": lengths})
out = c[["GEOID", "NAME", "geometry"]].merge(metrics, on="GEOID", validate="one_to_one")
out = out.merge(p[["GEOID", "population_2024"]], on="GEOID", validate="one_to_one")
out = out.rename(columns={"NAME": "county_name"})
out["road_km_per_1000_population"] = (
    out["road_length_km"] / out["population_2024"] * 1000.0
)
out = out[["GEOID", "county_name", "population_2024", "road_length_km",
            "road_km_per_1000_population", "geometry"]].sort_values("GEOID").reset_index(drop=True)

# Quality gates: compare county totals with source linework inside the union
# of WA county polygons; also ensure no overlap that would inflate totals.
union = c.geometry.union_all()
county_metric = c.to_crs(LENGTH_CRS)
county_overlap_m2 = 0.0
sidx = county_metric.sindex
for i, geom in enumerate(county_metric.geometry):
    for j in sidx.intersection(geom.bounds):
        if j > i:
            county_overlap_m2 = max(county_overlap_m2, float(geom.intersection(county_metric.geometry.iloc[j]).area))
covered_km = geodesic_km(r.geometry.intersection(union))
county_sum_km = float(out.road_length_km.sum())
reconciliation_m = abs(county_sum_km - covered_km) * 1000.0
if county_overlap_m2 > 1.0:
    raise ValueError(f"County polygons overlap by {county_overlap_m2:.3f} m2")
if reconciliation_m > 0.01:
    raise ValueError(f"County road lengths fail reconciliation by {reconciliation_m:.4f} m")
if out.population_2024.isna().any() or (out.population_2024 <= 0).any():
    raise ValueError("Missing/non-positive population")

# Stable outputs; GPKG county geometry is retained in EPSG:4326; length uses WGS84 ellipsoidal metres.
out.drop(columns="geometry").to_csv(OUT / "county_roads.csv", index=False, float_format="%.6f")
out.to_file(OUT / "county_roads.gpkg", layer="county_roads", driver="GPKG", index=False)
print(f"Wrote {len(out)} counties; total road length {county_sum_km:.3f} km; "
      f"county-union length {covered_km:.3f} km; difference {reconciliation_m:.6f} m")
