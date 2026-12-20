#!/usr/bin/env python3
"""Centre County tract poverty–developed cover association.
Inputs are read-only files in AGENT_DATA_DIR; outputs go to AGENT_WORKSPACE.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from scipy.stats import spearmanr

DATA = Path(os.environ["AGENT_DATA_DIR"])
OUT = Path(os.environ["AGENT_WORKSPACE"])
COUNTY_GEOID_PREFIX = "42027"  # Pennsylvania state 42, Centre County 027
DEVELOPED_CODES = {21, 22, 23, 24}  # assumed standard NLCD developed codes; input legend not supplied
WATER_CODE = 11  # assumed standard NLCD open-water code; exclude from land-share denominator

acs = pd.read_csv(DATA / "acs_pa.csv", dtype={"GEOID": "string"})
tracts = gpd.read_file(DATA / "tracts_pa.gpkg")
if not acs.GEOID.is_unique or not tracts.GEOID.is_unique:
    raise ValueError("GEOID must be unique in each source")
tracts["GEOID"] = tracts.GEOID.astype("string")
tracts = tracts.loc[tracts.GEOID.str.startswith(COUNTY_GEOID_PREFIX)].copy()
acs = acs.loc[acs.GEOID.str.startswith(COUNTY_GEOID_PREFIX)].copy()
if len(tracts) == 0 or len(acs) == 0:
    raise ValueError("No Centre County tract records found")
if not tracts.geometry.is_valid.all() or tracts.geometry.is_empty.any():
    raise ValueError("Invalid or empty Centre County geometry")
if not acs.GEOID.is_unique or not tracts.GEOID.is_unique:
    raise ValueError("Filtered tract identifiers are not unique")

# Area denominator/coverage uses equal-area EPSG:5070. Raster shares use valid
# raster pixels whose centers fall inside each tract (all_touched=False).
tracts_area = tracts.to_crs("EPSG:5070")
tract_area = dict(zip(tracts_area.GEOID, tracts_area.geometry.area))
records = []
with rasterio.open(DATA / "landcover_pa.tif") as src:
    if src.crs is None or src.nodata is None:
        raise ValueError("Raster CRS and explicit nodata value are required")
    if src.count != 1:
        raise ValueError("Expected a single-band categorical raster")
    tr = tracts.to_crs(src.crs)
    cell_area = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d)
    for row in tr.itertuples():
        # Masked array preserves the source nodata mask; do not treat it as class 0.
        arr, _ = mask(src, [row.geometry.__geo_interface__], crop=True,
                      all_touched=False, filled=False)
        values = arr[0].compressed()
        valid_n = int(values.size)
        dev_n = int(np.isin(values, list(DEVELOPED_CODES)).sum()) if valid_n else 0
        land_n = int(np.count_nonzero(values != WATER_CODE)) if valid_n else 0
        water_n = int(np.count_nonzero(values == WATER_CODE)) if valid_n else 0
        records.append({
            "GEOID": row.GEOID,
            "valid_pixel_count": valid_n,
            "developed_pixel_count": dev_n,
            "valid_land_pixel_count_excl_water": land_n,
            "water_pixel_count_assumed_code_11": water_n,
            "valid_mapped_area_m2": valid_n * cell_area,
            "tract_polygon_area_m2": tract_area[row.GEOID],
            "raster_coverage_pct": (100 * valid_n * cell_area / tract_area[row.GEOID]
                                    if tract_area[row.GEOID] > 0 else np.nan),
            "developed_share_valid_mapped_pct": (100 * dev_n / valid_n if valid_n else np.nan),
            "developed_share_valid_land_pct": (100 * dev_n / land_n if land_n else np.nan),
        })

cover = pd.DataFrame(records)
# Key-based merge (never row-order alignment); retain all geography/source rows.
out = tracts[["GEOID", "NAME", "NAMELSAD", "ALAND", "AWATER"]].merge(
    acs[["GEOID", "poverty_universe_est", "below_poverty_est"]],
    on="GEOID", how="outer", validate="one_to_one", indicator="acs_match")
out = out.merge(cover, on="GEOID", how="left", validate="one_to_one", indicator="cover_match")
out["poverty_rate_est_pct"] = 100 * out.below_poverty_est / out.poverty_universe_est.where(out.poverty_universe_est > 0)
out["poverty_data_status"] = np.where(out.poverty_universe_est > 0, "observed estimate", "missing/zero denominator")
out["cover_data_status"] = np.where(out.valid_pixel_count.fillna(0) > 0, "valid raster pixels", "no valid raster pixels")

paired = out[["poverty_rate_est_pct", "developed_share_valid_land_pct"]].replace([np.inf, -np.inf], np.nan).dropna()
if len(paired) < 2:
    rho, pvalue = np.nan, np.nan
else:
    stat = spearmanr(paired.poverty_rate_est_pct, paired.developed_share_valid_land_pct)
    rho, pvalue = float(stat.statistic), float(stat.pvalue)
# Write auditable one-row-per-tract table, retaining unmatched/missing records.
out.to_csv(OUT / "tract_results.csv", index=False)
coverage = out.cover_data_status.eq("valid raster pixels") & out.poverty_rate_est_pct.notna()
print(f"tracts_geometry={len(tracts)} acs_rows={len(acs)} output_rows={len(out)}")
print(f"paired_n={len(paired)} spearman_rho={rho:.6f} nominal_two_sided_p={pvalue:.6g}")
print(f"poverty_nonmissing={out.poverty_rate_est_pct.notna().sum()} raster_valid={out.cover_data_status.eq('valid raster pixels').sum()} paired_coverage={coverage.sum()}/{len(tracts)}")
print(f"raster_coverage_pct_min_median_max={out.raster_coverage_pct.min():.3f},{out.raster_coverage_pct.median():.3f},{out.raster_coverage_pct.max():.3f}")
print(f"poverty_rate_pct_min_max={out.poverty_rate_est_pct.min():.3f},{out.poverty_rate_est_pct.max():.3f}")
print(f"developed_share_valid_land_pct_min_max={out.developed_share_valid_land_pct.min():.3f},{out.developed_share_valid_land_pct.max():.3f}")
alt = out[["poverty_rate_est_pct", "developed_share_valid_mapped_pct"]].dropna()
print(f"sensitivity_all_valid_mapped_area_n={len(alt)} spearman_rho={spearmanr(alt.iloc[:,0],alt.iloc[:,1]).statistic:.6f}")
print(f"unmatched_ACS={int((out.acs_match!='both').sum())} unmatched_cover={int((out.cover_match!='both').sum())}")
