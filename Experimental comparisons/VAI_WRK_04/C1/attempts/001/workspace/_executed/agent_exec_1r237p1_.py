import os, textwrap
w=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Developed-land tally and proportional tract-to-county reconciliation.

Inputs are read-only in AGENT_DATA_DIR. Outputs are written to AGENT_WORKSPACE.
Definition: land-cover classes 21-24 are developed; class 0 / raster NoData is
excluded. Pixel centers determine inclusion. Tracts are clipped to the county
polygon before rasterization, so no tract count comes from outside the county.
"""
from pathlib import Path
import os
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds, Window

DATA = Path(os.environ.get("AGENT_DATA_DIR", "input"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
RASTER = DATA / "landcover_pa.tif"
COUNTIES = DATA / "counties.geojson"
TRACTS = DATA / "tracts_pa.gpkg"
DEVELOPED = {21, 22, 23, 24}
COUNTY_GEOID = "42027"  # Centre County, Pennsylvania


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    counties = gpd.read_file(COUNTIES)
    cf = counties.loc[counties["GEOID"].astype(str) == COUNTY_GEOID]
    if len(cf) != 1:
        raise ValueError(f"Expected one county GEOID {COUNTY_GEOID}; got {len(cf)}")
    tracts = gpd.read_file(TRACTS)
    tf = tracts.loc[(tracts["STATEFP"].astype(str) == "42") &
                    (tracts["COUNTYFP"].astype(str) == "027")].copy()
    if tf.empty:
        raise ValueError("No Centre County tracts found")

    with rasterio.open(RASTER) as src:
        if src.crs is None:
            raise ValueError("Land-cover raster has no CRS")
        target_crs = src.crs
        county_geom = cf.to_crs(target_crs).geometry.iloc[0]
        tf = tf.to_crs(target_crs).sort_values("GEOID").reset_index(drop=True)
        clipped = [g.intersection(county_geom) for g in tf.geometry]
        if any(g is None or not g.is_valid for g in clipped):
            raise ValueError("Invalid tract geometry after clipping")

        # Crop around the county to avoid reading the statewide raster.
        rawwin = from_bounds(*county_geom.bounds, transform=src.transform)
        r0, c0 = int(np.floor(rawwin.row_off)), int(np.floor(rawwin.col_off))
        r1 = int(np.ceil(rawwin.row_off + rawwin.height))
        c1 = int(np.ceil(rawwin.col_off + rawwin.width))
        r0, c0 = max(0, r0), max(0, c0)
        r1, c1 = min(src.height, r1), min(src.width, c1)
        if r1 <= r0 or c1 <= c0:
            raise ValueError("County does not overlap the raster")
        win = Window(c0, r0, c1-c0, r1-r0)
        arr_ma = src.read(1, window=win, masked=True)
        arr = np.asarray(arr_ma.data)
        valid = ~np.ma.getmaskarray(arr_ma)
        if src.nodata is not None:
            valid &= arr != src.nodata
        transform = src.window_transform(win)

        county_mask = rasterize(
            [(county_geom, 1)], out_shape=arr.shape, transform=transform,
            fill=0, all_touched=False, dtype="uint8").astype(bool)
        zone_shapes = [(geom, i+1) for i, geom in enumerate(clipped)
                       if not geom.is_empty]
        zones = rasterize(
            zone_shapes, out_shape=arr.shape, transform=transform,
            fill=0, all_touched=False, dtype="int32")
        supported = valid & county_mask
        developed = np.isin(arr, list(DEVELOPED))
        county_land = supported
        county_dev = supported & developed
        land_px = int(county_land.sum())
        dev_px = int(county_dev.sum())
        if land_px == 0 or dev_px == 0:
            raise ValueError("No valid/developed pixels found in county footprint")

        pixel_area_m2 = abs(src.transform.a * src.transform.e -
                            src.transform.b * src.transform.d)
        if pixel_area_m2 <= 0:
            raise ValueError("Invalid pixel area")
        tract_land = np.zeros(len(tf), dtype=np.int64)
        tract_dev = np.zeros(len(tf), dtype=np.int64)
        for i in range(len(tf)):
            zm = zones == i+1
            tract_land[i] = np.count_nonzero(zm & valid)
            tract_dev[i] = np.count_nonzero(zm & valid & developed)

        raw_sum = int(tract_dev.sum())
        if raw_sum <= 0:
            raise ValueError("No developed pixels in tract support; cannot scale")
        factor = dev_px / raw_sum
        adjusted = tract_dev.astype(np.float64) * factor
        # Diagnostics are useful for interpreting the source-boundary mismatch.
        unassigned_land = int(np.count_nonzero(county_land & (zones == 0)))
        unassigned_dev = int(np.count_nonzero(county_dev & (zones == 0)))

    area_km2 = pixel_area_m2 / 1e6
    area_ac = pixel_area_m2 / 4046.8564224
    rows = []
    for i, row in tf.iterrows():
        tland = int(tract_land[i]); tdev = int(tract_dev[i])
        raw_km2 = tdev * area_km2
        adj_km2 = adjusted[i] * area_km2
        rows.append({
            "GEOID": str(row.GEOID),
            "tract_name": row.get("NAMELSAD", row.get("NAME", "")),
            "tract_valid_land_pixels": tland,
            "tract_valid_land_km2": tland * area_km2,
            "developed_pixels_raw": tdev,
            "developed_area_raw_km2": raw_km2,
            "developed_area_raw_acres": tdev * area_ac,
            "developed_pct_of_valid_land_raw": (100*tdev/tland if tland else np.nan),
            "county_reconciliation_factor": factor,
            "developed_area_reconciled_km2": adj_km2,
            "developed_area_reconciled_acres": adjusted[i] * area_ac,
            "developed_pct_of_valid_land_reconciled": (100*adjusted[i]/tland if tland else np.nan),
            "county_direct_developed_pixels": dev_px,
            "county_direct_developed_km2": dev_px * area_km2,
            "county_direct_developed_acres": dev_px * area_ac,
            "county_valid_land_pixels": land_px,
            "county_valid_land_km2": land_px * area_km2,
            "county_direct_developed_pct_of_valid_land": 100*dev_px/land_px,
        })
    import pandas as pd
    csv_path = OUT / "tract_reconciliation.csv"
    pd.DataFrame(rows).to_csv(csv_path, index=False, float_format="%.10f")

    reconciliation_error = float(adjusted.sum() - dev_px)
    if abs(reconciliation_error) > 1e-8:
        raise AssertionError(f"Reconciliation failed: pixel-equivalent residual {reconciliation_error}")
    if int(tf.shape[0]) != 41:
        raise ValueError(f"Expected 41 Centre County tracts, found {len(tf)}")
    note = f"""# Centre County developed-land reconciliation

