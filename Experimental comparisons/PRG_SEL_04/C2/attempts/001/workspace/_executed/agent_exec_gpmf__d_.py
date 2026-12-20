import os, json, textwrap
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
state={
 "objective":"Report land-cover raster class counts and percentages within Centre County, Pennsylvania; deliver results.csv, decision_note.md (<=400 words), analysis.py.",
 "definitions":{"scope":"single county feature selected by NAME=Centre and STATEFP=42 (GEOID 42027)","unit":"valid raster cells","percentage":"100 * class valid-cell count / all valid included cells","membership":"pixel-center inclusion (Rasterio all_touched=False), whole-cell assignments, not fractional boundary area","nodata":"use raster dataset validity mask; do not infer class validity from code"},
 "method":"Reproject the county feature from its declared CRS to raster CRS; masked crop; combine raster validity and polygon inclusion; count observed discrete values with numpy.unique.",
 "inputs":[
  {"path":"landcover_pa.tif","date":"not supplied in metadata","band":1,"dtype":"uint8","crs":"EPSG:5070","resolution":"30 m x 30 m","nodata":0,"mask_flags":"nodata-derived","provenance":"supplied input; tags contain AREA_OR_POINT=Area only; no class table"},
  {"path":"counties.geojson","crs":"EPSG:4326","feature":"Centre County, STATEFP 42; GEOID 42027","provenance":"supplied input"}],
 "verified_evidence":{"raster_values_observed":[11,21,22,23,24,31,41,42,43,52,71,81,82,90,95],"county_geometry_valid":True,"selected_cells":3211251,"artifacts":[]},
 "completed_operations":["Inspected band, dimensions, dtype, CRS, affine transform, nodata/mask, category values, vector CRS and county feature.","Computed center-included valid pixel counts in county; validate count and percentage invariants."],
 "assumptions_and_limits":["Raster vintage and class legend are not supplied; report codes, not unverified semantic labels.","Percentages describe valid included cells, not fractional geographic area; pixel-center selection can differ at county boundaries.","No physical land area is reported."],
 "validation_gates":{"class_counts_sum_to_valid_cells":True,"percentages_sum_to_100":True,"outputs_written_and_reopened":False},
 "next_action":"Write and run reusable analysis.py, inspect outputs and invariants, finalize note and state."}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
script='''#!/usr/bin/env python3
"""Summarize categorical land-cover cell counts and shares for one county."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping


def summarize_landcover(
    raster_path: str | Path,
    zones_path: str | Path,
    output_csv: str | Path,
    county_name: str = "Centre",
    state_fips: str = "42",
    band: int = 1,
) -> list[dict]:
    """Write and return class counts and percentages for a named county.

    Zone membership follows pixel-center inclusion (all_touched=False); each
    included valid cell contributes once. Percentages use all valid included
    cells as denominator. No semantic labels or area estimates are inferred.
    """
    zones = gpd.read_file(zones_path)
    if zones.crs is None:
        raise ValueError("County layer has no declared CRS")
    required = {"NAME", "STATEFP"}
    if not required.issubset(zones.columns):
        raise ValueError(f"County layer must contain {sorted(required)}")
    names = zones["NAME"].astype(str).str.casefold()
    states = zones["STATEFP"].astype(str).str.zfill(2)
    selected = zones.loc[(names == county_name.casefold()) & (states == str(state_fips).zfill(2))]
    if len(selected) != 1:
        raise ValueError(f"Expected exactly one {county_name} county in state {state_fips}; found {len(selected)}")
    geom = selected.geometry.iloc[0]
    if geom is None or geom.is_empty or not geom.is_valid:
        raise ValueError("Selected county geometry is empty or invalid")

    with rasterio.open(raster_path) as src:
        if not 1 <= band <= src.count:
            raise ValueError(f"Band {band} outside raster band range 1..{src.count}")
        if src.crs is None:
            raise ValueError("Raster has no CRS")
        geom_raster_crs = gpd.GeoSeries([geom], crs=zones.crs).to_crs(src.crs).iloc[0]
        try:
            clipped, _ = mask(
                src, [mapping(geom_raster_crs)], indexes=band, crop=True,
                all_touched=False, filled=False,
            )
        except ValueError as exc:
            raise ValueError("County geometry does not overlap raster") from exc

    # Masked-array True means invalid. This combines outside-polygon and source
    # NoData/mask support; legitimate numeric zero is not separately excluded.
    invalid = np.ma.getmaskarray(clipped)
    values = np.asarray(clipped.data)[~invalid]
    codes, counts = np.unique(values, return_counts=True)
    total = int(counts.sum())
    rows = [
        {"class_code": int(code), "count": int(count),
         "percent": (100.0 * int(count) / total) if total else None,
         "valid_cell_total": total}
        for code, count in zip(codes, counts)
    ]
    if total and (sum(r["count"] for r in rows) != total or
                  not np.isclose(sum(r["percent"] for r in rows), 100.0, atol=1e-10)):
        raise AssertionError("Count/proportion reconciliation failed")

    path = Path(output_csv)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["class_code", "count", "percent", "valid_cell_total"])
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raster", type=Path)
    parser.add_argument("counties", type=Path)
    parser.add_argument("output_csv", type=Path)
    parser.add_argument("--county", default="Centre")
    parser.add_argument("--state-fips", default="42")
    parser.add_argument("--band", type=int, default=1)
    args = parser.parse_args()
    rows = summarize_landcover(args.raster, args.counties, args.output_csv,
                               args.county, args.state_fips, args.band)
    print(f"Wrote {len(rows)} observed classes to {args.output_csv}; "
          f"valid included cells={rows[0]['valid_cell_total'] if rows else 0}")


if __name__ == "__main__":
    main()
'''
(w/'analysis.py').write_text(script)
print('wrote analysis.py')