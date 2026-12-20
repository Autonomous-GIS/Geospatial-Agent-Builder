import os, textwrap
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Estimate tract-level association of poverty and developed land in Centre County, PA.

Inputs: acs_pa.csv, tracts_pa.gpkg, landcover_pa.tif in AGENT_DATA_DIR.
Outputs: tract_results.csv and decision_note.md in AGENT_WORKSPACE.
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds, Window
from rasterio.features import geometry_mask
from scipy.stats import spearmanr

DATA = os.environ["AGENT_DATA_DIR"]
OUT = os.environ["AGENT_WORKSPACE"]
COUNTY = "027"  # Centre County
STATE = "42"   # Pennsylvania


def main():
    acs_path = os.path.join(DATA, "acs_pa.csv")
    tract_path = os.path.join(DATA, "tracts_pa.gpkg")
    raster_path = os.path.join(DATA, "landcover_pa.tif")

    tracts = gpd.read_file(tract_path)
    tracts = tracts[(tracts["STATEFP"].astype(str).str.zfill(2) == STATE) &
                    (tracts["COUNTYFP"].astype(str).str.zfill(3) == COUNTY)].copy()
    tracts["GEOID"] = tracts["GEOID"].astype(str).str.zfill(11)
    if tracts.empty:
        raise ValueError("No Centre County, PA tracts found")

    acs = pd.read_csv(acs_path, dtype={"GEOID": str, "state": str, "county": str})
    acs["GEOID"] = acs["GEOID"].str.zfill(11)
    acs = acs[(acs["state"].str.zfill(2) == STATE) &
              (acs["county"].str.zfill(3) == COUNTY)].copy()
    # Keep only the fields used here; preserve absent/missing estimates as nulls.
    estimates = acs[["GEOID", "total_population_est", "poverty_universe_est",
                     "below_poverty_est"]].drop_duplicates("GEOID")

    lc_rows = []
    with rasterio.open(raster_path) as src:
        tracts = tracts.to_crs(src.crs)
        raster_bounds = Window(0, 0, src.width, src.height)
        nodata = src.nodata
        for row in tracts.itertuples():
            geom = row.geometry
            win = from_bounds(*geom.bounds, transform=src.transform).round_offsets().round_lengths()
            win = win.intersection(raster_bounds)
            if win.width <= 0 or win.height <= 0:
                sampled = np.empty(0, dtype="uint8")
            else:
                arr = src.read(1, window=win)
                inside = geometry_mask([geom.__geo_interface__], out_shape=arr.shape,
                                       transform=src.window_transform(win), invert=True,
                                       all_touched=False)
                sampled = arr[inside]
            valid = sampled > 0
            if nodata is not None:
                valid &= sampled != nodata
            developed = valid & np.isin(sampled, [21, 22, 23, 24])
            lc_rows.append({
                "GEOID": str(row.GEOID).zfill(11),
                "raster_pixels_sampled": int(sampled.size),
                "landcover_valid_pixels": int(valid.sum()),
                "landcover_unmapped_pixels": int(sampled.size - valid.sum()),
                "developed_pixels": int(developed.sum()),
                "landcover_pixel_coverage_pct": (100 * valid.sum() / sampled.size
                                                  if sampled.size else np.nan),
                "developed_land_share_pct": (100 * developed.sum() / valid.sum()
                                              if valid.sum() else np.nan),
            })

    result = tracts[["GEOID", "NAME", "ALAND", "AWATER"]].copy()
    result = result.merge(estimates, on="GEOID", how="left", validate="one_to_one")
    result = result.merge(pd.DataFrame(lc_rows), on="GEOID", how="left", validate="one_to_one")
    result = result.rename(columns={"NAME": "tract_name", "ALAND": "land_area_m2",
                                    "AWATER": "water_area_m2"})
    denom = pd.to_numeric(result["poverty_universe_est"], errors="coerce")
    below = pd.to_numeric(result["below_poverty_est"], errors="coerce")
    result["poverty_rate_pct"] = np.where(denom > 0, 100 * below / denom, np.nan)

    # Stable, useful output order; one record for every county tract, including missing ACS.
    cols = ["GEOID", "tract_name", "land_area_m2", "water_area_m2",
            "total_population_est", "poverty_universe_est", "below_poverty_est",
            "poverty_rate_pct", "raster_pixels_sampled", "landcover_valid_pixels",
            "landcover_unmapped_pixels", "landcover_pixel_coverage_pct",
            "developed_pixels", "developed_land_share_pct"]
    result = result[cols].sort_values("GEOID").reset_index(drop=True)
    pairs = result[["poverty_rate_pct", "developed_land_share_pct"]].dropna()
    rho, p = spearmanr(pairs["poverty_rate_pct"], pairs["developed_land_share_pct"])
    result.to_csv(os.path.join(OUT, "tract_results.csv"), index=False, float_format="%.6f")

    acs_n = int(result["poverty_rate_pct"].notna().sum())
    lc_n = int(result["developed_land_share_pct"].notna().sum())
    both_n = len(pairs)
    cov = result["landcover_pixel_coverage_pct"].dropna()
    mean_cov = cov.mean() if len(cov) else float("nan")
    note = f"""# Centre County tract-level association

**Result.** Spearman's rank correlation between estimated tract poverty rate and developed-land share is **ρ = {rho:.3f}** (two-sided p = {p:.4g}; complete-case n = {both_n}). This is a moderately positive monotonic association in these tract estimates; it is descriptive and does not establish causation.

**Coverage.** The county contains {len(result)} tracts. Poverty estimates support a rate for {acs_n}/{len(result)} tracts; {lc_n}/{len(result)} have a calculated land-cover share. The correlation uses the {both_n} tracts with both measures. Raster coverage averages {mean_cov:.1f}% of raster cells sampled within tract boundaries (pixel-center rule); see per-tract coverage fields in the CSV.

**Measures.** Poverty rate = `below_poverty_est / poverty_universe_est × 100`, rather than below-poverty count divided by total population. Developed-land share = pixels with land-cover classes 21–24 divided by valid (nonzero) land-cover pixels inside each tract × 100. Raster cells are assigned by their center (`all_touched=False`) after projecting tract geometries to the raster CRS. Zero-valued pixels are treated as unmapped/nodata and excluded from the denominator. Missing/invalid poverty denominators produce missing rates; no imputation was used. Correlation is unweighted, so each tract contributes equally; tract estimates and spatial dependence warrant caution in interpreting the p-value.
"""
    with open(os.path.join(OUT, "decision_note.md"), "w", encoding="utf-8") as f:
        f.write(note)
    print(f"Wrote {len(result)} tracts; ACS={acs_n}, landcover={lc_n}, pairs={both_n}; rho={rho:.6f}")

if __name__ == "__main__":
    main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print(os.path.join(ws,'analysis.py'))