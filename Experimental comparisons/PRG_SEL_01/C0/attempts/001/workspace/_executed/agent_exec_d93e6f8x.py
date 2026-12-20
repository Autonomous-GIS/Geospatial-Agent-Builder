from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Aggregate a Texas statewide GeoPackage road layer by its county GEOID.

Mapped length is planar line length after reprojection from the GeoPackage CRS
(default EPSG:4326) to Texas Centric Albers Equal Area (EPSG:3083), reported km.
Attribute completeness means non-NULL and non-blank after trimming whitespace.
"""
from __future__ import annotations
import argparse, csv, json, math, os, sqlite3, struct, sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ATTRS = ("LINEARID", "FULLNAME", "RTTYP", "MTFCC")
TX_GEOIDS = tuple(f"48{i:03d}" for i in range(1, 508, 2))
DEFAULT_INPUT = Path(os.environ.get("AGENT_DATA_DIR", "input")) / "roads_tx.gpkg"
DEFAULT_OUTPUT = Path(os.environ.get("AGENT_WORKSPACE", "."))

def table_columns(conn, table):
    # table name originates from gpkg_contents; quote identifiers safely.
    q = '"' + table.replace('"', '""') + '"'
    return [r[1] for r in conn.execute(f"PRAGMA table_info({q})")]

def gpkg_wkb(blob):
    """Return raw WKB from a GeoPackage geometry blob (all envelope types)."""
    if blob is None or len(blob) < 8 or blob[:2] != b"GP":
        raise ValueError("Missing or malformed GeoPackage geometry blob")
    flags = blob[3]
    envelope_code = (flags >> 1) & 0x07
    doubles = {0: 0, 1: 4, 2: 6, 3: 6, 4: 8}.get(envelope_code)
    if doubles is None:
        raise ValueError(f"Unsupported GeoPackage envelope code {envelope_code}")
    offset = 8 + doubles * 8
    if offset > len(blob):
        raise ValueError("Truncated GeoPackage geometry header")
    return blob[offset:]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Input roads GeoPackage")
    ap.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT, help="Directory for CSV and JSON")
    ap.add_argument("--layer", default="roads", help="GeoPackage feature layer (default: roads)")
    ap.add_argument("--length-crs", default="EPSG:3083", help="Projected CRS for length calculation")
    ap.add_argument("--batch-size", type=int, default=10000, help="Geometries transformed per batch")
    args = ap.parse_args()
    if args.batch_size < 1:
        ap.error("--batch-size must be positive")
    src = args.input.expanduser().resolve()
    if not src.is_file():
        ap.error(f"Input not found: {src}")
    args.output_dir.mkdir(parents=True, exist_ok=True)

    try:
        import numpy as np
        import shapely
        from pyproj import CRS, Transformer
    except ImportError as e:
        raise SystemExit(f"Required packages unavailable: {e}; install numpy, shapely>=2, pyproj")

    conn = sqlite3.connect(f"file:{src.as_posix()}?mode=ro", uri=True)
    try:
        layers = dict((name, (dtype, srs)) for name, dtype, srs in
                      conn.execute("SELECT table_name,data_type,srs_id FROM gpkg_contents"))
        if args.layer not in layers or layers[args.layer][0] != "features":
            raise SystemExit(f"Feature layer {args.layer!r} not found in {src.name}")
        source_srs = layers[args.layer][1]
        columns = table_columns(conn, args.layer)
        required = {"geom", "state_code", "county_geoid", *ATTRS}
        missing = sorted(required - set(columns))
        if missing:
            raise SystemExit(f"Layer is missing required columns: {', '.join(missing)}")
        table = '"' + args.layer.replace('"', '""') + '"'
        where = "UPPER(TRIM(state_code))='TX' AND county_geoid IS NOT NULL AND TRIM(county_geoid)<>''"
        # SQL summary counts and nonblank completeness counts.
        exprs = ["COUNT(*)"] + [f"SUM(CASE WHEN {a} IS NOT NULL AND TRIM({a})<>'' THEN 1 ELSE 0 END)" for a in ATTRS]
        sql = f"SELECT county_geoid,{','.join(exprs)} FROM {table} WHERE {where} GROUP BY county_geoid"
        summaries = {}
        for row in conn.execute(sql):
            gid = str(row[0]).strip().zfill(5)
            if gid in summaries:
                raise SystemExit(f"County GEOIDs collide after normalization: {gid}")
            summaries[gid] = {"count": int(row[1]), "complete": [int(x or 0) for x in row[2:]]}

        # All 254 Texas county FIPS are odd county codes 001..507. This makes
        # counties with no records explicit instead of silently dropping them.
        unexpected = sorted(set(summaries) - set(TX_GEOIDS))
        if unexpected:
            raise SystemExit("Non-Texas or unrecognized county GEOID(s): " + ", ".join(unexpected[:10]))

        source_crs = CRS.from_epsg(int(source_srs)) if source_srs else CRS.from_epsg(4326)
        target_crs = CRS.from_user_input(args.length_crs)
        transformer = Transformer.from_crs(source_crs, target_crs, always_xy=True)
        geom_sql = f"SELECT county_geoid,geom FROM {table} WHERE {where}"
        cur = conn.execute(geom_sql)
        lengths_m = defaultdict(float)
        n_geoms = 0
        while True:
            rows = cur.fetchmany(args.batch_size)
            if not rows:
                break
            gids = [str(r[0]).strip().zfill(5) for r in rows]
            wkbs = [gpkg_wkb(r[1]) for r in rows]
            geoms = shapely.from_wkb(wkbs)
            # GPKG layer is expected to contain linework. Preserve zero length
            # for empty geometry; reject other malformed/unsupported features.
            if any(g is None for g in geoms):
                raise SystemExit("Null geometry encountered; cannot calculate length")
            projected = shapely.transform(geoms, transformer.transform, interleaved=False)
            ls = shapely.length(projected)
            for gid, length in zip(gids, ls):
                lengths_m[gid] += float(length)
            n_geoms += len(rows)
        if n_geoms != sum(v["count"] for v in summaries.values()):
            raise SystemExit("Geometry and attribute aggregation row counts differ")

        csv_path = args.output_dir / "tx_roads_by_county.csv"
        headers = ["county_geoid", "road_count", "mapped_road_length_km"]
        for a in ATTRS:
            headers.extend([f"{a.lower()}_complete_count", f"{a.lower()}_completeness_pct"])
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for gid in TX_GEOIDS:
                v = summaries.get(gid, {"count": 0, "complete": [0] * len(ATTRS)})
                count = v["count"]
                row = {"county_geoid": gid, "road_count": count,
                       "mapped_road_length_km": f"{lengths_m.get(gid, 0.0)/1000:.3f}"}
                for a, nc in zip(ATTRS, v["complete"]):
                    row[f"{a.lower()}_complete_count"] = nc
                    row[f"{a.lower()}_completeness_pct"] = f"{(100*nc/count if count else 0):.2f}"
                writer.writerow(row)

        total = sum(v["count"] for v in summaries.values())
        profile = {
            "resource": "Texas statewide roads by county",
            "source": {"file": src.name, "layer": args.layer, "size_bytes": src.stat().st_size,
                       "feature_count_tx": total, "source_crs": source_crs.to_string()},
            "processing": {
                "aggregation_key": "county_geoid (five-digit Texas county GEOID)",
                "county_universe": "All 254 Texas county FIPS GEOIDs (48 + odd county codes 001 through 507)",
                "length_method": f"Planar geometry length after reprojection to {target_crs.to_string()}",
                "length_unit": "kilometers", "length_precision_in_csv": "0.001 km",
                "feature_assignment": "Uses county_geoid attribute provided on each road; no spatial overlay",
                "attribute_completeness": "Non-NULL and nonblank after trimming whitespace; percent of county road features",
                "attributes_profiled": list(ATTRS),
                "empty_counties_included": True,
                "geometry_rows_processed": n_geoms
            },
            "summary": {
                "county_rows": len(TX_GEOIDS),
                "counties_with_roads": sum(1 for gid in TX_GEOIDS if summaries.get(gid, {}).get("count", 0) > 0),
                "total_road_features": total,
                "total_mapped_road_length_km": round(sum(lengths_m.values())/1000, 3),
                "attribute_completeness_overall": {
                    a: {"complete_count": sum(v["complete"][i] for v in summaries.values()),
                        "feature_count": total,
                        "completeness_pct": round(100*sum(v["complete"][i] for v in summaries.values())/total, 2) if total else 0}
                    for i, a in enumerate(ATTRS)
                }
            },
            "outputs": ["tx_roads_by_county.csv", "resource_profile.json"],
            "generated_utc": datetime.now(timezone.utc).isoformat()
        }
        (args.output_dir / "resource_profile.json").write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {csv_path} ({len(TX_GEOIDS)} counties); {total:,} roads, {profile['summary']['total_mapped_road_length_km']:,.3f} km")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
'''
path=out/'aggregate_roads.py'; path.write_text(script,encoding='utf-8'); path.chmod(0o755)
print(path, path.stat().st_size)
