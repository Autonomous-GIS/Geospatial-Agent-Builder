"""Zonal developed-land share from a categorical raster.

The estimator reports valid-cell class shares under center-in-cell and
all-touched rules. It never resamples categorical data.
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask, geometry_window
from rasterio.errors import WindowError

DEFAULT_DEVELOPED_CLASSES = (21, 22, 23, 24)


def _counts_for_geometry(ds, geom, developed_classes: set[int], band: int = 1) -> dict:
    """Return cell counts for one geometry under both raster inclusion rules."""
    if geom is None or geom.is_empty:
        return {"center_valid": 0, "center_developed": 0,
                "all_touched_valid": 0, "all_touched_developed": 0}
    try:
        win = geometry_window(ds, [geom], boundless=False)
    except WindowError:
        # A zone outside the raster has no support.
        return {"center_valid": 0, "center_developed": 0,
                "all_touched_valid": 0, "all_touched_developed": 0}
    if int(win.width) < 1 or int(win.height) < 1:
        return {"center_valid": 0, "center_developed": 0,
                "all_touched_valid": 0, "all_touched_developed": 0}
    arr = ds.read(band, window=win, masked=True)
    values = np.asarray(arr.data)
    valid = ~np.ma.getmaskarray(arr)
    developed = np.isin(values, list(developed_classes))
    transform = ds.window_transform(win)
    result = {}
    for label, touched in (("center", False), ("all_touched", True)):
        inside = geometry_mask([geom], out_shape=values.shape, transform=transform,
                               all_touched=touched, invert=True)
        selected = inside & valid
        result[f"{label}_valid"] = int(selected.sum())
        result[f"{label}_developed"] = int((selected & developed).sum())
    return result


def estimate_zonal_share(raster_path: str | Path, zones: gpd.GeoDataFrame,
                         id_column: str, developed_classes: Iterable[int] = DEFAULT_DEVELOPED_CLASSES,
                         band: int = 1) -> pd.DataFrame:
    """Compute per-zone developed shares with center and all-touched inclusion.

    Zones are projected to raster CRS (categorical raster remains untouched).
    Share denominator is all valid raster cells selected by each rule. Shares
    are NaN where a zone has no selected valid cells. Area is projected geometry
    area; it is descriptive, not the share denominator.
    """
    if id_column not in zones:
        raise KeyError(f"Missing zone ID column: {id_column}")
    if zones.crs is None:
        raise ValueError("Zones must have a defined CRS")
    classes = {int(x) for x in developed_classes}
    if not classes:
        raise ValueError("developed_classes must not be empty")
    # CRS alignment is driven by the raster, not an assumed study-area CRS.
    rows = []
    with rasterio.open(raster_path) as ds:
        if band < 1 or band > ds.count:
            raise ValueError(f"Band {band} outside raster band range 1..{ds.count}")
        if ds.crs is None or not ds.crs.is_projected:
            raise ValueError("Raster CRS must be projected to report metric area")
        aligned = zones.to_crs(ds.crs)
        # Convert projected coordinate units (metres, feet, etc.) to square metres.
        _, metres_per_unit = ds.crs.linear_units_factor
        unit_area_factor = float(metres_per_unit) ** 2
        det = ds.transform.a * ds.transform.e - ds.transform.b * ds.transform.d
        cell_area_m2 = abs(float(det)) * unit_area_factor
        for (_, row), geom in zip(aligned.iterrows(), aligned.geometry):
            counts = _counts_for_geometry(ds, geom, classes, band=band)
            rec = {id_column: row[id_column], "zone_area_km2": float(geom.area) * unit_area_factor / 1e6,
                   "cell_area_m2": cell_area_m2}
            for rule in ("center", "all_touched"):
                n = counts[f"{rule}_valid"]
                d = counts[f"{rule}_developed"]
                rec[f"{rule}_valid_cells"] = n
                rec[f"{rule}_developed_cells"] = d
                rec[f"{rule}_share"] = d / n if n else np.nan
            rec["share_difference_pp_all_touched_minus_center"] = (
                (rec["all_touched_share"] - rec["center_share"]) * 100
                if np.isfinite(rec["all_touched_share"]) and np.isfinite(rec["center_share"]) else np.nan)
            rec["valid_cell_count_difference"] = rec["all_touched_valid_cells"] - rec["center_valid_cells"]
            rows.append(rec)
    return pd.DataFrame(rows)


def main() -> None:
    import os
    data_dir = Path(os.environ.get("AGENT_DATA_DIR", "input"))
    workspace = Path(os.environ.get("AGENT_WORKSPACE", "."))
    vector = gpd.read_file(data_dir / "tracts_wa.gpkg", layer="tracts")
    king = vector[(vector["STATEFP"].astype(str) == "53") &
                  (vector["COUNTYFP"].astype(str) == "033")].copy()
    if king.empty:
        raise ValueError("No King County tracts found (STATEFP=53, COUNTYFP=033)")
    result = estimate_zonal_share(data_dir / "landcover_wa.tif", king, "GEOID")
    result.to_csv(workspace / "results.csv", index=False, float_format="%.8f")
    print(f"Wrote {len(result)} tract rows to {workspace / 'results.csv'}")


if __name__ == "__main__":
    main()
