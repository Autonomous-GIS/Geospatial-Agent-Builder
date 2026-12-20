#!/usr/bin/env python3
"""Offline scientific preflight for candidate GIS benchmark datasets.

Reports technical evidence and unresolved scientific issues. It never marks a
source or an agent's benchmark pack as accepted and never changes input files.

Usage (from repository root):
  python 'Agent-builder/Benchmark/validate_datasets.py' --check-deps
  python 'Agent-builder/Benchmark/validate_datasets.py'
  python 'Agent-builder/Benchmark/validate_datasets.py' --source N01 --source F02
  python 'Agent-builder/Benchmark/validate_datasets.py' self-test

This is intentionally separate from download_datasets.py: byte checks establish
file integrity; geographic semantics and task suitability require expert review.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from download_datasets import PACKS, SOURCES  # catalog only, no network requests

# Required for inspecting all installed local formats. Dependencies are imported
# lazily so --check-deps and useful diagnostics work without them.
CORE_DEPENDENCIES = ("pandas", "geopandas", "pyogrio", "shapely", "pyproj", "rasterio")
MAX_SAMPLE_FEATURES = 25000
MAX_SAMPLE_TABULAR = 50000
NYC_BOUNDS = (-74.3, 40.45, -73.65, 41.0)
LANCASTER_BOUNDS = (-76.8, 39.6, -75.7, 40.5)


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_deps():
    missing = []
    for name in CORE_DEPENDENCIES:
        try:
            __import__(name)
        except ImportError:
            missing.append(name)
    return missing


def check_safe_file(root: Path, relative: str):
    """Don't read paths outside local data root or follow symlinked files."""
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts or not candidate.parts:
        raise ValueError("Unsafe relative input path")
    file = root.joinpath(*candidate.parts)
    if file.is_symlink() or not file.resolve().is_relative_to(root.resolve()) or not file.is_file():
        raise ValueError("Manifest file is missing, linked, or outside data root")
    return file


def warning(report: dict, code: str, message: str, *, blocking=False):
    report["issues"].append({"code": code, "severity": "blocker" if blocking else "review", "detail": message})
    if blocking:
        report["technical_status"] = "blocked"


def colnames(df):
    return {str(c).lower(): str(c) for c in df.columns}


def match_col(df, *names):
    cols = colnames(df)
    for name in names:
        if name.lower() in cols:
            return cols[name.lower()]
    return None


def scalar_or_none(value):
    if value is None:
        return None
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError, OverflowError):
        return None


def finite_bounds(bounds):
    try:
        b = [float(x) for x in bounds]
        if len(b) != 4 or not all(math.isfinite(x) for x in b):
            return None
        return [round(x, 7) for x in b]
    except (TypeError, ValueError):
        return None


def overlaps(a, b):
    return bool(a and b and a[0] <= b[2] and a[2] >= b[0] and a[1] <= b[3] and a[3] >= b[1])


def quick_text_table(path, *, member=None, limit=MAX_SAMPLE_TABULAR):
    """Read the first rows of CSV without loading all records into memory."""
    import pandas as pd
    if member:
        with zipfile.ZipFile(path) as archive, archive.open(member) as stream:
            df = pd.read_csv(stream, nrows=limit, dtype=str, low_memory=False, encoding="utf-8-sig", on_bad_lines="error")
    else:
        df = pd.read_csv(path, nrows=limit, dtype=str, low_memory=False, encoding="utf-8-sig", on_bad_lines="error")
    return df


