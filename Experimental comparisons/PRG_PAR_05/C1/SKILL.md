# Raster zonal statistics and boundary-cell treatment

Reusable knowledge for a Python GIS agent. This skill covers a general specialty, not a particular question, dataset or location. Select methods according to the objective, available evidence and uncertainty.

## Domain knowledge
Zonal raster estimates depend on cell inclusion rules. A cell-center rule and an all-touched rule may differ especially for narrow or small polygons.

## Geographic reasoning
Determine whether the target is sampled class frequency or footprint area. Inclusion at zone edges matters relative to pixel size.

## Method selection
Implement at least two well-defined cell inclusion options; maintain one common valid cell mask and denominator for comparison.

## Python tools and resources
Rasterio and NumPy for rasters and zone masks, rasterstats or exactextract when installed, pytest for small synthetic examples.

## Domain safeguards
Do not treat categorical class codes as a continuous variable, conflate NoData with zero or compare values from misaligned grids.

## Adaptive validation and interpretation
Test a square raster with hand-calculated edge cells, sliver polygons and class totals; inspect sensitivity in the smallest zones.

Use relevant sections flexibly; disclose assumptions and explain why the result answers the geographic question. This skill was authored from internal model knowledge only, without external research or citations.
