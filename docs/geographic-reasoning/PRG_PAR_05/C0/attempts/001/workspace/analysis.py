#!/usr/bin/env python3
"""Estimate developed land share per census tract from categorical land cover.

Developed is NLCD-style classes 21, 22, 23, and 24. A share is developed
valid selected raster cells / all valid selected raster cells in the tract.
"""
from __future__ import annotations
import argparse
import math
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds, transform as window_transform

DEVELOPED_CLASSES = (21, 22, 23, 24)


def _count_for_geometry(src, geometry, all_touched: bool) -> tuple[int, int]:
    """Return (valid selected cells, developed selected cells) in one geometry."""
    raw = from_bounds(*geometry.bounds, transform=src.transform)
    # Floor the start and ceil the end: rounding to nearest could drop slivers
    # which all_touched=True is specifically meant to include.
    c0, r0 = math.floor(raw.col_off), math.floor(raw.row_off)
    c1 = math.ceil(raw.col_off + raw.width)
    r1 = math.ceil(raw.row_off + raw.height)
    c0, r0 = max(0, c0), max(0, r0)
    c1, r1 = min(src.width, c1), min(src.height, r1)
    if c1 <= c0 or r1 <= r0:
        return 0, 0
    win = Window(c0, r0, c1 - c0, r1 - r0)
    data = src.read(1, window=win, masked=True)
    inside = geometry_mask(
        [geometry], out_shape=data.shape,
        transform=window_transform(win, src.transform),
        all_touched=all_touched, invert=True,
    )
    valid = inside & ~np.ma.getmaskarray(data)
    n = int(valid.sum())
    developed = int((valid & np.isin(np.asarray(data.data), DEVELOPED_CLASSES)).sum())
    return n, developed


def estimate_developed_share(tracts_path, raster_path, *, county_fips="033",
                             state_fips="53") -> pd.DataFrame:
    """Return one record per selected county tract, with center and all-touched estimates.

    The center setting includes cells whose centers lie in a tract. The all-touched
    setting includes any cell touched by a tract, including boundary cells. Nodata
    cells are excluded from both numerator and denominator. The raster and tract
    inputs may use different CRSs; geometries are projected to the raster CRS.
    """
    tracts = gpd.read_file(tracts_path)
    required = {"GEOID", "STATEFP", "COUNTYFP", "geometry"}
    missing = required - set(tracts.columns)
    if missing:
        raise ValueError(f"tract layer missing required columns: {sorted(missing)}")
    if tracts.crs is None:
        raise ValueError("tract layer has no CRS")
    subset = tracts.loc[
        (tracts["STATEFP"].astype(str).str.zfill(2) == str(state_fips).zfill(2)) &
        (tracts["COUNTYFP"].astype(str).str.zfill(3) == str(county_fips).zfill(3))
    ].copy()
    if subset.empty:
        raise ValueError("no tracts matched the requested state/county FIPS")
    if subset.geometry.isna().any() or subset.geometry.is_empty.any():
        raise ValueError("tract layer contains empty geometries")
    if not subset.geometry.is_valid.all():
        raise ValueError("tract layer contains invalid geometries")

    with rasterio.open(raster_path) as src:
        if src.count < 1:
            raise ValueError("raster has no bands")
        projected = subset.to_crs(src.crs)
        records = []
        for (_, feature), geom in zip(projected.iterrows(), projected.geometry):
            center_n, center_dev = _count_for_geometry(src, geom, False)
            touched_n, touched_dev = _count_for_geometry(src, geom, True)
            center_share = center_dev / center_n if center_n else np.nan
            touched_share = touched_dev / touched_n if touched_n else np.nan
            row = {
                "GEOID": str(feature["GEOID"]),
                "NAME": str(feature["NAME"]) if "NAME" in feature and pd.notna(feature["NAME"]) else "",
                "ALAND_M2": float(feature["ALAND"]) if "ALAND" in feature and pd.notna(feature["ALAND"]) else np.nan,
                "center_valid_cells": center_n,
                "center_developed_cells": center_dev,
                "center_share": center_share,
                "center_share_pct": center_share * 100 if np.isfinite(center_share) else np.nan,
                "all_touched_valid_cells": touched_n,
                "all_touched_developed_cells": touched_dev,
                "all_touched_share": touched_share,
                "all_touched_share_pct": touched_share * 100 if np.isfinite(touched_share) else np.nan,
                "all_touched_minus_center_pp": (touched_share - center_share) * 100
                    if np.isfinite(touched_share) and np.isfinite(center_share) else np.nan,
                "extra_all_touched_cells": touched_n - center_n,
            }
            records.append(row)
    return pd.DataFrame.from_records(records).sort_values("GEOID").reset_index(drop=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", "Data"))
    work_dir = Path(os.environ.get("AGENT_WORKSPACE", "."))
    parser.add_argument("--tracts", default=data_dir / "tracts_wa.gpkg")
    parser.add_argument("--raster", default=data_dir / "landcover_wa.tif")
    parser.add_argument("--output", default=work_dir / "results.csv")
    args = parser.parse_args(argv)
    result = estimate_developed_share(args.tracts, args.raster)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, float_format="%.8f")
    print(f"Wrote {len(result)} tracts to {args.output}")


if __name__ == "__main__":
    main()
