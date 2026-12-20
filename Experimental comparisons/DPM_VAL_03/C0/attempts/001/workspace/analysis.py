#!/usr/bin/env python3
"""Build and validate the supplied OPEN Pima County hospital records.

Inputs are read-only hospitals.csv and counties.geojson under AGENT_DATA_DIR.
Outputs are written to AGENT_WORKSPACE. The source attributes, including the
original coordinate text, are retained as text; geometry is projected to
NAD83 / UTM zone 12N (EPSG:26912).
"""
from __future__ import annotations
import csv, json, math, os
from pathlib import Path
import fiona
from pyproj import CRS, Transformer, Geod
from shapely.geometry import Point, shape, mapping

DATA = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)
CSV_IN = DATA / "hospitals.csv"
COUNTIES_IN = DATA / "counties.geojson"
GPKG = OUT / "validated_facilities.gpkg"
VALIDATION = OUT / "validation.csv"
NOTE = OUT / "decision_note.md"
LAYER = "validated_facilities"
TARGET_STATE, TARGET_COUNTY, TARGET_FIPS = "AZ", "Pima", "04019"
TARGET_STATUS = "OPEN"
OUT_CRS = CRS.from_epsg(26912)
TO_PROJECTED = Transformer.from_crs(CRS.from_epsg(4326), OUT_CRS, always_xy=True)
TO_WGS84 = Transformer.from_crs(OUT_CRS, CRS.from_epsg(4326), always_xy=True)
GEOD = Geod(ellps="WGS84")

with CSV_IN.open(newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    fields = list(reader.fieldnames or [])
    if not fields:
        raise ValueError("hospital CSV has no header")
    source_records = [(line_num, row) for line_num, row in enumerate(reader, start=2)]
source_rows = [row for _, row in source_records]
# Filter strictly from the supplied administrative and status fields.
selected_records = [(line_num, r) for line_num, r in source_records
                    if r["state"] == TARGET_STATE and r["county"] == TARGET_COUNTY
                    and r["county_fips"] == TARGET_FIPS and r["status"] == TARGET_STATUS]
selected = [r for _, r in selected_records]
if not selected:
    raise ValueError("No records match AZ / Pima / 04019 / OPEN")
ids = [r["hospital_id"] for r in selected]
if len(set(ids)) != len(ids):
    raise ValueError("Selected hospital_id values are not unique; cannot safely validate one-to-one")
# Numeric coordinates must be finite and plausible geographic coordinates.
for r in selected:
    lon, lat = float(r["longitude"]), float(r["latitude"])
    if not (math.isfinite(lon) and math.isfinite(lat) and -180 <= lon <= 180 and -90 <= lat <= 90):
        raise ValueError(f"Invalid coordinates for {r['hospital_id']}")

with COUNTIES_IN.open(encoding="utf-8") as f:
    county_doc = json.load(f)
county_features = [ft for ft in county_doc["features"] if ft.get("properties", {}).get("GEOID") == TARGET_FIPS]
if len(county_features) != 1:
    raise ValueError(f"Expected one boundary feature for GEOID {TARGET_FIPS}; got {len(county_features)}")
county = shape(county_features[0]["geometry"])
if not county.is_valid:
    raise ValueError("Pima county boundary geometry is invalid")
# The provided GeoJSON declares CRS84 (x=longitude, y=latitude).
county_projected = __import__("shapely.ops", fromlist=["transform"]).transform(TO_PROJECTED.transform, county)

# Recreate GPKG so the result is deterministic and contains no stale features.
if GPKG.exists():
    GPKG.unlink()
schema = {"geometry": "Point", "properties": {name: "str" for name in fields}}
with fiona.open(GPKG, "w", driver="GPKG", layer=LAYER, crs=OUT_CRS,
                schema=schema, encoding="UTF-8") as dst:
    for r in selected:
        x, y = TO_PROJECTED.transform(float(r["longitude"]), float(r["latitude"]))
        dst.write({"geometry": mapping(Point(x, y)), "properties": {k: r[k] for k in fields}})

# Read back the persisted layer, not the in-memory inputs, and compare one-to-one.
with fiona.open(GPKG, layer=LAYER) as src:
    output_crs = CRS.from_user_input(src.crs_wkt or src.crs)
    if not output_crs.equals(OUT_CRS):
        raise AssertionError(f"Unexpected output CRS: {output_crs}")
    out_features = list(src)
if len(out_features) != len(selected):
    raise AssertionError(f"Feature count mismatch: expected {len(selected)}, got {len(out_features)}")
out_by_id = {str(ft["properties"]["hospital_id"]): ft for ft in out_features}
if len(out_by_id) != len(out_features) or set(out_by_id) != set(ids):
    raise AssertionError("Output IDs do not exactly equal selected source IDs")

validation_rows = []
for source_line, r in selected_records:
    ft = out_by_id[r["hospital_id"]]
    attrs = dict(ft["properties"])
    attrs_exact = all(attrs.get(k) == r[k] for k in fields)
    geom = shape(ft["geometry"])
    source_x, source_y = TO_PROJECTED.transform(float(r["longitude"]), float(r["latitude"]))
    geom_error_m = geom.distance(Point(source_x, source_y))
    out_lon, out_lat = TO_WGS84.transform(geom.x, geom.y)
    _, _, roundtrip_m = GEOD.inv(float(r["longitude"]), float(r["latitude"]), out_lon, out_lat)
    source_point_geo = Point(float(r["longitude"]), float(r["latitude"]))
    in_boundary = county.covers(source_point_geo)
    outside_distance_m = 0.0 if in_boundary else geom.distance(county_projected)
    preserved = attrs_exact and geom.geom_type == "Point" and geom_error_m <= 1e-6
    validation_rows.append({
        "source_csv_line": source_line,
        "hospital_id": r["hospital_id"],
        "state": r["state"], "county": r["county"], "county_fips": r["county_fips"], "status": r["status"],
        "selected_by_az_pima_04019_open": "YES",
        "output_feature_found": "YES",
        "all_source_attributes_exact": "YES" if attrs_exact else "NO",
        "geometry_type": geom.geom_type,
        "output_crs": "EPSG:26912",
        "source_longitude": r["longitude"], "source_latitude": r["latitude"],
        "output_x_m": f"{geom.x:.6f}", "output_y_m": f"{geom.y:.6f}",
        "projected_geometry_error_m": f"{geom_error_m:.12g}",
        "inverse_roundtrip_error_m": f"{roundtrip_m:.12g}",
        "inside_supplied_pima_boundary": "YES" if in_boundary else "NO",
        "outside_boundary_distance_m": f"{outside_distance_m:.3f}",
        "record_preserved": "YES" if preserved else "NO",
        "validation_result": ("PASS_RECORD_PRESERVATION" if preserved else "FAIL_RECORD_PRESERVATION") +
            (";WITHIN_BOUNDARY" if in_boundary else ";OUTSIDE_SUPPLIED_BOUNDARY")
    })

if not all(row["record_preserved"] == "YES" for row in validation_rows):
    raise AssertionError("At least one selected record failed preservation validation")
validation_fields = list(validation_rows[0])
with VALIDATION.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=validation_fields)
    writer.writeheader()
    writer.writerows(validation_rows)

