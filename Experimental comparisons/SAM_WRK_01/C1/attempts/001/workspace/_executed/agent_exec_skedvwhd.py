import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
code=r'''#!/usr/bin/env python3
"""Centre County, PA tract poverty–developed land association.

Inputs expected in AGENT_DATA_DIR: acs_pa.csv, tracts_pa.gpkg,
landcover_pa.tif. Outputs are written to AGENT_WORKSPACE.
Developed land is NLCD-style classes 21–24; raster value 0 is treated as
NoData. Zonal membership uses pixel centers (all_touched=False).
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds, Window
from scipy.stats import spearmanr

DATA = Path(os.environ.get("AGENT_DATA_DIR", "Data"))
OUT = Path(os.environ.get("AGENT_WORKSPACE", "."))
OUT.mkdir(parents=True, exist_ok=True)

tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": "string"})
tracts["GEOID"] = tracts["GEOID"].astype("string").str.zfill(11)
acs["GEOID"] = acs["GEOID"].astype("string").str.zfill(11)
tracts = tracts[(tracts["STATEFP"] == "42") & (tracts["COUNTYFP"] == "027")].copy()
if tracts["GEOID"].duplicated().any() or acs["GEOID"].duplicated().any():
    raise ValueError("Duplicate GEOID prevents one-to-one tract/ACS linkage")
tracts = tracts.merge(acs[["GEOID", "poverty_universe_est", "below_poverty_est"]],
                      on="GEOID", how="left", validate="one_to_one", indicator=True)
tracts["poverty_rate"] = tracts["below_poverty_est"] / tracts["poverty_universe_est"]

records = []
with rasterio.open(DATA / "landcover_pa.tif") as src:
    if tracts.crs is None:
        raise ValueError("Tract CRS is missing")
    if tracts.crs != src.crs:
        tracts = tracts.to_crs(src.crs)
    pixel_area = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d)
    for _, row in tracts.iterrows():
        geom = row.geometry
        if geom is None or geom.is_empty:
            valid_n = developed_n = 0
            tract_area = 0.0
        else:
            tract_area = float(geom.area)
            b = geom.bounds
            win = from_bounds(*b, transform=src.transform).round_offsets().round_lengths()
            col0, row0 = max(0, int(win.col_off)), max(0, int(win.row_off))
            col1 = min(src.width, int(win.col_off + win.width))
            row1 = min(src.height, int(win.row_off + win.height))
            if col1 <= col0 or row1 <= row0:
                valid_n = developed_n = 0
            else:
                win = Window(col0, row0, col1-col0, row1-row0)
                arr = src.read(1, window=win)
                inside = geometry_mask([geom], out_shape=arr.shape,
                                       transform=src.window_transform(win),
                                       invert=True, all_touched=False)
                valid = inside & (arr != src.nodata)
                valid_n = int(valid.sum())
                developed_n = int((valid & np.isin(arr, [21, 22, 23, 24])).sum())
        records.append({
            "GEOID": row.GEOID,
            "tract_area_km2": tract_area / 1e6,
            "raster_valid_pixels": valid_n,
            "raster_valid_area_km2": valid_n * pixel_area / 1e6,
            "raster_coverage_fraction": (valid_n * pixel_area / tract_area) if tract_area else np.nan,
            "developed_pixels": developed_n,
            "developed_share_valid_raster": developed_n / valid_n if valid_n else np.nan,
        })

result = tracts.drop(columns="geometry").merge(pd.DataFrame(records), on="GEOID",
                                                  how="left", validate="one_to_one")
result["poverty_rate"] = result["poverty_rate"].where(
    result["poverty_universe_est"].gt(0) & result["below_poverty_est"].notna())
result["poverty_rate_pct"] = result["poverty_rate"] * 100
result["developed_share_pct"] = result["developed_share_valid_raster"] * 100
result["raster_coverage_pct"] = result["raster_coverage_fraction"] * 100

# Keep one row per county tract, including missing outcomes/exposure for transparency.
cols = ["GEOID", "NAME", "poverty_universe_est", "below_poverty_est", "poverty_rate_pct",
        "tract_area_km2", "raster_valid_pixels", "raster_valid_area_km2",
        "raster_coverage_pct", "developed_pixels", "developed_share_pct"]
result[cols].to_csv(OUT / "tract_results.csv", index=False, float_format="%.6f")

eligible = result["poverty_rate_pct"].notna() & result["developed_share_pct"].notna()
n = int(eligible.sum())
rho, p = spearmanr(result.loc[eligible, "poverty_rate_pct"],
                   result.loc[eligible, "developed_share_pct"])
print(f"tracts={len(result)}; ACS matched={(result['_merge']=='both').sum()}; "
      f"valid raster coverage tracts={(result['raster_valid_pixels']>0).sum()}; "
      f"Spearman complete cases n={n}, rho={rho:.6f}, p={p:.6g}")
print(f"poverty missing={result['poverty_rate_pct'].isna().sum()}; "
      f"developed share missing={result['developed_share_pct'].isna().sum()}; "
      f"coverage pct min/median={result['raster_coverage_pct'].min():.2f}/"
      f"{result['raster_coverage_pct'].median():.2f}")
'''
open(p,'w').write(code)
print(p)