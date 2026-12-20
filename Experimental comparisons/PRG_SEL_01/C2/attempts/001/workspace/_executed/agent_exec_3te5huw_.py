import os, pathlib, json, textwrap
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
code=r'''#!/usr/bin/env python3
"""Aggregate Texas road segments by county GEOID from a GeoPackage.

Counts input line features (not unique named roads), sums planar line length
in Texas Centric Albers (EPSG:3083), and reports attribute nonblank rates.
Runs bounded batches; counties absent from the input are not synthesized.
"""
from __future__ import annotations
import argparse, json, os, resource, time
from collections import defaultdict
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio

ATTRIBUTES = ["LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code"]
KEY = "county_geoid"
ANALYSIS_CRS = "EPSG:3083"  # Texas Centric Albers, metres


def rss_peak_mb():
    # Linux reports KiB, macOS bytes.
    x = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return x / (1024 if os.name == "posix" else 1024**2)


def nonblank(series):
    s = series.astype("string")
    return s.notna() & s.str.strip().ne("")


def run(input_path: Path, output_csv: Path, profile_path: Path, batch_size: int):
    start = time.perf_counter()
    info = pyogrio.read_info(input_path, layer="roads")
    if info["crs"] is None:
        raise ValueError("Input CRS is unknown; refusing to measure lengths")
    required = {KEY, *ATTRIBUTES}
    absent = required.difference(info["fields"])
    if absent:
        raise ValueError(f"Required columns missing: {sorted(absent)}")
    if info["crs"] != "EPSG:4326":
        # The operation intentionally expects geographic input in WGS84;
        # do not guess or silently relabel an alternate CRS.
        raise ValueError(f"Expected source CRS EPSG:4326, found {info['crs']}")

    totals = defaultdict(lambda: {
        "road_count": 0, "length_m": 0.0, "length_missing_count": 0,
        **{f"{a}_complete": 0 for a in ATTRIBUTES},
    })
    n = int(info["features"])
    geom_missing = geom_empty = geom_invalid = unassigned_county = 0
    read_seconds = transform_seconds = aggregate_seconds = 0.0
    batch_count = 0
    for offset in range(0, n, batch_size):
        t = time.perf_counter()
        batch = pyogrio.read_dataframe(
            input_path, layer="roads", columns=[KEY, *ATTRIBUTES],
            use_arrow=True, skip_features=offset,
            max_features=min(batch_size, n-offset),
        )
        read_seconds += time.perf_counter() - t
        batch_count += 1
        t = time.perf_counter()
        # Geographic calculations are not used for length: project each
        # batch into a statewide metric CRS first.
        projected = batch.to_crs(ANALYSIS_CRS)
        lens = projected.geometry.length.to_numpy(dtype="float64")
        geom = batch.geometry
        missing = geom.isna().to_numpy()
        empty = geom.is_empty.to_numpy()
        invalid = (~missing & ~empty & ~geom.is_valid).to_numpy()
        transform_seconds += time.perf_counter() - t
        t = time.perf_counter()

        keys = batch[KEY].astype("string").str.strip()
        no_key = keys.isna() | keys.eq("")
        unassigned_county += int(no_key.sum())
        frame = pd.DataFrame({"key": keys, "length": lens,
                              "length_missing": missing | empty})
        for a in ATTRIBUTES:
            frame[a] = nonblank(batch[a]).to_numpy()
        # Group in-batch to keep Python-level work bounded.
        for key, grp in frame.loc[~no_key].groupby("key", sort=False):
            d = totals[str(key)]
            d["road_count"] += len(grp)
            good_lengths = grp.loc[~grp["length_missing"], "length"]
            d["length_m"] += float(good_lengths.sum())
            d["length_missing_count"] += int(grp["length_missing"].sum())
            for a in ATTRIBUTES:
                d[f"{a}_complete"] += int(grp[a].sum())
        geom_missing += int(missing.sum())
        geom_empty += int(empty.sum())
        geom_invalid += int(invalid.sum())
        aggregate_seconds += time.perf_counter() - t

    rows = []
    for county, d in sorted(totals.items()):
        count = d["road_count"]
        row = {"county_geoid": county, "road_count": count,
               "mapped_road_length_km": d["length_m"] / 1000.0,
               "length_missing_count": d["length_missing_count"]}
        for a in ATTRIBUTES:
            row[f"{a.lower()}_completeness_pct"] = 100.0 * d[f"{a}_complete"] / count if count else None
        all_cells = count * len(ATTRIBUTES)
        row["overall_attribute_completeness_pct"] = (
            100.0 * sum(d[f"{a}_complete"] for a in ATTRIBUTES) / all_cells if all_cells else None
        )
        rows.append(row)
    result = pd.DataFrame(rows)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_csv, index=False, float_format="%.6f")
    elapsed = time.perf_counter() - start
    profile = {
        "input": {"path": str(input_path), "layer": "roads", "driver": info["driver"],
                  "feature_count_metadata": n, "crs": info["crs"], "bounds": list(info["total_bounds"]),
                  "fields": list(info["fields"])},
        "operation": {
            "county_key": KEY,
            "road_count_definition": "Count of input line features assigned to county_geoid; not deduplicated by LINEARID.",
            "length_definition": "Sum of projected planar LineString lengths in kilometres, EPSG:3083 (Texas Centric Albers; metres); null/empty geometries excluded from length, retained in count.",
            "attribute_completeness_definition": "For each source attribute (LINEARID, FULLNAME, RTTYP, MTFCC, state_code), non-null and non-whitespace values divided by county road feature count; overall is complete cells / all 5 attribute cells.",
            "output_counties": "County GEOIDs observed in input. No county boundary/reference table was supplied; zero-feature counties cannot be independently synthesized.",
            "source_crs": info["crs"], "measurement_crs": ANALYSIS_CRS,
            "batch_size": batch_size, "batch_count": batch_count,
        },
        "result": {"county_rows": len(result), "road_features_processed": n,
                   "features_without_county_geoid": unassigned_county,
                   "missing_geometries": geom_missing, "empty_geometries": geom_empty,
                   "invalid_nonempty_geometries": geom_invalid,
                   "features_missing_length": int(result["length_missing_count"].sum()) if len(result) else 0,
                   "output_csv": str(output_csv)},
        "timing_seconds": {"read": read_seconds, "projection_and_length": transform_seconds,
                           "aggregation": aggregate_seconds, "total_including_write": elapsed},
        "resource": {"peak_process_rss_mb": rss_peak_mb(), "batch_size_features": batch_size},
        "software": {"python": __import__("sys").version.split()[0], "geopandas": gpd.__version__,
                     "pyogrio": pyogrio.__version__, "pandas": pd.__version__},
        "limitations": ["No county polygons/reference list were provided; county GEOID completeness is based on input keys.",
                        "EPSG:3083 planar lengths are mapped/projected lengths, not geodesic road lengths.",
                        "Rows are source LineString features, which may split a real-world route into multiple records."]
    }
    profile_path.parent.mkdir(parents=True, exist_ok=True)
    profile_path.write_text(json.dumps(profile, indent=2) + "\n")
    return result, profile


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", ".")) / "roads_tx.gpkg")
    ap.add_argument("--output", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")) / "tx_roads_by_county.csv")
    ap.add_argument("--profile", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")) / "resource_profile.json")
    ap.add_argument("--batch-size", type=int, default=50000)
    args = ap.parse_args()
    if args.batch_size <= 0:
        ap.error("--batch-size must be positive")
    result, profile = run(args.input, args.output, args.profile, args.batch_size)
    print(json.dumps({"county_rows": len(result), "roads": profile["result"]["road_features_processed"],
                      "elapsed_seconds": profile["timing_seconds"]["total_including_write"],
                      "peak_rss_mb": profile["resource"]["peak_process_rss_mb"]}))

if __name__ == "__main__":
    main()
'''
(w/'aggregate_roads.py').write_text(code)
print(w/'aggregate_roads.py',len(code))