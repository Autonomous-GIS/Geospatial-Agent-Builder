import os,textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Aggregate statewide Texas roads to county-level counts, mapped length, and attribute completeness.

Reads a GeoPackage incrementally (bounded chunks), projects each chunk to Texas
Centric Mapping System (EPSG:3083) for planar metre lengths, and writes a CSV plus
a JSON execution/resource profile. Attribute completeness means a value is
neither null nor an empty/whitespace-only string; percentages use all roads
assigned to the county as denominator. Length excludes null/empty geometries.

Usage: python aggregate_roads.py [--input PATH] [--output-dir DIR] [--chunk-size N]
Defaults use AGENT_DATA_DIR/roads_tx.gpkg and AGENT_WORKSPACE.
"""
from __future__ import annotations
import argparse, json, os, sys, threading, time
from collections import defaultdict
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import psutil
import pyogrio

COUNTIES = tuple(f"48{i:03d}" for i in range(1, 508, 2))  # 254 Texas county GEOIDs
LENGTH_CRS = "EPSG:3083"  # Texas Centric Mapping System, metres
CORE_FIELDS = ("LINEARID", "FULLNAME", "RTTYP", "MTFCC", "state_code", "county_geoid")

class RSSMonitor:
    def __init__(self, interval=0.05):
        self.proc = psutil.Process(os.getpid())
        self.peak = 0
        self.interval = interval
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)
    def _sample(self):
        try: self.peak = max(self.peak, self.proc.memory_info().rss)
        except psutil.Error: pass
    def _run(self):
        while not self.stop_event.is_set():
            self._sample(); self.stop_event.wait(self.interval)
        self._sample()
    def start(self): self._sample(); self.thread.start()
    def stop(self):
        self.stop_event.set(); self.thread.join(); self._sample()

def nonempty(series):
    s = series.astype("string").str.strip()
    return s.notna() & s.ne("")

def run(input_path: Path, output_dir: Path, chunk_size: int = 50_000) -> dict:
    started = time.perf_counter()
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "tx_roads_by_county.csv"
    profile_path = output_dir / "resource_profile.json"
    info = pyogrio.read_info(input_path, layer="roads")
    if not info.get("crs"):
        raise ValueError("Road layer must have a known CRS")
    if info["crs"] != "EPSG:4326":
        raise ValueError(f"Expected source CRS EPSG:4326, found {info['crs']}")
    fields = list(info["fields"])
    absent = sorted(set(CORE_FIELDS) - set(fields))
    if absent: raise ValueError(f"Required attribute fields missing: {absent}")
    n_source = int(info["features"])
    monitor = RSSMonitor(); monitor.start()
    counts = defaultdict(int)
    lengths_m = defaultdict(float)
    complete = {f: defaultdict(int) for f in fields}
    assigned = 0
    unassigned_or_other = 0
    chunks = 0
    offset = 0
    while offset < n_source:
        nread = min(chunk_size, n_source - offset)
        gdf = pyogrio.read_dataframe(input_path, layer="roads", columns=fields,
            skip_features=offset, max_features=nread, use_arrow=True)
        if gdf.empty: break
        chunks += 1
        # Normalize IDs as strings; retain only county GEOIDs in Texas FIPS universe.
        geoid = gdf["county_geoid"].astype("string").str.strip()
        valid_county = geoid.isin(COUNTIES)
        unassigned_or_other += int((~valid_county).sum())
        if valid_county.any():
            sub = gdf.loc[valid_county]
            ids = geoid.loc[valid_county]
            for field in fields:
                good = nonempty(sub[field])
                sums = good.groupby(ids, sort=False).sum()
                for county, value in sums.items():
                    complete[field][county] += int(value)
            group_counts = ids.value_counts(sort=False)
            for county, value in group_counts.items(): counts[county] += int(value)
            assigned += len(sub)
            # CRS transformation is per bounded chunk; projected lengths are metres.
            projected = sub.to_crs(LENGTH_CRS)
            geom = projected.geometry
            usable = geom.notna() & ~geom.is_empty
            if usable.any():
                ls = geom.loc[usable].length
                sums = ls.groupby(ids.loc[usable], sort=False).sum()
                for county, value in sums.items(): lengths_m[county] += float(value)
        offset += len(gdf)
    monitor.stop()
    if offset != n_source:
        raise RuntimeError(f"Read {offset} of {n_source} source records")
    if assigned != n_source:
        raise ValueError(f"{n_source-assigned} roads have missing/non-Texas county GEOIDs; refusing incomplete county report")

    out = pd.DataFrame({"county_geoid": COUNTIES})
    out["road_count"] = [counts[c] for c in COUNTIES]
    out["mapped_road_length_km"] = [lengths_m[c] / 1000.0 for c in COUNTIES]
    for field in fields:
        col = f"{field}_nonempty_count"
        pct = f"{field}_completeness_pct"
        out[col] = [complete[field][c] for c in COUNTIES]
        denom = out["road_count"].to_numpy()
        out[pct] = np.divide(out[col].to_numpy(dtype=float) * 100.0, denom,
                             out=np.zeros(len(out), dtype=float), where=denom != 0)
    # Precision is for presentation only; aggregation is performed in full precision.
    out["mapped_road_length_km"] = out["mapped_road_length_km"].round(3)
    pct_cols = [c for c in out.columns if c.endswith("_completeness_pct")]
    out[pct_cols] = out[pct_cols].round(2)
    temp_csv = csv_path.with_suffix(".csv.tmp")
    out.to_csv(temp_csv, index=False)
    os.replace(temp_csv, csv_path)

    profile = {
        "input": str(input_path), "input_layer": "roads", "input_driver": info.get("driver"),
        "input_bytes": input_path.stat().st_size, "input_feature_count": n_source,
        "processed_feature_count": offset, "county_assigned_feature_count": assigned,
        "unassigned_or_non_texas_feature_count": unassigned_or_other,
        "county_count": len(COUNTIES), "output_feature_count": len(out),
        "chunk_size_features": chunk_size, "chunks_read": chunks,
        "source_crs": info["crs"], "length_crs": LENGTH_CRS,
        "length_method": "Planar geometry length after reprojection to EPSG:3083; metres summed then converted to km",
        "attribute_completeness_rule": "Non-null and not empty after trimming whitespace; percentage denominator is all county-assigned road features",
        "geometry_length_excludes": "Null and empty geometries (road_count still includes assigned features)",
        "fields_profiled": fields,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "peak_rss_bytes": monitor.peak,
        "peak_rss_mib": round(monitor.peak / (1024 ** 2), 2),
        "output_csv": str(csv_path), "output_csv_bytes": csv_path.stat().st_size,
        "software": {"python": sys.version.split()[0], "geopandas": gpd.__version__,
                     "pyogrio": pyogrio.__version__, "pandas": pd.__version__},
    }
    tmp_profile = profile_path.with_suffix(".json.tmp")
    tmp_profile.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_profile, profile_path)
    return profile

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(os.environ.get("AGENT_DATA_DIR", ".")) / "roads_tx.gpkg")
    parser.add_argument("--output-dir", type=Path, default=Path(os.environ.get("AGENT_WORKSPACE", ".")))
    parser.add_argument("--chunk-size", type=int, default=50_000)
    args = parser.parse_args()
    if args.chunk_size <= 0: parser.error("--chunk-size must be positive")
    if not args.input.is_file(): parser.error(f"Input does not exist: {args.input}")
    result = run(args.input, args.output_dir, args.chunk_size)
    print(json.dumps({k: result[k] for k in ("input_feature_count", "county_count", "elapsed_seconds", "peak_rss_mib", "output_csv", "output_csv_bytes")}, indent=2))

if __name__ == "__main__": main()
'''
path=os.path.join(ws,'aggregate_roads.py')
open(path,'w').write(script)
print(path,os.path.getsize(path))