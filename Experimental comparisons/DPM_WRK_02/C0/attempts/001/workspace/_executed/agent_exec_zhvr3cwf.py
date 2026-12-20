import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build a tract-clipped inventory from the supplied Arizona GeoPackages.

Reads AGENT_DATA_DIR/roads_az.gpkg and tracts_az.gpkg; writes products to
AGENT_WORKSPACE. All lengths are measured after projection to EPSG:26912.
"""
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd
import shapely
from shapely.geometry import LineString, MultiLineString, GeometryCollection

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_GEOID = "04013"  # Maricopa County, Arizona (state 04, county 013)
TARGET_CRS = "EPSG:26912"  # NAD83 / UTM zone 12N; metres

tracts = gpd.read_file(DATA / "tracts_az.gpkg", layer="tracts")
tracts = tracts.loc[(tracts.STATEFP == "04") & (tracts.COUNTYFP == "013")].copy()
if tracts.empty:
    raise RuntimeError("No Maricopa County census tracts found")
tracts = tracts.to_crs(TARGET_CRS).reset_index(drop=True)
tracts["tract_geoid"] = tracts.GEOID.astype(str)

roads = gpd.read_file(DATA / "roads_az.gpkg", layer="roads")
# The supplied road layer covers Arizona; its county_geoid identifies the
# source road records assigned to Maricopa County.
roads = roads.loc[roads.county_geoid.astype(str) == COUNTY_GEOID].copy()
roads = roads.to_crs(TARGET_CRS).reset_index(drop=True)
roads["source_road_id"] = roads.LINEARID.astype("string")

# Candidate exact spatial intersections; a road crossing a tract boundary is
# represented once for each tract, clipped to that tract polygon.
pairs = gpd.sjoin(
    roads, tracts[["tract_geoid", "NAMELSAD", "geometry"]],
    how="inner", predicate="intersects"
).reset_index(drop=True)
if pairs.empty:
    raise RuntimeError("No roads intersect Maricopa County tracts")
clipped = shapely.intersection(
    pairs.geometry.array,
    tracts.geometry.array[pairs["index_right"].to_numpy(dtype=int)]
)

def line_parts(geom):
    """Return all non-empty LineStrings recursively from an intersection."""
    if geom is None or geom.is_empty:
        return []
    if geom.geom_type == "LineString":
        return [geom] if geom.length > 0 else []
    if geom.geom_type in ("MultiLineString", "GeometryCollection"):
        out = []
        for part in geom.geoms:
            out.extend(line_parts(part))
        return out
    return []  # point-only contacts do not contribute road length

geoms = []
keep = []
for i, geom in enumerate(clipped):
    parts = line_parts(geom)
    if parts:
        geoms.append(parts[0] if len(parts) == 1 else MultiLineString(parts))
        keep.append(i)
if not keep:
    raise RuntimeError("All road intersections were point-only or empty")

# Transfer attributes from source roads and tract pair; geometry is clipped.
attrs = pairs.iloc[keep].drop(columns=["geometry", "index_right"], errors="ignore").copy()
attrs["road_length_m"] = [float(g.length) for g in geoms]
attrs["road_length_mi"] = attrs["road_length_m"] / 1609.344
segments = gpd.GeoDataFrame(attrs, geometry=geoms, crs=TARGET_CRS)
segments = segments[[
    "tract_geoid", "NAMELSAD", "source_road_id", "LINEARID", "FULLNAME",
    "RTTYP", "MTFCC", "state_code", "county_geoid", "road_length_m",
    "road_length_mi", "geometry"
]].copy()
segments = segments.rename(columns={"NAMELSAD": "tract_name"})

# Tract-wide totals and a count/length pair for every MTFCC present in the
# Maricopa-assigned source roads. Counts refer to clipped road/tract records.
segments["_class"] = segments.MTFCC.fillna("UNCLASSIFIED").astype(str)
grouped = segments.groupby(["tract_geoid", "_class"], dropna=False).agg(
    feature_count=("source_road_id", "size"), length_m=("road_length_m", "sum")
).reset_index()
classes = sorted(segments["_class"].unique())
counts = grouped.pivot(index="tract_geoid", columns="_class", values="feature_count")
lengths = grouped.pivot(index="tract_geoid", columns="_class", values="length_m")
counts.columns = [f"feature_count_{c}" for c in counts.columns]
lengths.columns = [f"road_length_m_{c}" for c in lengths.columns]
summary = segments.groupby("tract_geoid").agg(
    road_feature_count=("source_road_id", "size"),
    road_length_m=("road_length_m", "sum")
)
summary = summary.join(counts, how="left").join(lengths, how="left")
summary = summary.reindex(tracts.tract_geoid).fillna(0)
summary.index.name = "tract_geoid"
summary["road_length_mi"] = summary.road_length_m / 1609.344
for c in classes:
    summary[f"road_length_mi_{c}"] = summary[f"road_length_m_{c}"] / 1609.344
summary = summary.reset_index()

# Ordered, descriptive CSV fields: one row per county tract (including zeroes).
base = tracts[["tract_geoid", "NAMELSAD", "NAME", "ALAND", "AWATER"]].rename(
    columns={"NAMELSAD": "tract_name", "NAME": "tract_label",
        "ALAND": "land_area_m2", "AWATER": "water_area_m2"}
)
summary = base.merge(summary, on="tract_geoid", how="left", validate="one_to_one")
summary["road_feature_count"] = summary.road_feature_count.astype("int64")
for c in summary.columns:
    if c.startswith("feature_count_"):
        summary[c] = summary[c].astype("int64")
summary = summary.sort_values("tract_geoid").reset_index(drop=True)

# Attach the same inventory measures to the tract polygon layer in the GPKG.
tract_layer = tracts.merge(summary.drop(columns=["tract_name", "tract_label", "land_area_m2", "water_area_m2"]),
                           on="tract_geoid", how="left", validate="one_to_one")
tract_layer = tract_layer.drop(columns=["tract_geoid"], errors="ignore")
tract_layer = tract_layer.rename(columns={"GEOID": "tract_geoid"})

# Store all geometries in the same projected CRS; geometric lengths retained
# at full precision in the GPKG, presentation values rounded only in CSV.
segments = segments.drop(columns=["_class"], errors="ignore")
segments.to_file(OUT / "maricopa_roads_by_tract.gpkg", layer="road_segments", driver="GPKG", index=False)
tract_layer.to_file(OUT / "maricopa_roads_by_tract.gpkg", layer="tract_inventory", driver="GPKG", mode="a", index=False)

csv = summary.copy()
for c in csv.select_dtypes(include="number").columns:
    if c.startswith("road_length"):
        csv[c] = csv[c].round(3 if c.endswith("_m") else 6)
csv.to_csv(OUT / "tract_road_inventory.csv", index=False)

print(f"Maricopa tracts: {len(tracts)}")
print(f"County-assigned source road records: {len(roads)}")
print(f"Road/tract clipped features: {len(segments)}")
print(f"Tracts with roads: {(summary.road_feature_count > 0).sum()}")
print(f"Total clipped road length (tract sum, mi): {summary.road_length_mi.sum():.6f}")
print("MTFCC classes:", ", ".join(classes))
print("Outputs:", OUT / "maricopa_roads_by_tract.gpkg", OUT / "tract_road_inventory.csv")
'''
open(os.path.join(ws,'build_maricopa_roads_by_tract.py'),'w').write(script)
print('wrote script')