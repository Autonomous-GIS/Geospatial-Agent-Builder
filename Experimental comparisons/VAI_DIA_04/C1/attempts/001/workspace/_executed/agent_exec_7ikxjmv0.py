import os
work=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Diagnose Centre County road-length summaries from the supplied local data.

Reads (without modifying): roads_pa.gpkg and counties.geojson from
AGENT_DATA_DIR; writes road_length_diagnosis.csv and decision_note.md to
AGENT_WORKSPACE. Requirements: geopandas, pandas, pyproj.
"""
import os
from pathlib import Path
import geopandas as gpd
import pandas as pd
from pyproj import Geod

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
ROAD_FILE = DATA / "roads_pa.gpkg"
COUNTY_FILE = DATA / "counties.geojson"
GEOID = "42027"  # Centre County, Pennsylvania
METRIC_CRS = "EPSG:32618"  # UTM 18N, suitable local projected CRS

# Attribute-based full-feature interpretation: retain all Centre-coded road
# records; do not clip their geometry. No road-class filter or deduplication.
roads = gpd.read_file(ROAD_FILE, layer="roads", where=f"county_geoid = '{GEOID}'")
counties = gpd.read_file(COUNTY_FILE)
county = counties.loc[counties["GEOID"].astype(str) == GEOID]
if roads.crs is None or counties.crs is None:
    raise ValueError("Both source layers must have defined CRS metadata")
if len(county) != 1:
    raise ValueError(f"Expected one county polygon for GEOID {GEOID}; found {len(county)}")
if not set(roads.geometry.dropna().geom_type.unique()) <= {"LineString", "MultiLineString"}:
    raise TypeError("Road layer contains unsupported non-line geometries")

roads_m = roads.to_crs(METRIC_CRS)
boundary_m = county.to_crs(METRIC_CRS).geometry.iloc[0]
valid = roads_m.geometry.notna() & ~roads_m.geometry.is_empty
# Full-record planar length in metres.
full_m = roads_m.geometry.length
full_sum_m = float(full_m[valid].sum())
# Geodesic sum from source WGS84 coordinate geometry, independently checking
# projection influence. Uses ellipsoid lengths, horizontal 2D only.
geod = Geod(ellps="WGS84")
geo_lengths = roads.geometry.apply(
    lambda geom: abs(geod.geometry_length(geom)) if geom is not None and not geom.is_empty else 0.0
)
geod_sum_m = float(geo_lengths[valid].sum())
# Clip complete records to the supplied Centre polygon: length physically
# inside this particular boundary representation.
intersects = roads_m.geometry.intersects(boundary_m) & valid
inside_geoms = roads_m.loc[valid, roads_m.geometry.name].intersection(boundary_m)
inside_m = inside_geoms.length
inside_sum_m = float(inside_m.sum())
not_intersecting_count = int((valid & ~roads_m.geometry.intersects(boundary_m)).sum())
within_count = int((valid & roads_m.geometry.within(boundary_m)).sum())
partial_count = int((intersects & ((full_m - full_m.where(valid, 0) - 0) > -1e100)).sum())
# Count records with measurable (>1m) length outside boundary; this includes
# wholly outside records and partial cross-boundary records.
outside_m = full_m.loc[valid].to_numpy() - inside_m.to_numpy()
outside_gt_1m = int((outside_m > 1.0).sum())

# Angle-unit value is included only to expose the invalid geographic-CRS
# .length result sometimes mistaken for a ground-distance summary.
degree_sum = float(roads.loc[valid].geometry.length.sum())

rows = [
    ("attribute_full_projected", full_sum_m/1000, "km", "All 8,123 records with county_geoid=42027; complete geometries; planar length after EPSG:32618 reprojection."),
    ("attribute_full_geodesic", geod_sum_m/1000, "km", "Same records and full geometries; WGS84 ellipsoidal geodesic length; independent measurement check."),
    ("boundary_clipped_projected", inside_sum_m/1000, "km", "Same attributed records intersected with the supplied GEOID 42027 polygon; only portions inside boundary; EPSG:32618 planar length."),
    ("full_minus_clipped", (full_sum_m-inside_sum_m)/1000, "km", "Excess of complete attributed-feature length over length within provided county polygon."),
    ("full_minus_clipped_pct_full", 100*(full_sum_m-inside_sum_m)/full_sum_m, "%", "Difference as a percentage of attribute-selected full-feature total."),
    ("geodesic_minus_projected", (geod_sum_m-full_sum_m)/1000, "km", "Ellipsoidal minus projected full-feature estimate; indicates measurement-method effect."),
    ("geodesic_vs_projected_pct", 100*(geod_sum_m-full_sum_m)/full_sum_m, "%", "Relative difference of geodesic compared with projected full-feature total."),
    ("attribute_record_count", int(len(roads)), "records", "Rows selected by exact county_geoid filter; no class filter or geometric deduplication."),
    ("valid_nonempty_line_count", int(valid.sum()), "records", "Selected geometries that are non-null and non-empty."),
    ("boundary_intersecting_count", int(intersects.sum()), "records", "Selected valid lines that intersect the supplied county polygon."),
    ("fully_within_count", within_count, "records", "Selected valid line geometries entirely within the supplied polygon."),
    ("not_intersecting_count", not_intersecting_count, "records", "Selected valid lines with no intersection with the supplied county polygon."),
    ("outside_length_gt_1m_count", outside_gt_1m, "records", "Selected valid lines with >1 m of length outside the supplied polygon."),
    ("raw_geographic_coordinate_length", degree_sum, "degrees", "Invalid as ground distance: raw Shapely length while source geometry is EPSG:4326."),
]
pd.DataFrame(rows, columns=["metric", "value", "unit", "definition"]).to_csv(OUT / "road_length_diagnosis.csv", index=False, float_format="%.9f")

note = f"""# Centre County road-length diagnosis