inside = sum(row["inside_supplied_pima_boundary"] == "YES" for row in validation_rows)
outside = len(validation_rows) - inside
max_error = max(float(row["projected_geometry_error_m"]) for row in validation_rows)
max_roundtrip = max(float(row["inverse_roundtrip_error_m"]) for row in validation_rows)
outside_ids = [row["hospital_id"] for row in validation_rows if row["inside_supplied_pima_boundary"] == "NO"]
outside_summary = (", ".join(outside_ids) if outside_ids else "None")
max_outside_distance = max((float(row["outside_boundary_distance_m"]) for row in validation_rows), default=0.0)
note = f"""# Decision note: OPEN Pima County facilities

Created `validated_facilities.gpkg`, layer `{LAYER}`, as point features in **NAD83 / UTM zone 12N (EPSG:26912; metres)**. The input CSV has {len(source_rows):,} rows; {len(selected)} match the supplied administrative attributes (state AZ, county Pima, county FIPS 04019) and status OPEN. All {len(selected)} are included. Selection follows the supplied records rather than dropping a facility based on a boundary overlay.

**Record-preservation result: PASS.** Read-back checks found {len(out_features)} features with a one-to-one match to the selected unique hospital IDs. Every supplied attribute (including original coordinate text and blank values) matches exactly. Projected geometries match the transformation of the supplied longitude/latitude to within {max_error:.3g} m maximum; maximum inverse-transform round-trip discrepancy is {max_roundtrip:.3g} m. Per-feature details are in `validation.csv`.

**Spatial caveat:** {inside} recorded points are covered by the supplied Pima County boundary; {outside} is outside it: {outside_summary}, approximately {max_outside_distance:.0f} m beyond the supplied polygon. The outside point is retained to preserve the source's OPEN Pima record, and is flagged in the validation table (including distance to boundary). Thus the layer faithfully preserves the supplied records, but that flagged coordinate is not spatially corroborated by the supplied county polygon. This is a data discrepancy, not a claim that the facility is currently operating or that the source record is independently verified.

The layer keeps the source schema and values as text to preserve IDs, blanks, and coordinate strings; geometry is separately projected from numeric longitude/latitude. `analysis.py` reproduces the layer, validation table, and this note from the read-only inputs.
"""
if len(note.split()) > 400:
    raise AssertionError(f"Decision note exceeds 400 words ({len(note.split())})")
NOTE.write_text(note, encoding="utf-8")
print(f"Created {GPKG.name} ({len(out_features)} features), {VALIDATION.name}, {NOTE.name} ({len(note.split())} words); boundary inside/outside={inside}/{outside}; max projected error={max_error:.3g} m")