def read_rdb(path, limit=MAX_SAMPLE_TABULAR):
    import pandas as pd
    # USGS NWIS RDB: comment headers and an RDB field-width row after names.
    lines = [line for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    if len(lines) < 3:
        raise ValueError("RDB contains no observations")
    head = lines[0].split("\t")
    if any("\t" in name for name in head) or "datetime" not in head and "dateTime" not in head:
        # Some USGS daily-values files use dateTime; use robust case match.
        if not any(x.lower() in ("datetime", "date") for x in head):
            raise ValueError("RDB missing observation date field")
    data = "\n".join([lines[0]] + lines[2:limit + 2])
    return pd.read_csv(io.StringIO(data), sep="\t", dtype=str, low_memory=False)


def sample_vector(path: Path, *, member=None):
    """Read spatial metadata for all records; scan up to limit geometries."""
    import pyogrio
    import geopandas as gpd
    p = str(path)
    if path.suffix.lower() == ".zip":
        p = f"/vsizip/{path.as_posix()}"
        if member is not None:
            p = f"{p}/{member}"
    info = pyogrio.read_info(p)
    count = int(info.get("features") or 0)
    # Preserve the full-file extent from GDAL, not the partial sample extent.
    bounds = finite_bounds(info.get("total_bounds"))
    if count < 1:
        raise ValueError("Spatial layer reports no features")
    n = min(count, MAX_SAMPLE_FEATURES)
    frame = gpd.read_file(p, rows=n)
    crs = frame.crs
    if crs is None:
        raise ValueError("Spatial layer has no declared CRS")
    if frame.empty:
        raise ValueError("Spatial file sample is empty")
    types = dict(Counter(frame.geometry.geom_type.dropna().astype(str)))
    invalid = int((~frame.geometry.is_valid).sum())
    empty = int((frame.geometry.isna() | frame.geometry.is_empty.fillna(False)).sum())
    metadata = {
        "features_reported": count,
        "sampled_features": int(len(frame)),
        "sample_is_complete": len(frame) == count,
        "crs": crs.to_string(),
        "geometry_types_in_sample": types,
        "invalid_geometries_in_sample": invalid,
        "null_or_empty_geometries_in_sample": empty,
        "source_extent_native_crs": bounds,
        "fields": [str(c) for c in frame.columns][:100],
    }
    try:
        if bounds:
            # Project the whole native extent envelope approximately; could
            # enlarge at high latitudes. Only used for geographic preflight.
            from rasterio.warp import transform_bounds
            w = transform_bounds(crs, "EPSG:4326", *bounds, densify_pts=21)
            metadata["approx_extent_wgs84"] = finite_bounds(w)
    except Exception as exc:
        metadata["extent_transform_note"] = f"Extent conversion unavailable: {type(exc).__name__}"
    return metadata, frame


def table_quality_metrics(df):
    """Summaries only; never persist raw rows or hidden reference calculations."""
    import pandas as pd
    m = {}
    for field in ("GEOID", "locationid", "location_id", "tractfips"):
        col=match_col(df,field)
        if col:
            values = df[col].astype("string").str.strip()
            m["geographic_key_check"] = {
                "field":col,
                "nonempty_rows_in_sample": int((values.notna() & (values != "")).sum()),
                "duplicate_keys_in_sample":int(values.dropna().duplicated().sum()),
                "lengths_in_sample":dict(Counter(values.dropna().str.len().astype(int)))
            }
            break
    for field in ("B01001_001E", "P1_001N"):
        col=match_col(df,field)
        if col:
            vals = pd.to_numeric(df[col],errors="coerce")
            m["population_value_check"] = {
                "field":col,
                "numeric_rows_in_sample":int(vals.notna().sum()),
                "negative_values_in_sample":int((vals < 0).sum()),
                "zero_values_in_sample":int((vals == 0).sum())
            }
            break
    cols = [match_col(df,k) for k in ("state","county","tract")]
    if all(cols):
        geo = df[cols].fillna("").astype(str).agg("".join,axis=1)
        m["tract_id_check"] = {
            "valid_11_digit_ids_in_sample":int(geo.str.fullmatch(r"\d{11}").sum()),
            "duplicates_in_sample":int(geo.duplicated().sum()),
            "sample_rows":len(df)
        }
    return m


def epa_pm25_summary(zip_path, member):
    """Count distinct PM2.5 site locations, not rows or duplicate POCs."""
    total = 0
    monitors = set()
    pm25 = 0
    region = {"36","34","42"}
    valid_region = 0
    with zipfile.ZipFile(zip_path) as z, z.open(member) as raw:
        text = io.TextIOWrapper(raw,encoding="utf-8-sig",errors="replace",newline="")
        reader = csv.DictReader(text)
        fields = {x.lower():x for x in (reader.fieldnames or [])}
        required=("parameter code","state code","county code","site num")
        if not all(k in fields for k in required):
            return {"epa_pm25_note":"Cannot count monitors: expected site/parameter fields absent."}
        for row in reader:
            total += 1
            try:
                code=int(str(row.get(fields["parameter code"],"")).strip())
            except (TypeError,ValueError):
                continue
            if code != 88101:
                continue
            pm25 += 1
            state=str(row.get(fields["state code"],"")).strip().zfill(2)
            if state not in region:
                continue
            valid_region += 1
            county=str(row.get(fields["county code"],"")).strip().zfill(3)
            site=str(row.get(fields["site num"],"")).strip().zfill(4)
            if county and site:
                monitors.add((state,county,site))
    return {"epa_all_rows":total,"epa_pm25_rows":pm25,
            "epa_pm25_region_rows":valid_region,
            "epa_pm25_distinct_panjny_sites":len(monitors),
            "epa_pm25_note":"Candidate site count only; annual validity/coverage and measurement comparability remain unverified."}


def inspect_file(path, report):
    suffix = path.suffix.lower()
    meta = {"format": suffix.lstrip("."), "filename": path.name}
    if suffix in (".geojson", ".gpkg", ".shp", ".parquet", ".tif", ".tiff"):
        if suffix in (".tif", ".tiff"):
            import rasterio
            with rasterio.open(path) as ds:
                if not ds.crs:
                    raise ValueError("Raster CRS is absent")
                meta.update(width=ds.width, height=ds.height, bands=ds.count,
                            crs=ds.crs.to_string(), nodata=ds.nodata,
                            bounds_native=list(ds.bounds), sample_is_complete=False)
            warning(report,"raster_quality","Raster resolution, units, NoData, reflectance scaling and temporal quality need domain review.")
        else:
            vector, _frame = sample_vector(path)
            meta.update(vector)
        return meta
    if suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            bad = z.testzip()
            if bad:
                raise ValueError(f"ZIP CRC failure: {bad}")
            names = [i.filename for i in z.infolist() if not i.is_dir()]
        meta["archive_members"] = names[:40]
        shapes = [n for n in names if n.lower().endswith(".shp") and not n.startswith("__MACOSX/")]
        tables = [n for n in names if n.lower().endswith(".csv")]
        if len(shapes) == 1:
            v, _frame = sample_vector(path, member=shapes[0])
            meta.update(v)
            meta["selected_archive_member"] = shapes[0]
        elif len(shapes) > 1:
            warning(report,"ambiguous_archive","Multiple shapefiles in archive; select an intended layer before GIS use.")
            meta["spatial_members"] = shapes[:30]
        elif tables:
            frame = quick_text_table(path, member=tables[0])
            meta.update(sample_rows=len(frame), fields=list(map(str, frame.columns)),
                        selected_archive_member=tables[0])
            meta.update(table_quality_metrics(frame))
            if path.name == "annual_conc_by_monitor_2024.zip":
                meta.update(epa_pm25_summary(path, tables[0]))
        else:
            warning(report,"uninspected_archive","Archive has no directly inspected shapefile or CSV; GIS content remains unverified.")
        return meta
    if suffix == ".csv":
        df = quick_text_table(path)
        if df.empty:
            raise ValueError("CSV has no records")
        meta.update(sample_rows=len(df), sample_is_complete=False,
                    fields=list(map(str, df.columns)))
        meta.update(table_quality_metrics(df))
        return meta
    if suffix == ".rdb":
        df = read_rdb(path)
        meta.update(sample_rows=len(df), fields=list(map(str, df.columns)))
        date_col = match_col(df, "datetime", "dateTime", "date")
        if date_col:
            dates = [v for v in df[date_col].dropna().astype(str) if re.fullmatch(r"\d{4}-\d{2}-\d{2}",v)]
            meta["observation_date_range_in_sample"] = [min(dates),max(dates)] if dates else None
        return meta
    raise ValueError(f"Unsupported file format: {suffix}")


def source_rules(sid: str, report: dict):
    """Source-specific semantic audits based on the frozen benchmark plan."""
    files = report["files"]
    fields = {str(c).lower() for f in files for c in f.get("fields", [])}
    if sid == "N01":
        fc = [f for f in files if "features_reported" in f]
        if not fc or sum(f["features_reported"] for f in fc) < 100:
            warning(report,"nta_coverage","NTA polygons absent or unexpectedly sparse.",blocking=True)
        if not any("nta" in k for k in fields):
            warning(report,"nta_identity","Cannot identify an NTA code/name field.",blocking=True)
    elif sid == "N02":
        warning(report,"park_eligibility","NYC Parks records represent properties/acquisitions; public accessibility and overlapping geometry are not established.")
    elif sid == "N03":
        warning(report,"school_sites","Check whether school points represent campuses or schools, duplicates, and year represented.")
    elif sid == "N04":
        warning(report,"facility_sites","FacDB records may represent multiple programs per site; verify eligibility and unique facility/site identities.")
    elif sid == "F01":
        if len(files) != 3:
            warning(report,"tract_files","Expected NY, PA, NJ TIGER 2024 tract snapshots.",blocking=True)
        if "geoid" not in fields:
            warning(report,"tract_geoid","Missing Census tract GEOID attribute.",blocking=True)
        warning(report,"tract_vintage","TIGER 2024 tracts cannot be assumed equivalent to historical 2020/2021 polygons without checking boundary changes.")
    elif sid == "F02":
        if len(files) != 7:
            warning(report,"acs_counties","Expected seven fixed ACS county extracts.",blocking=True)
        required = {"state","county","tract","b01001_001e","b01001_001m"}
        if not required.issubset(fields):
            warning(report,"acs_schema",f"Missing ACS identifiers or population/MOE fields: {sorted(required - fields)}",blocking=True)
        for file in files:
            qa=file.get("tract_id_check")
            if qa and (qa["valid_11_digit_ids_in_sample"] != qa["sample_rows"] or qa["duplicates_in_sample"]):
                warning(report,"acs_geoid",f"{file['filename']}: invalid or duplicated state/county/tract identifier(s).",blocking=True)
            pop=file.get("population_value_check")
            if pop and pop["negative_values_in_sample"]:
                warning(report,"acs_population",f"{file['filename']}: {pop['negative_values_in_sample']} negative or special-code population estimates; interpret as invalid/missing.")
        warning(report,"acs_support","ACS 2020–2024 estimates include sampling uncertainty; tract-to-NTA conversion requires an explicit, audited crosswalk.")
    elif sid == "F03":
        if not {"state","county","tract","p1_001n"}.issubset(fields):
            warning(report,"decennial_schema","Missing 2020 tract geography or total-population fields.",blocking=True)
        for file in files:
            qa=file.get("tract_id_check")
            if qa and (qa["valid_11_digit_ids_in_sample"] != qa["sample_rows"] or qa["duplicates_in_sample"]):
                warning(report,"decennial_geoid",f"{file['filename']}: invalid or duplicated tract ID(s).",blocking=True)
        warning(report,"population_proxy","2020 resident counts are a proxy for 2021 Ida exposure, not people known to have been present during the event.")
    elif sid == "H03":
        if not files or not any(any(x in str(k).lower() for x in ("datetime","date")) for k in files[0].get("fields", [])):
            warning(report,"usgs_dates","No recognizable RDB observation date column.",blocking=True)
        if not any("00060" in k for k in fields):
            warning(report,"usgs_discharge","USGS discharge parameter 00060 not found.",blocking=True)
        warning(report,"gauge_units","Check discharge units (typically ft3/s), missing days, statistic code and 2021 event dates; no instantaneous hydrograph implied.")
    elif sid == "L01":
        warning(report,"historical_schools","Filter to Lancaster County FIPS 42071 and verify 2020–21 school operating status and coordinate completeness.")
    elif sid == "M01":
        if not {"parameter code","state code","county code","site num"}.issubset(fields):
            warning(report,"epa_schema","EPA monitoring file lacks standard monitor identifiers/parameter fields.",blocking=True)
        sites=max((f.get("epa_pm25_distinct_panjny_sites",-1) for f in files),default=-1)
        if sites == 0:
            warning(report,"monitor_geography","No candidate 2024 PM2.5 sites found in NY, NJ or PA.",blocking=True)
        elif 0 < sites < 60:
            warning(report,"monitor_density",f"Only {sites} candidate PM2.5 sites found in the 3-state region; modeling task expected about 60 or more independent sites.")
        warning(report,"monitor_eligibility","Check valid 2024 annual completeness and independent monitoring locations; distinct site counts do not establish model-ready observations.")
    elif sid == "P01":
        for file in files:
            qa=file.get("geographic_key_check")
            if qa:
                if qa["duplicate_keys_in_sample"]:
                    warning(report,"places_duplicate_tracts",f"{file['filename']}: duplicate tract keys in sampled rows; investigate geography/version grain.",blocking=True)
                invalid_lengths=sum(int(count) for length,count in qa.get("lengths_in_sample",{}).items()
                                    if int(length)!=11)
                if invalid_lengths:
                    warning(report,"places_geoid_length",
                            f"{file['filename']}: {invalid_lengths} sampled geographic identifiers do not have 11 digits.",blocking=True)
                if qa["nonempty_rows_in_sample"] < file.get("sample_rows",0):
                    warning(report,"places_geoid_missing",
                            f"{file['filename']}: missing/blank tract identifiers in the inspected rows.",blocking=True)
            else:
                warning(report,"places_geoid_unchecked",f"{file['filename']}: tract identifier could not be inspected.",blocking=True)
        if not any("asthma" in f for f in fields):
            warning(report,"places_outcome","No asthma-related variable found in CDC PLACES snapshot.",blocking=True)
        if not any(x in fields for x in ("locationid", "location_id", "geoid", "tractfips")):
            warning(report,"places_geoid","Missing recognizable tract identifier for joining to Census geography.",blocking=True)
        warning(report,"modeled_health","PLACES values are modeled prevalence, not observed case counts or causal effects; compare geography vintages carefully.")

    # Geographic extent is metadata only; it cannot establish polygon or point
    # inclusion for individual task questions.
    if sid in {"N01", "N02", "N03"}:
        extents = [f.get("approx_extent_wgs84") for f in files if f.get("approx_extent_wgs84")]
        if extents and not any(overlaps(box, NYC_BOUNDS) for box in extents):
            warning(report,"outside_study_area","Downloaded vector extent does not overlap NYC.",blocking=True)
    if sid in {"N01", "N02", "N03", "F01", "L01"}:
        for file in files:
            if file.get("invalid_geometries_in_sample", 0):
                warning(report,"invalid_geometry",f"{file['filename']}: {file['invalid_geometries_in_sample']} invalid sampled geometries.",blocking=True)
            if file.get("null_or_empty_geometries_in_sample", 0):
                warning(report,"empty_geometry",f"{file['filename']}: {file['null_or_empty_geometries_in_sample']} empty sampled geometries.",blocking=True)
            if not file.get("sample_is_complete", True):
                warning(report,"sample_only",f"{file['filename']}: geometry sampled, not comprehensively validated.")


def validate_one(root: Path, sid: str, entry: dict, *, inspect_contents=True):
    out = {"id":sid,"title":SOURCES[sid]["title"],"download_status":entry.get("status","not_started"),
           "technical_status":"not_available", "benchmark_accepted":False, "files":[],"issues":[]}
    records = entry.get("files", [])
    if not inspect_contents:
        out["technical_status"] = "not_examined"
        return out
    if not records:
        warning(out,"data_missing",f"No local downloaded files; source status={out['download_status']}",blocking=True)
        return out
    out["technical_status"] = "checked"
    for rec in records:
        rel = rec.get("relative_path", "")
        fmeta = {"filename":rec.get("name") or Path(rel).name, "relative_path":rel}
        out["files"].append(fmeta)
        try:
            p = check_safe_file(root, rel)
            size = p.stat().st_size
            fmeta["bytes"] = size
            if size != rec.get("bytes") or sha256(p) != rec.get("sha256"):
                warning(out,"checksum",f"{rel}: bytes/checksum differ from the downloaded manifest.",blocking=True)
                continue
            meta = inspect_file(p, out)
            fmeta.update(meta)
            if not rec.get("source_url"):
                warning(out,"provenance",f"{rel}: no original URL recorded.")
        except Exception as exc:
            warning(out,"cannot_inspect",f"{rel}: {type(exc).__name__}: {str(exc)[:240]}",blocking=True)
    if out["technical_status"] != "blocked":
        source_rules(sid, out)
    if out["technical_status"] == "checked":
        # 'checked' means only this instrument's checks passed.
        out["technical_status"] = "technical_screen_passed"
    return out


def evaluate_packs(results: dict):
    out = {}
    for pack, ids in PACKS.items():
        missing = [s for s in ids if results[s]["technical_status"] != "technical_screen_passed"]
        out[pack] = {"candidate_sources": ids, "missing_or_blocked": missing,
                     "all_sources_technically_screened":not missing,
                     "benchmark_accepted":False,
                     "note":"Source checks do not establish task data-pack readiness or independent reference solutions."}
    return out


def report_markdown(result: dict):
    lines = ["# GIS benchmark dataset preflight", "", f"Generated (UTC): {result['created_utc']}", "",
             "**No source or benchmark pack is automatically accepted.** Technical checks are distinct from",
             "scientific eligibility, temporal comparability, privacy/license review, prepared task inputs and reference answers.", "",
             "| Source | Download status | Technical screen | Review issues |",
             "|---|---|---|---:|"]
    for sid, r in result["sources"].items():
        issues = len(r["issues"])
        lines.append(f"| {sid} | {r['download_status']} | {r['technical_status']} | {issues} |")
    lines.extend(["", "## Agent data packages", "", "| Pack | Missing/blocked candidate sources | Ready? |", "|---|---|---|"])
    for pack,r in result["packs"].items():
        missing = ", ".join(r["missing_or_blocked"]) or "None in technical screen"
        lines.append(f"| {pack} | {missing} | No — scientific review outstanding |")
    lines.extend(["", "## Findings needing attention", ""])
    for sid,r in result["sources"].items():
        if not r["issues"]:
            continue
        lines.append(f"### {sid} — {r['title']}")
        for issue in r["issues"]:
            lines.append(f"- **{issue['severity']} / {issue['code']}:** {issue['detail']}")
        lines.append("")
    lines.extend(["## Scientific acceptance steps", "",
       "1. Check real field semantics, geometry/support, temporal coverage and sample size for each task.",
       "2. Reconcile GEOID/geography vintages; do not infer successful spatial joins from common column names.",
       "3. Prepare frozen, task-specific input packs and independent reference calculations.",
       "4. Pilot one question per agent, then approve or revise benchmark inputs with documented changes.", ""])
    return "\n".join(lines)


def build_report(root: Path, selected=None):
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise ValueError(f"No dataset manifest found at {manifest_path}; run downloader first.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = manifest.get("sources", {})
    if not isinstance(entries, dict):
        raise ValueError("Manifest source mapping is malformed")
    selected = set(selected or SOURCES)
    results = {sid:validate_one(root,sid,entries.get(sid,{}),inspect_contents=sid in selected)
               for sid in SOURCES}
    return {"schema_version":1,"created_utc":timestamp(),"manifest_path":str(manifest_path),
            "source_results":len(selected),"sources":results,"packs":evaluate_packs(results),
            "benchmark_accepted":False}


def test_suite():
    class Tests(unittest.TestCase):
        def test_catalog(self):
            self.assertEqual(len(SOURCES),22)
            self.assertEqual(len(PACKS),10)
        def test_safety(self):
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                (root/"ok.csv").write_text("key\n1\n")
                self.assertEqual(check_safe_file(root,"ok.csv"),root/"ok.csv")
                with self.assertRaises(ValueError):check_safe_file(root,"../outside.csv")
                with self.assertRaises(ValueError):check_safe_file(root,"/tmp/outside.csv")
        def test_bounds(self):
            self.assertTrue(overlaps(NYC_BOUNDS,(-74.01,40.5,-73.9,40.9)))
            self.assertFalse(overlaps(NYC_BOUNDS,LANCASTER_BOUNDS))
        def test_missing(self):
            x=validate_one(Path("/tmp"),"E01",{})
            self.assertFalse(x["benchmark_accepted"])
            self.assertEqual(x["technical_status"],"blocked")
        def test_checksum_rejected(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                p=root/"file.csv";p.write_text("a\n1\n")
                entry={"status":"downloaded_unreviewed","files":[{"relative_path":"file.csv","sha256":"wrong","bytes":4}]}
                x=validate_one(root,"N04",entry)
                self.assertEqual(x["technical_status"],"blocked")
                self.assertIn("checksum",[n["code"] for n in x["issues"]])
        def test_csv_screen_and_semantic_caution(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                p=root/"f.csv";p.write_text("locationid,currentasthma_crudeprev\n36001000100,9.8\n")
                entry={"status":"downloaded_unreviewed","files":[{"relative_path":"f.csv","sha256":sha256(p),"bytes":p.stat().st_size,"source_url":"https://example.org/"}]}
                x=validate_one(root,"P01",entry)
                self.assertEqual(x["technical_status"],"technical_screen_passed")
                self.assertFalse(x["benchmark_accepted"])
                self.assertIn("modeled_health",[n["code"] for n in x["issues"]])
        def test_places_tractfips_supported(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                p=root/"places.csv"
                p.write_text("tractfips,casthma_crudeprev\n36005000100,8.4\n36005000200,10.2\n")
                entry={"status":"downloaded_unreviewed","files":[{"relative_path":"places.csv",
                      "sha256":sha256(p),"bytes":p.stat().st_size,
                      "source_url":"https://data.cdc.gov/"}]}
                result=validate_one(root,"P01",entry)
                self.assertEqual(result["technical_status"],"technical_screen_passed")
                self.assertEqual(result["files"][0]["geographic_key_check"]["field"],"tractfips")
                self.assertNotIn("places_geoid",[issue["code"] for issue in result["issues"]])
                self.assertFalse(result["benchmark_accepted"])

        def test_places_rejects_invalid_tract_id(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                p=root/"places.csv"
                p.write_text("tractfips,casthma_crudeprev\n3600500010,8.4\n")
                entry={"status":"downloaded_unreviewed","files":[{"relative_path":"places.csv",
                      "sha256":sha256(p),"bytes":p.stat().st_size,
                      "source_url":"https://data.cdc.gov/"}]}
                result=validate_one(root,"P01",entry)
                self.assertEqual(result["technical_status"],"blocked")
                self.assertIn("places_geoid_length",[issue["code"] for issue in result["issues"]])

        def test_vector_zip_full_extent_and_sample(self):
            import geopandas as gpd
            from shapely.geometry import Polygon
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                gdf=gpd.GeoDataFrame({"NTA2020":["BK0101","BK0102"]}, geometry=[
                    Polygon([(-74,40.6),(-73.9,40.6),(-73.9,40.7),(-74,40.7)]),
                    Polygon([(-73.9,40.7),(-73.8,40.7),(-73.8,40.8),(-73.9,40.8)])],crs="EPSG:4326")
                gdf.to_file(root/"tracts.shp")
                with zipfile.ZipFile(root/"tracts.zip","w") as z:
                    for member in root.glob("tracts.*"):
                        if member.suffix != ".zip":z.write(member,member.name)
                meta=inspect_file(root/"tracts.zip",{"issues":[],"technical_status":"checked"})
                self.assertEqual(meta["features_reported"],2)
                self.assertEqual(meta["sampled_features"],2)
                self.assertEqual(meta["invalid_geometries_in_sample"],0)
                self.assertTrue(overlaps(meta["approx_extent_wgs84"],NYC_BOUNDS))

        def test_epa_monitor_count_not_duplicate_pocs(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                csvtext=("Parameter Code,State Code,County Code,Site Num,POC,Year\n"
                         "88101,42,071,0001,1,2024\n88101,42,071,0001,2,2024\n"
                         "88101,34,001,0003,1,2024\n88101,06,001,0005,1,2024\n"
                         "44201,42,071,0004,1,2024\n")
                with zipfile.ZipFile(root/"epa.zip","w") as z:z.writestr("epa.csv",csvtext)
                x=epa_pm25_summary(root/"epa.zip","epa.csv")
                self.assertEqual(x["epa_pm25_distinct_panjny_sites"],2)
                self.assertEqual(x["epa_pm25_region_rows"],3)

        def test_rdb_date_values(self):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/"h.rdb"
                p.write_text("# USGS\nagency_cd\tsite_no\tdatetime\t1123_00060_00003\n"
                             "5s\t15s\t20d\t14n\nUSGS\t01576500\t2021-08-01\t25\n")
                report={"technical_status":"checked","issues":[]}
                meta=inspect_file(p,report)
                self.assertEqual(meta["observation_date_range_in_sample"],
                                 ["2021-08-01","2021-08-01"])

        def test_selected_not_misreported_missing(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);(root/"manifest.json").write_text(json.dumps({"sources":{}}))
                result=build_report(root,selected=["N01"])
                self.assertEqual(result["sources"]["F02"]["technical_status"],"not_examined")
                self.assertIn("F02",result["packs"]["CART"]["missing_or_blocked"])

        def test_missing_pack(self):
            r={s:{"technical_status":"blocked"} for s in SOURCES}
            p=evaluate_packs(r)
            self.assertEqual(len(p),10)
            self.assertFalse(any(x["benchmark_accepted"] for x in p.values()))
        def test_reports(self):
            x={"created_utc":timestamp(),"sources":{s:{"download_status":"not_started","technical_status":"blocked","issues":[],"title":SOURCES[s]["title"]} for s in SOURCES},
                "packs":{p:{"missing_or_blocked":list(ids)} for p,ids in PACKS.items()}}
            self.assertIn("No — scientific review",report_markdown(x))
        def test_no_writes_to_inputs(self):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);p=root/"file.csv";p.write_text("x\n1\n")
                dig=sha256(p)
                entry={"status":"downloaded_unreviewed","files":[{"relative_path":"file.csv","sha256":dig,"bytes":p.stat().st_size}]}
                validate_one(root,"N04",entry)
                self.assertEqual(sha256(p),dig)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action",nargs="?",choices=("validate","self-test"),default="validate")
    ap.add_argument("--data",type=Path,default=SCRIPT_DIR/"data")
    ap.add_argument("--source",action="append",choices=sorted(SOURCES),default=[])
    ap.add_argument("--check-deps",action="store_true")
    args=ap.parse_args(argv)
    if args.check_deps:
        missing=check_deps()
        if missing:
            print("Missing GIS packages: "+", ".join(missing))
            print("Install: python -m pip install pandas geopandas pyogrio shapely pyproj rasterio")
            return 2
        print("Required GIS packages are installed.")
        return 0
    if args.action=="self-test":
        return 0 if test_suite() else 1
    missing=check_deps()
    if missing:
        print("Missing GIS packages: "+", ".join(missing),file=sys.stderr)
        print("Install: python -m pip install pandas geopandas pyogrio shapely pyproj rasterio",file=sys.stderr)
        return 2
    try:
        report=build_report(args.data,args.source)
    except Exception as exc:
        print(f"Validation could not start: {type(exc).__name__}: {exc}",file=sys.stderr)
        return 2
    (args.data).mkdir(parents=True,exist_ok=True)
    (args.data/"validation_report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (args.data/"validation_report.md").write_text(report_markdown(report),encoding="utf-8")
    for sid,r in report["sources"].items():
        if args.source and sid not in args.source:continue
        print(f"{sid:3} {r['technical_status']:<26} {r['download_status']:<28} {len(r['issues'])} issue(s)")
    print("\nReports:",args.data/"validation_report.md", "and validation_report.json")
    print("Technical screening is NOT scientific acceptance. No dataset or task pack has been approved.")
    return 0 if all(report["sources"][s]["technical_status"]!="blocked" for s in (args.source or SOURCES) if report["sources"][s]["download_status"] in {"downloaded_unreviewed","imported_unreviewed"}) else 1


if __name__=="__main__":
    raise SystemExit(main())