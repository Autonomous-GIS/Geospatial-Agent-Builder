# Coconino County developed-land denominator check

- **All valid mapped cells:** 535,453 developed / 53,679,359 valid = **0.997503%**.
- **Nonwater valid cells:** 535,453 developed / 53,617,137 nonwater valid = **0.998660%**.
- **Difference (nonwater minus all-valid):** **0.001158 percentage points** (about 0.1158 basis points).

**Recommendation:** Use the nonwater-valid denominator when the intended statistic is the developed share of nonwater land. The all-valid denominator includes mapped water and therefore answers the different question of developed cover as a share of all mapped valid surface. Here removing 62,222 water cells raises the estimate slightly; developed-cell counts do not change.

**Method:** County GEOID 04005 was projected from the GeoJSON-declared CRS into the raster CRS (EPSG:5070); cells were assigned to the county by pixel-center inclusion (`all_touched=False`). Raster value 0 is nodata and excluded. Developed is the sum of codes 21–24; water is code 11. Counts are cells (30 m raster; equal-area grid), and percentages are developed cells divided by the specified valid-cell denominator. The inputs provide no class legend, so these code meanings follow the standard NLCD convention. Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to regenerate the CSV and this note.
