# Terrain steepness and land-cover relationships

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Slope describes local elevation change, not elevation level. Land-cover codes are nominal categories, and terrain and land cover may have different resolutions, grids and NoData patterns.

## Geographic reasoning
Thresholds depend on the intended meaning of steep terrain. A changed threshold alters the area selected, not the underlying landscape; the analyzed footprint matters.

## Method selection
Derive slope with consistent horizontal and vertical units. Compare a small number of defensible cutoffs on common valid raster cells, keeping developed-land categories explicit.

## Python tools and resources
Rasterio, NumPy and GDAL support raster alignment, slope preparation and masks; use windowed operations for large grids.

## Domain safeguards
Do not interpolate categorical class codes as continuous measurements or treat missing elevation as flat land. Avoid slope calculations from mismatched unit systems.

## Adaptive validation and interpretation
Audit grid CRS, resolution, valid overlap, category counts and percent denominators. Report how thresholds affect the conclusion.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
