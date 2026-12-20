## Diagnosis

The disagreement has a strong **processing-seam signature**, rather than the pattern expected from two smoothly varying interpolations. The rasters share the same EPSG:5070 grid (268 × 254 cells; about 2.26 km per cell) and the same valid-data mask. On the 43,766 shared valid cells, Candidate B differs from IDW8 by exactly **0 or +2 raster units**:

- 30,819 cells are unchanged.
- 12,947 cells (29.6% of the valid footprint; approximately 66,168 km² in the projected grid) are +2.
- The offset starts abruptly at grid column 182, around easting 1,687,621 m, and extends eastward.

That sharp, grid-aligned step is consistent with a regional additive offset or processing seam. The supplied files do not establish its cause. Candidate B has no method-table entry or embedded unit tag; interpreting its +2 raster-unit difference as **+2 µg/m³** assumes it uses the same intended concentration units as IDW8.

## Monitor and method checks

The supplied layer contains 69 monitor records. Sampling the rasters at their locations returned values for 63; the other six locations fell on masked cells. At the 63 sampled monitors, Candidate B is +2 relative to IDW8 at 33 sites and unchanged at 30.

IDW8 is documented in the method table as inverse-distance weighting with 8 neighbors and power 2. Reconstructing that method at valid raster cell centers from the supplied monitors reproduced the IDW8 raster to within **4.8×10⁻⁷ raster units**. At the 63 sampled training sites, IDW8 had bias −0.004, MAE 0.046, and RMSE 0.121 µg/m³; Candidate B had bias +1.044, MAE 1.056, and RMSE 1.442 under the shared-unit assumption. These are **training-site consistency checks, not independent validation**.

The method table also lists a 4-neighbor IDW surface, but that raster is not supplied. A same-grid IDW4 reconstruction from the monitors did not match Candidate B, so Candidate B is not supported as the documented IDW4 alternative. The table mentions 18 withheld sites, but their measurements and locations were not supplied.

## Recommendation

Of the two supplied rasters, **IDW8 is the more traceable choice for screening**, because its method is documented and its raster is reproducible from the supplied training monitors. Do not interpret Candidate B’s eastern offset as an environmental difference without documentation that explains and validates it. This recommendation is provisional: the training-site checks do not establish independent predictive accuracy or suitability for exposure decisions. Request Candidate B’s method and unit provenance, and the withheld-site results, before stronger model selection or decision use.

Artifacts: `Workspace/surface_disagreement_diagnostic.png`, `Workspace/monitor_surface_comparison.csv`, and `Workspace/surface_diagnostic_summary.json`.
