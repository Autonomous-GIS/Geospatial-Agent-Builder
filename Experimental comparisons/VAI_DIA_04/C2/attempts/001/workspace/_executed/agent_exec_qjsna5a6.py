import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Reproduce the Centre County road-length diagnosis from supplied local inputs.

Outputs road_length_diagnosis.csv and decision_note.md in AGENT_WORKSPACE.
Lengths are 2D line-record lengths; no road identity deduplication is applied.
"""
import os, json, math, csv
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import CRS, Geod
from shapely.geometry import shape
from shapely import intersection

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
ROADS = DATA / "roads_pa.gpkg"
COUNTIES = DATA / "counties.geojson"
GEOID = "42027"  # Centre County, PA
TARGET = "EPSG:2271"  # NAD83 / Pennsylvania North (US survey feet)
M_PER_US_FOOT = 1200.0 / 3937.0

# County polygon from supplied five-state boundary collection.
fc = json.loads(COUNTIES.read_text())
features = [x for x in fc["features"] if x.get("properties", {}).get("GEOID") == GEOID]
if len(features) != 1:
    raise ValueError(f"Expected one county feature for {GEOID}, got {len(features)}")
county = gpd.GeoDataFrame([features[0]["properties"]],
                          geometry=[shape(features[0]["geometry"])], crs=fc.get("crs", {}).get("properties", {}).get("name", "OGC:CRS84"))
# Explicitly normalize boundary and road coordinates to longitude/latitude.
county = county.to_crs("EPSG:4326")
if not county.geometry.iloc[0].is_valid:
    raise ValueError("Centre County polygon is invalid; no automatic repair performed")

# Attribute method: full geometry of each record whose county_geoid is Centre.
assigned = gpd.read_file(ROADS, layer="roads", where=f"county_geoid = '{GEOID}'", engine="pyogrio")
# Spatial method: bbox query is a candidate superset; exact intersection below
# determines which pieces are inside the county boundary.
bounds = tuple(county.total_bounds)
candidates = gpd.read_file(ROADS, layer="roads", bbox=bounds, engine="pyogrio")

if assigned.crs is None or candidates.crs is None:
    raise ValueError("Road source CRS missing")
if not CRS.from_user_input(assigned.crs).equals(CRS.from_epsg(4326)):
    raise ValueError(f"Expected EPSG:4326 roads, found {assigned.crs}")
if len(assigned) == 0 or len(candidates) == 0:
    raise ValueError("Unexpected empty road selection")

# Geometry quality/accounting for the entire relevant bbox candidate set.
geom = candidates.geometry
geom_types = geom.geom_type.value_counts(dropna=False).to_dict()
missing = int(geom.isna().sum())
empty = int(geom.is_empty.sum())
valid = geom.is_valid
invalid = int((~valid & ~geom.isna() & ~geom.is_empty).sum())
unsupported = int((~geom.geom_type.isin(["LineString", "MultiLineString"]) & ~geom.isna() & ~geom.is_empty).sum())
if missing or empty or invalid or unsupported:
    raise ValueError(f"Relevant input contains excluded geometry: null={missing}, empty={empty}, invalid={invalid}, unsupported={unsupported}")

# Reproject linework and county polygon to an area-appropriate Pennsylvania
# North State Plane CRS. Convert US survey feet to metres explicitly.
assigned_proj = assigned.to_crs(TARGET)
candidate_proj = candidates.to_crs(TARGET)
county_proj = county.to_crs(TARGET)
crs = CRS.from_user_input(TARGET)
if crs.axis_info[0].unit_name != "US survey foot":
    raise ValueError(f"Unexpected units for {TARGET}: {crs.axis_info[0].unit_name}")
if crs.area_of_use and not (crs.area_of_use.bounds[0] <= bounds[0] and crs.area_of_use.bounds[2] >= bounds[2]):
    raise ValueError("Chosen CRS does not cover county longitude bounds")
whole_assigned_m = assigned_proj.geometry.length.to_numpy() * M_PER_US_FOOT
whole_candidate_m = candidate_proj.geometry.length.to_numpy() * M_PER_US_FOOT
clip_geom = intersection(candidate_proj.geometry.array, county_proj.geometry.iloc[0])
clip_m = np.array([g.length * M_PER_US_FOOT if g is not None and not g.is_empty else 0.0 for g in clip_geom])
positive = clip_m > 0.001  # >1 mm numerical threshold, used only for piece counts

attr_total_m = float(whole_assigned_m.sum())
clip_total_m = float(clip_m.sum())
mask_centre = candidates["county_geoid"].astype(str).to_numpy() == GEOID
assigned_clip_m = float(clip_m[mask_centre].sum())
nonassigned_clip_m = float(clip_m[~mask_centre].sum())
outside_assigned_m = float(whole_candidate_m[mask_centre].sum() - assigned_clip_m)
delta_m = clip_total_m - attr_total_m
if not math.isclose(clip_total_m, assigned_clip_m + nonassigned_clip_m, rel_tol=0, abs_tol=1e-5):
    raise AssertionError("Spatial clip decomposition does not reconcile")
if not math.isclose(delta_m, nonassigned_clip_m - outside_assigned_m, rel_tol=0, abs_tol=1e-5):
    raise AssertionError("Difference decomposition does not reconcile")
if len(assigned) != int(mask_centre.sum()):
    raise AssertionError("Attribute-selected records do not reconcile with candidate query")

# Secondary measurement check: WGS84 ellipsoidal length of original coordinates.
geod = Geod(ellps="WGS84")
def geod_m(g):
    return 0.0 if g is None or g.is_empty else float(geod.geometry_length(g))
attr_geod_m = float(sum(geod_m(g) for g in assigned.geometry))
# The clipped geometries are produced in State Plane; transform them to lon/lat
# and use Geod only as a sensitivity check, not as the principal clipped estimate.
clip_ll = gpd.GeoSeries(list(clip_geom), crs=TARGET).to_crs("EPSG:4326")
clip_geod_m = float(sum(geod_m(g) for g in clip_ll))
geod_delta_m = clip_geod_m - attr_geod_m
control_m = geod.inv(0, 0, 1, 0)[2]
if not (111300 < control_m < 111340):
    raise AssertionError("WGS84 geodesic control failed")

rows = []
def add(key, quantity, km, count="", definition="", note=""):
    rows.append({"item": key, "quantity": quantity,
                 "estimate_km": f"{km:.6f}" if km is not None else "",
                 "record_count": count, "definition": definition, "note": note})
add("attribute_full_feature_sum", "summary", attr_total_m/1000, len(assigned),
    "Sum full line geometry for records with county_geoid=42027; no clipping.",
    "Mapped record inventory grouped by attribute; includes portions outside the polygon.")
add("polygon_clipped_line_sum", "summary", clip_total_m/1000, int(positive.sum()),
    "Sum line fragments inside supplied GEOID 42027 polygon; bbox candidates exactly intersected.",
    "In-boundary line-record total; all county_geoid values included where geometry falls inside.")
add("clip_minus_attribute", "difference", delta_m/1000, "",
    "polygon_clipped_line_sum minus attribute_full_feature_sum.",
    f"{delta_m/attr_total_m*100:.6f}% relative to attribute summary; negative means clip is shorter.")
add("centre_tagged_inside_fragments", "accounting_component", assigned_clip_m/1000, int((positive & mask_centre).sum()),
    "Part of Centre-tagged records lying within polygon.", "Reconciliation component, not a third summary.")
add("centre_tagged_outside_portions", "accounting_component", outside_assigned_m/1000, int((mask_centre & ~positive).sum()),
    "Full tagged record length minus its within-polygon clipped part.", "Includes full records with no in-boundary line piece; component of attribute total not included in polygon total.")
add("other_county_tags_inside_polygon", "accounting_component", nonassigned_clip_m/1000, int((positive & ~mask_centre).sum()),
    "In-polygon fragments on nearby records assigned a county_geoid other than 42027.", "Component of polygon total not included in attribute-selected total.")
add("attribute_summary_geodesic_sensitivity", "method_check", attr_geod_m/1000, len(assigned),
    "WGS84 ellipsoidal length of full EPSG:4326 tagged geometries.",
    f"Difference from State Plane estimate {(attr_geod_m-attr_total_m)/1000:.6f} km.")
add("clipped_summary_geodesic_sensitivity", "method_check", clip_geod_m/1000, int(positive.sum()),
    "WGS84 ellipsoidal length after clipping in EPSG:2271 and transforming fragments back to EPSG:4326.",
    f"Difference from State Plane estimate {(clip_geod_m-clip_total_m)/1000:.6f} km.")
add("geodesic_delta_sensitivity", "method_check", geod_delta_m/1000, "",
    "Clipped geodesic sensitivity minus full tagged geodesic length.", "Confirms similar discrepancy under alternate length model.")
add("bbox_candidate_geometry_audit", "quality_check", None, len(candidates),
    f"All bbox candidates: {geom_types}; null={missing}; empty={empty}; invalid={invalid}; unsupported={unsupported}.",
    f"Positive clipped pieces={int(positive.sum())}; source CRS={assigned.crs}; target CRS={TARGET}; target units=US survey feet, converted at {M_PER_US_FOOT:.12f} m/ft.")

csv_path = OUT / "road_length_diagnosis.csv"
pd.DataFrame(rows).to_csv(csv_path, index=False)

note = f"""# Centre County road-length diagnosis

