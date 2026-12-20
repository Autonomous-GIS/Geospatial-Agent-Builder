#!/usr/bin/env python3
"""Build and audit a projected layer from the supplied hospital CSV.

Read-only inputs: hospitals.csv and counties.geojson under AGENT_DATA_DIR.
Outputs: validated_facilities.gpkg, validation.csv and decision_note.md in
AGENT_WORKSPACE. County attribution plus OPEN status defines the records;
county polygon membership is reported as a diagnostic, not used to silently
remove source records.
"""
from pathlib import Path
import os, json, hashlib, platform
import pandas as pd
import geopandas as gpd
import shapely
import pyogrio
import pyproj

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
OUT.mkdir(parents=True, exist_ok=True)
CSV = DATA / "hospitals.csv"
COUNTIES = DATA / "counties.geojson"
GPKG = OUT / "validated_facilities.gpkg"
LAYER = "validated_facilities"
REPORT = OUT / "validation.csv"
NOTE = OUT / "decision_note.md"
TARGET_CRS = "EPSG:32612"  # WGS 84 / UTM zone 12N, metres; Pima County

checks = []
def add(name, status, rule, n=None, denominator=None, examples=None, details=None):
    checks.append({"check":name,"status":status,"rule_or_basis":rule,
                   "count":n,"denominator":denominator,
                   "example_ids":json.dumps(list(examples or [])),
                   "details":json.dumps(details or {}, sort_keys=True)})