**Definition and method.** Developed land is land-cover classes 21–24 (developed open space through high intensity). Pixel values are treated as categorical classes, and class 0 / raster NoData is excluded. Classify 30 m raster pixel centers against the county footprint and tracts clipped to that footprint; calculate area from the raster's projected pixel area. The direct county statistic is calculated independently from the county polygon. Tract raw totals are then multiplied proportionally by the direct-county/raw-tract sum ratio. This preserves tract shares and forces the adjusted tract sum to the direct county total; adjusted values can be fractional pixel equivalents.

- County direct developed area: **{dev_px*area_km2:,.3f} km²** ({dev_px*area_ac:,.1f} acres), **{100*dev_px/land_px:.2f}%** of valid mapped county land.
- Sum of raw tract developed area: **{raw_sum*area_km2:,.3f} km²** ({raw_sum:,} pixel equivalents).
- Proportional reconciliation factor: **{factor:.9f}**; reconciled tract sum residual: **{reconciliation_error:.3g} pixel equivalents**.
- County valid mapped land: {land_px:,} pixels; {unassigned_land:,} valid land pixels ({100*unassigned_land/land_px:.2f}%) fall outside the rasterized clipped tract support. Of these, {unassigned_dev:,} pixels are developed.

**Interpretation.** The tract and county boundaries do not perfectly partition the county at raster-pixel-center scale, so raw totals are not expected to equal the independent county tally. Reconciliation is a proportional accounting adjustment, not a claim that omitted boundary pixels belong to any particular tract. Percentages use each tract's valid rasterized land pixels as denominator; interpret with the support gap in mind. NoData is not treated as undeveloped. Results rely on the supplied raster's class coding and geography vintage.
"""
    note_path = OUT / "decision_note.md"
    note_path.write_text(note, encoding="utf-8")
    print(f"Wrote {csv_path} ({len(rows)} tracts) and {note_path}")
    print(f"County developed {dev_px} px; raw tracts {raw_sum} px; factor {factor:.9f}; residual {reconciliation_error:.3g}")

if __name__ == "__main__":
    main()
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print('wrote analysis.py')