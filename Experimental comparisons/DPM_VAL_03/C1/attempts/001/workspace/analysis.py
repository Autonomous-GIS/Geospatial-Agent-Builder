#!/usr/bin/env python3
"""Create and audit the projected OPEN Pima County hospital point layer.
Inputs are read-only. Outputs are written to AGENT_WORKSPACE (or this script's folder).
"""
from pathlib import Path
import os, hashlib, json, platform
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
import pyproj

DATA = Path(os.environ.get("AGENT_DATA_DIR", Path(__file__).resolve().parents[1] / "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
CSV = DATA / "hospitals.csv"
COUNTIES = DATA / "counties.geojson"
GPKG = OUT / "validated_facilities.gpkg"
REPORT = OUT / "validation.csv"
TARGET = "EPSG:26912"  # NAD83 / UTM zone 12N; metres, suitable for Pima County.


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def same_value(a, b):
    if pd.isna(a) and pd.isna(b):
        return True
    if isinstance(a, (float, np.floating)) or isinstance(b, (float, np.floating)):
        try:
            return float(a) == float(b)
        except (TypeError, ValueError):
            return False
    return a == b

results = []
def add(test_id, dataset, rule, status, failures=0, severity="error", ids="", parameters="", details=""):
    results.append(dict(test_id=test_id, dataset=dataset, rule=rule, status=status,
                        failure_count=int(failures), severity=severity, feature_ids=ids,
                        parameters=parameters, details=details))

# Inventory and source selection
source = pd.read_csv(CSV)
expected = source.loc[
    source["state"].eq("AZ") & source["county"].eq("Pima") &
    source["county_fips"].eq(4019) & source["status"].eq("OPEN")
].copy()
add("SRC_FILTER", "hospitals.csv", "Select AZ / Pima / FIPS 04019 / status OPEN",
    "PASS" if len(expected) else "FAIL", 0 if len(expected) else 1,
    parameters="state=AZ; county=Pima; county_fips=4019; status=OPEN",
    details=f"{len(expected)} selected from {len(source)} source rows")
missing_xy = expected[["longitude", "latitude"]].isna().any(axis=1)
add("SRC_COORDS", "hospitals.csv", "Selected records have longitude and latitude",
    "PASS" if not missing_xy.any() else "FAIL", missing_xy.sum(),
    ids=";".join(map(str, expected.loc[missing_xy,"hospital_id"].tolist())),
    details="Source coordinate columns retained as attributes")
missing_ids = expected["hospital_id"].isna()
dup_ids = expected["hospital_id"].duplicated(keep=False)
ids_bad = expected.loc[missing_ids | dup_ids, "hospital_id"].astype(str).tolist()
add("SRC_KEY", "hospitals.csv", "hospital_id non-null and unique in selection",
    "PASS" if not (missing_ids | dup_ids).any() else "FAIL", (missing_ids | dup_ids).sum(),
    ids=";".join(ids_bad), details=f"selected={len(expected)}; unique={expected.hospital_id.nunique()}")

# Locate correct county boundary using Census GEOID. Input declares CRS84 (lon/lat).
counties = gpd.read_file(COUNTIES)
if counties.crs is None:
    raise ValueError("County boundary CRS missing; refusing to guess")
county_rows = counties.loc[counties["GEOID"].astype(str).eq("04019")]
if len(county_rows) != 1:
    raise ValueError(f"Expected one GEOID 04019 boundary, found {len(county_rows)}")
pima = county_rows.to_crs(TARGET).geometry.iloc[0]
if not pima.is_valid:
    raise ValueError("Pima county boundary is invalid")

# Construct from known source CRS; never alter source coordinate fields.
source_gdf = gpd.GeoDataFrame(expected.copy(), geometry=gpd.points_from_xy(
    expected.longitude, expected.latitude), crs="EPSG:4326")
projected = source_gdf.to_crs(TARGET)
projected.to_file(GPKG, layer="facilities", driver="GPKG", index=False)

# Reopen actual deliverable, then compare attributes and geometry to source.
out = gpd.read_file(GPKG, layer="facilities")
add("OUT_COUNT", "validated_facilities.gpkg", "Output row count equals selected source count",
    "PASS" if len(out)==len(expected) else "FAIL", abs(len(out)-len(expected)),
    details=f"selected={len(expected)}; output={len(out)}")
add("OUT_CRS", "validated_facilities.gpkg", "Output CRS is EPSG:26912 (metres)",
    "PASS" if out.crs and out.crs.to_epsg()==26912 else "FAIL",
    0 if out.crs and out.crs.to_epsg()==26912 else 1,
    parameters=f"expected={TARGET}", details=f"actual={out.crs}")
add("OUT_GEOM", "validated_facilities.gpkg", "All output geometries are non-null, non-empty Points",
    "PASS" if out.geometry.notna().all() and (~out.geometry.is_empty).all() and out.geom_type.eq("Point").all() else "FAIL",
    int((out.geometry.isna() | out.geometry.is_empty | ~out.geom_type.eq("Point")).sum()),
    details="Expected geometry type Point")

source_cols = list(source.columns)
missing_cols = [c for c in source_cols if c not in out.columns]
extra_cols = [c for c in out.columns if c not in source_cols + [out.geometry.name]]
attribute_bad = []
if not missing_cols and "hospital_id" in out.columns:
    src_idx = expected.set_index("hospital_id", drop=False)
    out_idx = out.set_index("hospital_id", drop=False)
    if set(src_idx.index) != set(out_idx.index) or out_idx.index.has_duplicates:
        attribute_bad.extend([str(i) for i in set(src_idx.index).symmetric_difference(set(out_idx.index))])
    else:
        for hid in src_idx.index:
            for col in source_cols:
                if not same_value(src_idx.loc[hid, col], out_idx.loc[hid, col]):
                    attribute_bad.append(str(hid)); break
attr_fail = bool(attribute_bad or missing_cols or extra_cols)
add("ATTR_PRESERVE", "hospitals.csv -> validated_facilities.gpkg",
    "Every selected source attribute and value is preserved by hospital_id; no unexpected fields",
    "FAIL" if attr_fail else "PASS", len(set(attribute_bad)) + len(missing_cols) + len(extra_cols),
    ids=";".join(sorted(set(attribute_bad))),
    details=f"missing fields={missing_cols}; unexpected fields={extra_cols}; value-mismatch IDs={sorted(set(attribute_bad))}")

# Independent coordinate check: inverse transform output XY and compare to source lon/lat.
back = out.to_crs("EPSG:4326")
source_lookup = expected.set_index("hospital_id")
coord_err = {}
geom_err_m = {}
for _, row in out.iterrows():
    hid = row.hospital_id
    original = source_lookup.loc[hid]
    geom = row.geometry
    bgeom = back.loc[back.hospital_id.eq(hid)].geometry.iloc[0]
    coord_err[hid] = max(abs(bgeom.x-float(original.longitude)), abs(bgeom.y-float(original.latitude)))
    expected_geom = projected.loc[projected.hospital_id.eq(hid)].geometry.iloc[0]
    geom_err_m[hid] = geom.distance(expected_geom)
coord_limit = 1e-8 # degrees, solely numeric round-trip tolerance
xy_bad = [str(k) for k,v in coord_err.items() if v > coord_limit]
geom_bad = [str(k) for k,v in geom_err_m.items() if v > 0.001]
add("COORD_ROUNDTRIP", "validated_facilities.gpkg", "Inverse-projected geometry matches supplied lon/lat",
    "PASS" if not xy_bad else "FAIL", len(xy_bad), ids=";".join(xy_bad),
    parameters=f"max absolute coordinate error <= {coord_limit} degrees",
    details=f"max observed error={max(coord_err.values(), default=0):.12g} degrees")
add("PROJECTED_GEOM", "validated_facilities.gpkg", "Output XY matches reprojection of source points",
    "PASS" if not geom_bad else "FAIL", len(geom_bad), ids=";".join(geom_bad),
    parameters="max point displacement <= 0.001 m", details=f"max observed displacement={max(geom_err_m.values(), default=0):.12g} m")

# Relationship: all locations should lie within/on the stated county boundary.
within = out.geometry.apply(lambda g: pima.covers(g) if g is not None and not g.is_empty else False)
outside_ids = out.loc[~within, "hospital_id"].astype(str).tolist()
outside_distances = {str(row.hospital_id): pima.distance(row.geometry) for _, row in out.loc[~within].iterrows()}
add("PIMA_LOCATION", "validated_facilities.gpkg + counties.geojson",
    "Each selected point is covered by Pima County GEOID 04019 boundary",
    "PASS" if not outside_ids else "FAIL", len(outside_ids), ids=";".join(outside_ids),
    parameters=f"boundary reprojected to {TARGET}; covers includes boundary points",
    details=f"boundary CRS={counties.crs}; boundary invalidity checked before reprojection; outside distances (m)={outside_distances}")

# One auditable row per selected record, combining key preservation and coordinate/location checks.
for hid in expected.hospital_id:
    ok = str(hid) not in set(attribute_bad) and str(hid) not in set(xy_bad) and str(hid) not in set(geom_bad) and str(hid) not in set(outside_ids)
    add("FACILITY_RECORD", "validated_facilities.gpkg", "Record preserves source values and location; lies in Pima County",
        "PASS" if ok else "FAIL", 0 if ok else 1, ids=str(hid),
        parameters="attributes exact by hospital_id; inverse coordinate tolerance 1e-8 degrees; county covers",
        details=f"name={source_lookup.loc[hid,'name']}; max inverse error={coord_err.get(hid,float('nan')):.12g} degrees; county_covered={bool(out.loc[out.hospital_id.eq(hid)].geometry.apply(pima.covers).iloc[0])}; county_boundary_distance_m={outside_distances.get(str(hid),0):.3f}" )

# Provenance/inventory information recorded as informational report rows.
add("PROVENANCE", "inputs", "Input fingerprints and software versions for reproducibility", "PASS", 0, "info",
    parameters=f"pandas={pd.__version__}; geopandas={gpd.__version__}; shapely={shapely.__version__}; pyproj={pyproj.__version__}; python={platform.python_version()}",
    details=f"hospitals.csv sha256={sha256(CSV)}; counties.geojson sha256={sha256(COUNTIES)}")
pd.DataFrame(results).to_csv(REPORT, index=False)
print(f"Wrote {GPKG} ({len(out)} features), {REPORT} ({len(results)} checks/records)")
print(f"Selection: {len(expected)}; all validation failures: {sum(r['failure_count'] for r in results if r['severity']=='error')}")