The disagreement is principally a **geographic inclusion-rule difference**, not a projection error. Filtering the road layer to `county_geoid=42027` selects **{len(roads):,} complete line records**, totaling **{full_sum_m/1000:,.3f} km ({full_sum_m/1609.344:,.1f} mi)** in EPSG:32618. Clipping those same records to the supplied Centre County polygon yields **{inside_sum_m/1000:,.3f} km ({inside_sum_m/1609.344:,.1f} mi)**. The full-record estimate is **{(full_sum_m-inside_sum_m)/1000:,.3f} km ({(full_sum_m-inside_sum_m)/1609.344:,.1f} mi), or {100*(full_sum_m-inside_sum_m)/full_sum_m:.2f}% higher**.

This gap occurs because county-code selection counts complete features associated with Centre—even portions outside the polygon—whereas clipping counts only geometry inside this specific boundary. Of selected records, {not_intersecting_count} do not intersect the polygon at all; {outside_gt_1m} have more than 1 m outside. The dataset/boundary mismatch may reflect attribution, boundary representation, or source vintage; the inputs alone do not establish which. Do not silently treat these totals as interchangeable.

For method control, WGS84 geodesic length of the same full features is **{geod_sum_m/1000:,.3f} km**, only {abs(geod_sum_m-full_sum_m)/1000:.3f} km ({abs(100*(geod_sum_m-full_sum_m)/full_sum_m):.3f}%) from projected length. Thus CRS choice cannot explain the roughly {100*(full_sum_m-inside_sum_m)/full_sum_m:.2f}% primary gap. Raw `.length` in EPSG:4326 is {degree_sum:.3f} **degrees**, not km or miles.

**Recommendation:** use the clipped estimate for road length physically inside the provided county boundary. Use the full-record estimate only when the intended statistic is full lengths of records assigned to Centre by `county_geoid`; label it accordingly. Neither estimate is a deduplicated unique-road network: all classes are included, and geometric overlaps/divided carriageways were not resolved. `analysis.py` documents and reproduces these rules; the CSV contains estimates and diagnostics.
"""
(OUT / "decision_note.md").write_text(note, encoding="utf-8")
print(f"Wrote outputs to {OUT}; records={len(roads)}, full={full_sum_m/1000:.6f} km, clipped={inside_sum_m/1000:.6f} km")
'''
open(os.path.join(work,'analysis.py'),'w').write(script)
print('written',len(script))