import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare mapped road length and density around recorded OPEN Centre County hospitals.

Run: python analysis.py
Requires geopandas, pandas, shapely, pyproj. Reads the supplied files from
AGENT_DATA_DIR and writes results.csv to AGENT_WORKSPACE (or this file's folder).
"""
from __future__ import annotations
import os
from pathlib import Path
import pandas as pd
import geopandas as gpd
from shapely import normalize
from shapely.geometry import Point
from pyproj import CRS

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
METRIC_CRS = "EPSG:26918"  # UTM zone 18N; metre units, appropriate for Centre County, PA
COUNTY_GEOID = "42027"
RADII_M = (500, 1000)

# Recorded OPEN facilities only. Coordinates in source are WGS84 lon/lat.
hospitals = pd.read_csv(DATA / "hospitals.csv", dtype={"county_fips": str})
hospitals = hospitals.loc[
    hospitals["state"].eq("PA")
    & hospitals["county"].eq("Centre")
    & hospitals["status"].eq("OPEN")
].copy()
if hospitals.empty:
    raise ValueError("No recorded OPEN Centre County hospitals found")
hospitals["geometry"] = [Point(xy) for xy in zip(hospitals.longitude, hospitals.latitude)]
hospitals = gpd.GeoDataFrame(hospitals, geometry="geometry", crs="EPSG:4326").to_crs(METRIC_CRS)

# County attribute filter limits roads to Centre County. Keep all mapped road
# classes (including records with blank RTTYP); don't infer class exclusions.
roads = gpd.read_file(DATA / "roads_pa.gpkg", layer="roads", where=f"county_geoid = '{COUNTY_GEOID}'")
if roads.crs is None or not CRS.from_user_input(roads.crs).is_geographic:
    raise ValueError("Expected the supplied road layer in a geographic CRS")
roads = roads.loc[
    roads.geometry.notna() & ~roads.geometry.is_empty & roads.geometry.geom_type.isin(["LineString", "MultiLineString"])
].copy().to_crs(METRIC_CRS)

# Collapse fully coincident line records (also recognizing reversed coordinate
# order) so duplicate mapped features do not inflate length. LINEARID is not
# used to count coincident geometry twice.
roads["_canonical_wkb"] = roads.geometry.map(lambda geom: normalize(geom).wkb)
roads = roads.drop_duplicates("_canonical_wkb", keep="first").drop(columns="_canonical_wkb")

# Confirm all buffers lie in the specified county; this permits using the full
# circular area as denominator and the county-filtered road coverage.
counties = gpd.read_file(DATA / "counties.geojson")
county = counties.loc[counties["GEOID"].astype(str).eq(COUNTY_GEOID)]
if len(county) != 1:
    raise ValueError("Expected exactly one Centre County polygon")
county_geom = county.to_crs(METRIC_CRS).geometry.iloc[0]

rows = []
for hospital in hospitals.itertuples():
    for radius in RADII_M:
        buffer = hospital.geometry.buffer(radius)
        if not county_geom.covers(buffer):
            raise ValueError(f"{hospital.hospital_id}: {radius} m buffer extends outside Centre County")
        # Intersection is essential: only line portions inside each buffer count.
        mask = roads.geometry.intersects(buffer)
        clipped_length_m = roads.loc[mask].geometry.intersection(buffer).length.sum()
        area_km2 = buffer.area / 1_000_000
        length_km = clipped_length_m / 1_000
        rows.append({
            "hospital_id": hospital.hospital_id,
            "hospital_type": hospital.type,
            "status_recorded": hospital.status,
            "radius_m": radius,
            "buffer_area_km2": area_km2,
            "road_length_km": length_km,
            "road_density_km_per_km2": length_km / area_km2,
        })

result = pd.DataFrame(rows)
for metric, rank_col in [
    ("road_length_km", "road_length_rank"),
    ("road_density_km_per_km2", "road_density_rank"),
]:
    result[rank_col] = result.groupby("radius_m")[metric].rank(method="min", ascending=False).astype(int)

# Changes are stated as the 1,000 m value/rank compared with 500 m.
for metric, outcol in [
    ("road_length_km", "road_length_change_pct_vs_500m"),
    ("road_density_km_per_km2", "road_density_change_pct_vs_500m"),
]:
    base = result.loc[result.radius_m.eq(500), ["hospital_id", metric]].set_index("hospital_id")[metric]
    result[outcol] = result.apply(
        lambda row: (row[metric] / base.loc[row.hospital_id] - 1) * 100 if row.radius_m == 1000 else float("nan"),
        axis=1,
    )
for rank_col, outcol in [
    ("road_length_rank", "road_length_rank_change_vs_500m"),
    ("road_density_rank", "road_density_rank_change_vs_500m"),
]:
    base = result.loc[result.radius_m.eq(500), ["hospital_id", rank_col]].set_index("hospital_id")[rank_col]
    result[outcol] = result.apply(
        lambda row: int(row[rank_col] - base.loc[row.hospital_id]) if row.radius_m == 1000 else pd.NA,
        axis=1,
    ).astype("Int64")

result = result[[
    "hospital_id", "hospital_type", "status_recorded", "radius_m", "buffer_area_km2",
    "road_length_km", "road_density_km_per_km2", "road_length_rank", "road_density_rank",
    "road_length_change_pct_vs_500m", "road_density_change_pct_vs_500m",
    "road_length_rank_change_vs_500m", "road_density_rank_change_vs_500m",
]].sort_values(["radius_m", "road_length_rank"])
result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print(f"Wrote {OUT / 'results.csv'} ({len(result)} rows)")
'''
open(w+'/analysis.py','w').write(script)
print(w+'/analysis.py')