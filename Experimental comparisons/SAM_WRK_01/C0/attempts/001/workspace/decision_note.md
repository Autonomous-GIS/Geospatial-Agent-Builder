# Centre County tract-level association

**Result.** Spearman's rank correlation between estimated tract poverty rate and developed-land share is **ρ = 0.509** (two-sided p = 0.0007857; complete-case n = 40). This is a moderately positive monotonic association in these tract estimates; it is descriptive and does not establish causation.

**Coverage.** The county contains 41 tracts. Poverty estimates support a rate for 40/41 tracts; 41/41 have a calculated land-cover share. The correlation uses the 40 tracts with both measures. Raster coverage averages 100.0% of raster cells sampled within tract boundaries (pixel-center rule); see per-tract coverage fields in the CSV.

**Measures.** Poverty rate = `below_poverty_est / poverty_universe_est × 100`, rather than below-poverty count divided by total population. Developed-land share = pixels with land-cover classes 21–24 divided by valid (nonzero) land-cover pixels inside each tract × 100. Raster cells are assigned by their center (`all_touched=False`) after projecting tract geometries to the raster CRS. Zero-valued pixels are treated as unmapped/nodata and excluded from the denominator. Missing/invalid poverty denominators produce missing rates; no imputation was used. Correlation is unweighted, so each tract contributes equally; tract estimates and spatial dependence warrant caution in interpreting the p-value.
