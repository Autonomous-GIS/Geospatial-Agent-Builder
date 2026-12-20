#!/usr/bin/env python3
"""Reconcile developed-land percentages over Coconino County's tract footprint.

Inputs are the supplied tracts_az.gpkg (layer tracts) and landcover_az.tif.
Uses exact fractional cell coverage in the raster's equal-area EPSG:5070 grid.
Run: python analysis.py [--data-dir INPUT_DIR] [--out-dir OUTPUT_DIR]
"""
import argparse
import csv
import tempfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.windows import from_bounds, Window
from exactextract import exact_extract

DEVELOPED_CODES = {21, 22, 23, 24}
STATEFP, COUNTYFP = "04", "005"  # Arizona, Coconino


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path(__file__).resolve().parent.parent / "input")
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    tract_path = args.data_dir / "tracts_az.gpkg"
    raster_path = args.data_dir / "landcover_az.tif"
    tracts = gpd.read_file(tract_path, layer="tracts")
    county = tracts.loc[(tracts["STATEFP"] == STATEFP) & (tracts["COUNTYFP"] == COUNTYFP)].copy()
    if county.empty:
        raise ValueError("No Coconino County tracts (STATEFP=04, COUNTYFP=005) found")
    if not county.geometry.is_valid.all():
        raise ValueError("Invalid tract geometry; repair explicitly before analysis")
    with rasterio.open(raster_path) as src:
        if src.count != 1 or src.crs is None:
            raise ValueError("Expected a single-band georeferenced land-cover raster")
        if src.crs.to_epsg() != 5070:
            raise ValueError(f"Expected supplied equal-area EPSG:5070 raster; got {src.crs}")
        county = county.to_crs(src.crs)
        # Use a single local crop, preserving the native grid exactly.
        b = county.total_bounds
        raw_win = from_bounds(*b, transform=src.transform)
        # Expand to whole pixel edges so no boundary cells are lost to rounding.
        c0, r0 = int(np.floor(raw_win.col_off)), int(np.floor(raw_win.row_off))
        c1 = int(np.ceil(raw_win.col_off + raw_win.width))
        r1 = int(np.ceil(raw_win.row_off + raw_win.height))
        c0, r0 = max(0, c0), max(0, r0)
        c1, r1 = min(src.width, c1), min(src.height, r1)
        win = Window(c0, r0, c1 - c0, r1 - r0)
        raw = src.read(1, window=win, masked=True)
        tr = src.window_transform(win)
        nodata_out = 255
        valid = ~np.ma.getmaskarray(raw)
        values = np.asarray(raw.data)
        developed = np.isin(values, list(DEVELOPED_CODES)) & valid
        # Band 1: developed indicator (0/1); band 2: valid-data indicator (1).
        # Shared nodata prevents invalid source cells entering either denominator.
        stack = np.full((2, raw.shape[0], raw.shape[1]), nodata_out, dtype=np.uint8)
        stack[0, valid] = developed[valid].astype(np.uint8)
        stack[1, valid] = 1
        profile = src.profile.copy()
        profile.update(driver="GTiff", width=raw.shape[1], height=raw.shape[0],
                       count=2, dtype="uint8", nodata=nodata_out,
                       transform=tr, compress="deflate", tiled=True)
        if profile.get("blockxsize", 512) > raw.shape[1] or profile.get("blockysize", 512) > raw.shape[0]:
            profile.pop("blockxsize", None); profile.pop("blockysize", None)

    # Dissolved tract footprint is the direct county spatial support.
    footprint = gpd.GeoDataFrame({"county": ["Coconino"]}, geometry=[county.geometry.union_all()], crs=county.crs)
    # Numeric check for partition geometry; boundaries have zero area in theory.
    tract_area = float(county.geometry.area.sum())
    footprint_area = float(footprint.geometry.area.iloc[0])
    overlap_excess_pct = (tract_area / footprint_area - 1.0) * 100.0

    with tempfile.TemporaryDirectory(prefix="coconino_lc_") as td:
        zonal_path = Path(td) / "indicators.tif"
        with rasterio.open(zonal_path, "w", **profile) as dst:
            dst.write(stack)
            dst.set_band_description(1, "developed_indicator_codes_21_24")
            dst.set_band_description(2, "valid_indicator")
        # exactextract sum multiplies each cell value by polygon-cell coverage fraction.
        # Equal-area 30 m cells make these sums proportional to covered pixel area.
        tr_stats = exact_extract(str(zonal_path), county, ["sum"], include_cols=["GEOID"], output="pandas")
        direct_stats = exact_extract(str(zonal_path), footprint, ["sum"], output="pandas")

    def extract_sums(frame):
        # Exactextract's multiband output is band_1_sum / band_2_sum.
        cols = list(frame.columns)
        dev_col = next((c for c in cols if "band_1" in c.lower() and "sum" in c.lower()), None)
        valid_col = next((c for c in cols if "band_2" in c.lower() and "sum" in c.lower()), None)
        if dev_col is None or valid_col is None:
            raise RuntimeError(f"Unexpected exactextract output columns: {cols}")
        return frame[dev_col].to_numpy(float), frame[valid_col].to_numpy(float)

    d, v = extract_sums(tr_stats)
    if np.any(v <= 0):
        raise ValueError("One or more tracts have no valid raster coverage; cannot form tract mean")
    tract_pct = 100.0 * d / v
    unweighted = float(tract_pct.mean())
    weighted = float(np.average(tract_pct, weights=v))
    dd, vv = extract_sums(direct_stats)
    direct = float(100.0 * dd[0] / vv[0])
    print("footprint_area_km2", footprint_area / 1e6, "valid_support_pct", vv[0] * 900 / footprint_area * 100)
    # Weighted mean equals pooled footprint ratio when tract supports partition footprint.
    discrepancy_pp = weighted - direct
    valid_km2 = float(vv[0] * 30.0 * 30.0 / 1_000_000.0)
    developed_km2 = float(dd[0] * 900.0 / 1_000_000.0)
    total_valid_cells = float(vv[0])
    total_developed_cells = float(dd[0])
    rows = [
        {"metric":"unweighted_tract_average", "developed_percent":unweighted,
         "tracts":len(tract_pct), "valid_cell_area_equivalents":float(v.sum()),
         "developed_cell_area_equivalents":float(d.sum()),
         "valid_area_km2":float(v.sum()*900/1e6), "developed_area_km2":float(d.sum()*900/1e6),
         "difference_from_direct_percentage_points":unweighted-direct,
         "definition":"Arithmetic mean of each tract's developed / valid raster-area percentage; equal tract weight."},
        {"metric":"valid_cell_area_weighted_tract_average", "developed_percent":weighted,
         "tracts":len(tract_pct), "valid_cell_area_equivalents":total_valid_cells,
         "developed_cell_area_equivalents":total_developed_cells,
         "valid_area_km2":valid_km2, "developed_area_km2":developed_km2,
         "difference_from_direct_percentage_points":discrepancy_pp,
         "definition":"Tract percentages weighted by exact fractional valid 30 m cell-area equivalents."},
        {"metric":"direct_tract_footprint_percentage", "developed_percent":direct,
         "tracts":len(tract_pct), "valid_cell_area_equivalents":total_valid_cells,
         "developed_cell_area_equivalents":total_developed_cells,
         "valid_area_km2":valid_km2, "developed_area_km2":developed_km2,
         "difference_from_direct_percentage_points":0.0,
         "definition":"Developed valid raster area / all valid raster area over dissolved Coconino tract footprint."}
    ]
    with (args.out_dir / "results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader(); writer.writerows(rows)
    if abs(discrepancy_pp) > 1e-8:
        raise AssertionError(f"Weighted vs direct discrepancy {discrepancy_pp} pp; investigate tract coverage/overlap")
    print(f"tracts={len(county)}; unweighted={unweighted:.8f}%; weighted={weighted:.8f}%; direct={direct:.8f}%")
    print(f"weighted-direct={discrepancy_pp:.3g} pp; valid_km2={valid_km2:.3f}; developed_km2={developed_km2:.3f}")
    print(f"tract_area/union_area_excess={overlap_excess_pct:.9g}%")
    print(f"valid cell equivalents={total_valid_cells:.3f}; developed={total_developed_cells:.3f}")

if __name__ == "__main__":
    main()