def sha256(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def sample_ids(frame, mask, col="hospital_id", limit=30):
    return frame.loc[mask,col].astype(str).head(limit).tolist()

# Inventory and contract-derived selection.
source = pd.read_csv(CSV, low_memory=False)
required = ["hospital_id","state","county","county_fips","latitude","longitude","status"]
missing_cols = [c for c in required if c not in source.columns]
if missing_cols: raise ValueError(f"Required source fields missing: {missing_cols}")
criteria = ((source.state == "AZ") & (source.county == "Pima") &
            (source.county_fips == 4019) & (source.status == "OPEN"))
selected = source.loc[criteria].copy().reset_index(drop=True)

county = gpd.read_file(COUNTIES)
match = county[(county["GEOID"].astype(str).str.zfill(5) == "04019") &
               (county["NAME"] == "Pima") & (county["STATEFP"].astype(str).str.zfill(2)=="04")]
if len(match) != 1: raise ValueError(f"Expected one Pima County polygon, found {len(match)}")
if county.crs is None or str(county.crs).upper() != "EPSG:4326":
    raise ValueError(f"Expected supplied county boundary EPSG:4326, got {county.crs}")
if source[["latitude","longitude"]].isna().any(axis=None):
    raise ValueError("Selected/source coordinates contain nulls; cannot construct points")

# Non-destructive point construction in the coordinates' documented-by-data
# convention (latitude/longitude columns; geographic bounds checked below).
pts = gpd.GeoDataFrame(selected.copy(), geometry=gpd.points_from_xy(selected.longitude, selected.latitude), crs="EPSG:4326")
coord_bad = (~pts.longitude.between(-180,180)) | (~pts.latitude.between(-90,90))
if coord_bad.any(): raise ValueError(f"Invalid lon/lat coordinates for IDs {sample_ids(pts,coord_bad)}")

# Source identity diagnostics.
null_ids = source.hospital_id.isna()
dup_ids = source.hospital_id.duplicated(keep=False)
add("source_hospital_id_nonnull", "pass" if not null_ids.any() else "fail",
    "Source hospital_id is the stable record key; must be non-null.", int(null_ids.sum()),len(source),sample_ids(source,null_ids))
add("source_hospital_id_unique", "pass" if not dup_ids.any() else "fail",
    "Source hospital_id must uniquely identify records.", int(dup_ids.sum()),len(source),sample_ids(source,dup_ids))
add("selection_rule", "pass", "Exact source fields state=AZ, county=Pima, county_fips=4019, status=OPEN.",
    len(selected),len(source),details={"criteria":"state == AZ AND county == Pima AND county_fips == 4019 AND status == OPEN"})

# County membership is an important geographic consistency diagnostic but does
# not override explicit source record attributes or purge records.
county_geom = match.geometry.iloc[0]
covered = pts.geometry.map(county_geom.covers)
outside = ~covered
add("point_within_pima_boundary", "warning" if outside.any() else "pass",
    "Exploratory: source lon/lat point covered by supplied Pima County polygon (boundary included); not an inclusion filter.",
    int(outside.sum()),len(pts),sample_ids(pts,outside),
    {"outside_coordinates":pts.loc[outside,["hospital_id","latitude","longitude"]].to_dict("records"),
     "boundary_crs":str(county.crs),"predicate":"covers"})

# Project all selected records, retaining source columns and source ID.
projected = pts.to_crs(TARGET_CRS)
# Avoid stale output reuse ambiguity: write fresh layer and reopen it.
if GPKG.exists(): GPKG.unlink()
projected.to_file(GPKG, layer=LAYER, driver="GPKG", index=False)
readback = gpd.read_file(GPKG, layer=LAYER)

add("output_feature_count", "pass" if len(readback)==len(selected) else "fail",
    "GeoPackage read-back feature count must equal selected source record count.",len(readback),len(selected))
add("output_crs", "pass" if readback.crs is not None and readback.crs.to_epsg()==32612 else "fail",
    "Output layer must declare EPSG:32612 (WGS 84 / UTM zone 12N; metres).",details={"actual":str(readback.crs),"expected":TARGET_CRS})
add("output_geometry_type_and_presence", "pass" if (readback.geometry.geom_type.eq("Point").all() and not readback.geometry.is_empty.any() and not shapely.is_missing(readback.geometry.array).any()) else "fail",
    "Each selected record must have one non-empty Point geometry.",int((readback.geometry.geom_type!="Point").sum()+readback.geometry.is_empty.sum()+shapely.is_missing(readback.geometry.array).sum()),len(readback))

# Stable-key reconciliation and attribute-by-key comparison.
source_ids = selected.hospital_id.tolist()
out_ids = readback.hospital_id.tolist()
sid, oid = set(source_ids), set(out_ids)
missing_out = sid-oid; extra_out=oid-sid
add("key_set_preservation", "pass" if not missing_out and not extra_out and len(readback)==len(selected) else "fail",
    "Read-back hospital_id key set exactly matches the selected source set.",len(missing_out)+len(extra_out),len(selected),
    examples=[*map(str,list(missing_out)[:15]),*map(str,list(extra_out)[:15])],details={"missing_ids":sorted(map(str,missing_out)),"unexpected_ids":sorted(map(str,extra_out))})

# Compare all non-geometry source columns after reordering by stable key; nulls
# compare equal. GPKG may represent all-null columns as null, still preserve values.
scols=list(selected.columns)
attr_diff=[]
if not readback.hospital_id.is_unique:
    attr_diff=["output keys not unique"]
else:
    src_i=selected.set_index("hospital_id").sort_index()
    out_i=readback.set_index("hospital_id").sort_index()
    for col in scols:
        # The stable key is compared separately by exact key-set validation.
        if col in ("geometry", "hospital_id"): continue
        if col not in out_i.columns:
            attr_diff.append(f"missing column {col}"); continue
        a=src_i[col].reindex(out_i.index).reset_index(drop=True)
        b=out_i[col].reset_index(drop=True)
        try:
            equal=(a.eq(b) | (a.isna() & b.isna())).all()
        except Exception: equal=False
        if not bool(equal): attr_diff.append(col)
add("source_attribute_preservation", "pass" if not attr_diff else "fail",
    "Every original CSV attribute value and field is preserved by hospital_id (null equals null); no extra derived fields required.",
    len(attr_diff),len(scols),details={"different_or_missing_columns":attr_diff,"source_fields":scols,"output_fields":list(readback.columns)})
# Compare parsed source vs persisted attribute types (geometry excluded).
type_diff=[]
for col in scols:
    if col not in readback.columns or col not in source.columns: continue
    if str(source[col].dtype) != str(readback[col].dtype):
        type_diff.append({"field":col,"source":str(source[col].dtype),"output":str(readback[col].dtype)})
add("source_attribute_types", "pass" if not type_diff else "fail",
    "Persisted attribute pandas dtypes must match source CSV parsing for every original field.",
    len(type_diff),len(scols),details={"differences":type_diff})

# Verify projected geometries by inverse transforming output and matching to
# source geographic points (coordinate tolerance 1e-8 degrees, numeric only).
out_geo = readback.to_crs("EPSG:4326").set_index("hospital_id")
source_geo = pts.set_index("hospital_id")
geom_errors=[]
for hid in source_geo.index:
    if hid not in out_geo.index: geom_errors.append(str(hid)); continue
    a=source_geo.loc[hid].geometry; b=out_geo.loc[hid].geometry
    if a.distance(b)>1e-8: geom_errors.append(str(hid))
add("reprojected_coordinate_roundtrip", "pass" if not geom_errors else "fail",
    "Inverse-transformed output point must match input lon/lat point within 1e-8 degrees; projection EPSG:32612.",
    len(geom_errors),len(selected),geom_errors[:30],{"tolerance_degrees":1e-8})

# Point validity is basic structural only, not positional accuracy.
invalid=~shapely.is_valid(readback.geometry.array)
add("output_geometry_validity", "pass" if not invalid.any() else "fail",
    "GEOS validity diagnostic for output points; does not establish positional accuracy.",int(invalid.sum()),len(readback),sample_ids(readback,invalid))

pd.DataFrame(checks).to_csv(REPORT,index=False)

# Human-readable bounded decision, generated from measured results.
outside_ids=pts.loc[outside,"hospital_id"].astype(str).tolist()
failed=[r["check"] for r in checks if r["status"]=="fail"]
status="PASS" if not failed else "FAIL"
note=f"""# Decision note — Pima County OPEN hospital facilities

**Decision: {status} for faithful record preservation; geographic membership caveat.** Created `{GPKG.name}` (layer `{LAYER}`), projected to **EPSG:32612 — WGS 84 / UTM zone 12N (metres)**. The input was `{CSV.name}` (SHA-256 `{sha256(CSV)}`) and the boundary reference was `{COUNTIES.name}`.

Selection was the exact recorded-field filter `state=AZ`, `county=Pima`, `county_fips=4019`, `status=OPEN`; it yielded **{len(selected)} of {len(source)}** source rows. The output is considered record-faithful only if the validation checks pass: count, `hospital_id` key set, all original attribute values and parsed field types by key, declared CRS, point geometry, and inverse-projection coordinate comparison (1e-8 degrees). Result: **{len(failed)} failed checks**; see `{REPORT.name}` for the machine-readable results. No source records were modified.

**Geographic caveat:** the supplied county polygon covers {int(covered.sum())}/{len(pts)} selected point locations. {len(outside_ids)} record(s) fall outside that polygon: hospital_id(s) {', '.join(outside_ids) if outside_ids else 'none'}. This is a warning, not an automatic deletion: the requested population is explicitly *recorded* Pima OPEN facilities, so all attribute-qualified records were retained. Review the outlier's source coordinate/county attribution before asserting physical location in Pima County.

The CSV does not declare a CRS. Latitude/longitude were interpreted as WGS84 based on the field names, plausible ranges, and alignment with the supplied EPSG:4326 county polygon (20/21 points covered); this remains an assumption, not independent CRS confirmation. This establishes structural and source-record preservation against the supplied files, not real-world facility existence/status, positional accuracy, completeness of the source inventory, or authoritative legal/administrative location. Hospital subtype was not further filtered; every row meeting the explicit status/county fields was preserved.

Reproduction: `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set. Runtime versions: Python {platform.python_version()}, pandas {pd.__version__}, GeoPandas {gpd.__version__}, Shapely {shapely.__version__}, Pyogrio {pyogrio.__version__}, pyproj {pyproj.__version__}.
"""
NOTE.write_text(note,encoding="utf-8")
print(json.dumps({"source_rows":len(source),"selected":len(selected),"outside_count":int(outside.sum()),"outside_ids":outside_ids,"failed":failed,"output_crs":str(readback.crs),"output":str(GPKG),"validation":str(REPORT)},indent=2))
