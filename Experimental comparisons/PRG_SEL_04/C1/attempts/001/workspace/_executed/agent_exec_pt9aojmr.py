import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
os.makedirs(ws,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Summarize categorical raster class counts and percentages by polygon zone.

Default run summarizes the Centre County, Pennsylvania feature (GEOID 42027)
in the supplied landcover_pa.tif. Percentages use valid selected raster pixels
as the denominator. The default pixel rule is center-based (all_touched=False).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.errors import WindowError
from rasterio.features import geometry_mask, geometry_window
from rasterio.windows import Window, transform as window_transform


def summarize_classes_by_zone(
    raster_path: str | Path,
    zones: gpd.GeoDataFrame,
    zone_id: str,
    *,
    band: int = 1,
    all_touched: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (long class summary, per-zone coverage) for a categorical raster.

    ``zones`` must have a CRS and a unique, non-null ``zone_id``. It is
    reprojected in memory to the raster CRS. Class codes are kept as values;
    nodata/masked and non-finite pixels are excluded. The percentage
    denominator is the zone's valid included-pixel count. Zones with no valid
    pixels remain represented in the coverage table but have no summary rows.

    Pixel inclusion is explicit: center-based by default, or all touched when
    ``all_touched=True``. Overlapping zones are summarized independently.
    """
    if zone_id not in zones.columns:
        raise KeyError(f"Missing zone identifier column: {zone_id!r}")
    if zones.crs is None:
        raise ValueError("Zone CRS is required")
    if zones[zone_id].isna().any() or zones[zone_id].duplicated().any():
        raise ValueError("Zone identifiers must be non-null and unique")

    summary_rows: list[dict] = []
    coverage_rows: list[dict] = []
    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError("Raster CRS is required")
        if not 1 <= band <= src.count:
            raise ValueError(f"band must be in 1..{src.count}")
        working = zones.to_crs(src.crs)
        raster_extent = Window(0, 0, src.width, src.height)

        for _, row in working.iterrows():
            zid, geom = row[zone_id], row.geometry
            if geom is None or geom.is_empty:
                coverage_rows.append({zone_id: zid, "valid_pixel_count": 0,
                                      "status": "empty_geometry"})
                continue
            if not geom.is_valid:
                raise ValueError(f"Invalid geometry for zone {zid!r}")
            try:
                win = geometry_window(src, [geom.__geo_interface__])
                win = win.intersection(raster_extent)
            except WindowError:
                coverage_rows.append({zone_id: zid, "valid_pixel_count": 0,
                                      "status": "outside_raster"})
                continue

            values_ma = src.read(band, window=win, masked=True)
            inside = geometry_mask(
                [geom.__geo_interface__], out_shape=values_ma.shape,
                transform=window_transform(win, src.transform),
                all_touched=all_touched, invert=True,
            )
            values = np.asarray(values_ma.data)
            valid = inside & ~np.ma.getmaskarray(values_ma)
            if np.issubdtype(values.dtype, np.floating):
                valid &= np.isfinite(values)
            selected = values[valid]
            n_valid = int(selected.size)
            coverage_rows.append({zone_id: zid, "valid_pixel_count": n_valid,
                                  "status": "ok" if n_valid else "no_valid_pixels"})
            if not n_valid:
                continue
            classes, counts = np.unique(selected, return_counts=True)
            for code, count in zip(classes, counts):
                count = int(count)
                summary_rows.append({
                    zone_id: zid,
                    "class_code": code.item() if hasattr(code, "item") else code,
                    "pixel_count": count,
                    "valid_pixel_count": n_valid,
                    "pixel_pct": 100.0 * count / n_valid,
                })

    summary = pd.DataFrame(summary_rows, columns=[
        zone_id, "class_code", "pixel_count", "valid_pixel_count", "pixel_pct"
    ])
    coverage = pd.DataFrame(coverage_rows, columns=[
        zone_id, "valid_pixel_count", "status"
    ])
    return summary, coverage


def main() -> None:
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", "../input"))
    workspace = Path(os.environ.get("AGENT_WORKSPACE", "."))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raster", type=Path, default=data_dir / "landcover_pa.tif")
    parser.add_argument("--zones", type=Path, default=data_dir / "counties.geojson")
    parser.add_argument("--output", type=Path, default=workspace / "results.csv")
    parser.add_argument("--all-touched", action="store_true",
                        help="include every pixel touched by each polygon")
    args = parser.parse_args()

    counties = gpd.read_file(args.zones)
    if not {"GEOID", "NAME", "STATEFP"}.issubset(counties.columns):
        raise ValueError("County data must contain GEOID, NAME, and STATEFP")
    county = counties.loc[
        (counties["NAME"].str.casefold() == "centre")
        & (counties["STATEFP"].astype(str).str.zfill(2) == "42")
    ].copy()
    if len(county) != 1:
        raise ValueError(f"Expected one Centre County, PA feature; found {len(county)}")

    summary, coverage = summarize_classes_by_zone(
        args.raster, county, "GEOID", all_touched=args.all_touched
    )
    if len(coverage) != 1 or coverage.iloc[0]["status"] != "ok":
        raise RuntimeError(f"No valid raster pixels for selected county: {coverage.to_dict('records')}")
    # Numerical invariants guard against masking/count aggregation errors.
    cov_n = int(coverage.iloc[0]["valid_pixel_count"])
    assert int(summary["pixel_count"].sum()) == cov_n
    assert np.isclose(summary["pixel_pct"].sum(), 100.0, atol=1e-9)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(args.output, index=False, float_format="%.10f")
    print(f"Wrote {len(summary)} class rows to {args.output}; valid pixels={cov_n}")


if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('created',os.path.join(ws,'analysis.py'),len(script.splitlines()))