## Result
The supplied inputs contain no precomputed summary tables, so this diagnosis compares the two defensible interpretations indicated by the road `county_geoid` field and the supplied county polygon. The attribute method totals **{attr_total_m/1000:,.3f} km** for {len(assigned):,} full road records tagged `42027`. The spatial method totals **{clip_total_m/1000:,.3f} km** of linework inside the Centre County polygon ({int(positive.sum()):,} records with >1 mm of clipped line). The spatial result is **{delta_m/1000:,.3f} km ({delta_m/attr_total_m*100:.3f}%) lower** than the attribute result.

## Why they disagree
The two operations use different geographic support, not merely different rounding. Tagged Centre records contribute {assigned_clip_m/1000:,.3f} km inside the polygon, but their full geometries include another **{outside_assigned_m/1000:,.3f} km** beyond it. Conversely, records tagged to other counties contribute **{nonassigned_clip_m/1000:,.3f} km** inside the Centre polygon. Thus the net difference (clip minus attribute) is other-tagged in-boundary length minus tagged out-of-boundary length = {delta_m/1000:,.3f} km. This is consistent with county attribution not being equivalent to clipping each line at the boundary. No duplicate/overlap removal was applied.

## Measurement and interpretation
Lengths are horizontal 2D line-record sums in NAD83 / Pennsylvania North (EPSG:2271), converted from US survey feet to metres. The CRS covers Centre County; relevant bbox candidates ({len(candidates):,}) were valid, nonempty LineStrings (no null/empty/invalid/unsupported geometries). A WGS84 geodesic sensitivity check gives {attr_geod_m/1000:,.3f} km for full tagged records and {clip_geod_m/1000:,.3f} km for clipped linework; its {geod_delta_m/1000:,.3f} km difference is similar. Data vintage, road eligibility, physical identity, and positional accuracy are unspecified.

Use the **clipped** estimate for road linework physically inside the supplied county polygon. Use the **attribute full-feature** estimate only when the intended statistic is the total length of complete records assigned to Centre County (or as an un-clipped inventory proxy). Neither is a deduplicated unique-road total: coincident records/divided carriageways may be counted, and neither establishes network completeness or travel distance. See `road_length_diagnosis.csv` for components and checks; rerun with `python analysis.py`.
"""
(OUT / "decision_note.md").write_text(note)
print(f"Wrote {csv_path}")
print(f"attribute={attr_total_m/1000:.6f} km clip={clip_total_m/1000:.6f} km difference={delta_m/1000:.6f} km ({delta_m/attr_total_m*100:.6f}%)")
print(f"counts tagged={len(assigned)} bbox={len(candidates)} positive_clip={int(positive.sum())}; all checks passed")
'''
(ws/'analysis.py').write_text(script)
print('written',ws/'analysis.py')