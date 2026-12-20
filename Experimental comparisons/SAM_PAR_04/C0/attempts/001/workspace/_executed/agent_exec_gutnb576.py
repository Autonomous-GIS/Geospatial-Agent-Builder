import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Compare mapped Centre County road length around recorded OPEN hospitals.

Inputs are read-only files under AGENT_DATA_DIR. Outputs are written beside
this script (or AGENT_WORKSPACE): results.csv.
"""
from pathlib import Path
import os
import pandas as pd
import geopandas as gpd

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
COUNTY_GEOID = "42027"  # Centre County, PA
METRIC_CRS = "EPSG:26918"  # NAD83 / UTM zone 18N; units are metres
RADII_M = (500, 1000)

# Select the county polygon and recorded open PA hospitals using the county FIPS.
counties = gpd.read_file(DATA / "counties.geojson")
county_rows = counties[counties["GEOID"].astype(str) == COUNTY_GEOID]
if len(county_rows) != 1:
    raise ValueError(f"Expected one county polygon for {COUNTY_GEOID}; found {len(county_rows)}")
county_geom = county_rows.to_crs(METRIC_CRS).geometry.iloc[0]

hospitals = pd.read_csv(DATA / "hospitals.csv")
hospitals["county_fips_norm"] = hospitals["county_fips"].astype(str).str.replace(r"\\.0$", "", regex=True).str.zfill(5)
hospitals = hospitals[
    hospitals["state"].astype(str).str.upper().eq("PA")
    & hospitals["county_fips_norm"].eq(COUNTY_GEOID)
    & hospitals["status"].astype(str).str.upper().eq("OPEN")
].copy()
if hospitals.empty:
    raise ValueError("No OPEN hospitals found for Centre County, PA")
points = gpd.GeoDataFrame(
    hospitals,
    geometry=gpd.points_from_xy(hospitals["longitude"], hospitals["latitude"]),
    crs="EPSG:4326",
).to_crs(METRIC_CRS)

# Source is county-attributed; additionally clip to the county polygon to ensure
# only Centre County portions of mapped road centerlines enter the calculation.
roads = gpd.read_file(DATA / "roads_pa.gpkg", where=f"county_geoid = '{COUNTY_GEOID}'")
roads = roads.to_crs(METRIC_CRS)
roads["geometry"] = roads.geometry.intersection(county_geom)
roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty].copy()
if roads.empty:
    raise ValueError("No Centre County road geometries remain after clipping")

# Check whether any buffer crosses the county boundary: lengths are county-only
# regardless, but the concentration denominator is the complete buffer area.
records = []
for point in points.itertuples():
    for radius in RADII_M:
        buffer = point.geometry.buffer(radius, quad_segs=64)
        if not county_geom.covers(buffer):
            raise ValueError(
                f"Hospital {point.hospital_id} {radius}m buffer extends outside Centre County; "
                "review denominator/edge treatment before interpreting density"
            )
        clipped_lengths_m = roads.geometry.intersection(buffer).length.sum()
        road_km = float(clipped_lengths_m / 1000.0)
        area_km2 = float(buffer.area / 1_000_000.0)
        records.append({
            "hospital_id": int(point.hospital_id),
            "facility_type": point.type,
            "beds": point.beds,
            "latitude": point.latitude,
            "longitude": point.longitude,
            "radius_m": radius,
            "mapped_road_length_km": road_km,
            "road_concentration_km_per_km2": road_km / area_km2,
        })

long = pd.DataFrame(records)
# Rank descending: 1 is the largest value. Competition ranking handles ties.
for metric in ("mapped_road_length_km", "road_concentration_km_per_km2"):
    long[metric + "_rank"] = long.groupby("radius_m")[metric].rank(
        method="min", ascending=False
    ).astype(int)

# Wide output makes the 500m/1,000m comparison and rank movement explicit.
rows = []
for hid, group in long.groupby("hospital_id", sort=True):
    a = group.set_index("radius_m")
    x, y = a.loc[500], a.loc[1000]
    length_delta = y["mapped_road_length_km"] - x["mapped_road_length_km"]
    density_delta = y["road_concentration_km_per_km2"] - x["road_concentration_km_per_km2"]
    rows.append({
        "hospital_id": int(hid),
        "facility_type": x["facility_type"],
        "beds": x["beds"],
        "latitude": x["latitude"],
        "longitude": x["longitude"],
        "road_length_500m_km": x["mapped_road_length_km"],
        "road_length_1000m_km": y["mapped_road_length_km"],
        "road_length_change_1000m_minus_500m_km": length_delta,
        "road_length_change_pct_vs_500m": 100 * length_delta / x["mapped_road_length_km"],
        "concentration_500m_km_per_km2": x["road_concentration_km_per_km2"],
        "concentration_1000m_km_per_km2": y["road_concentration_km_per_km2"],
        "concentration_change_1000m_minus_500m_km_per_km2": density_delta,
        "concentration_change_pct_vs_500m": 100 * density_delta / x["road_concentration_km_per_km2"],
        "road_length_rank_500m": int(x["mapped_road_length_km_rank"]),
        "road_length_rank_1000m": int(y["mapped_road_length_km_rank"]),
        "road_length_rank_change_1000m_minus_500m": int(y["mapped_road_length_km_rank"] - x["mapped_road_length_km_rank"]),
        "concentration_rank_500m": int(x["road_concentration_km_per_km2_rank"]),
        "concentration_rank_1000m": int(y["road_concentration_km_per_km2_rank"]),
        "concentration_rank_change_1000m_minus_500m": int(y["road_concentration_km_per_km2_rank"] - x["road_concentration_km_per_km2_rank"]),
    })
result = pd.DataFrame(rows)
result.to_csv(OUT / "results.csv", index=False, float_format="%.6f")
print(f"Wrote {OUT / 'results.csv'} ({len(result)} hospitals)")
'''
open(W+'/analysis.py','w').write(script)
print('wrote script',len(script))