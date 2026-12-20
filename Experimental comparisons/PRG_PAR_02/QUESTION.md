# PRG_PAR_02

**Task family:** Programming & Implementation

**Reasoning type:** Assumptions & Parameter Reasoning

**Focus:** Preserve raster semantics during reprojection

## Question

Build a reusable Python utility preparing compatible Centre County, Pennsylvania, elevation and land-cover rasters for joint analysis. Deliver `align_study_rasters.py`, `centre_elevation_aligned.tif`, `centre_landcover_aligned.tif`, and `grid_checks.json`.

## Provided inputs

- `elevation_pa.tif` — `statewide/terrain/usgs_3dep_1arcsec_pa_statewide.tif`
- `landcover_pa.tif` — `statewide/landcover/annual_nlcd_2024_pa_statewide_30m.tif`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `align_study_rasters.py`
- `centre_elevation_aligned.tif`
- `centre_landcover_aligned.tif`
- `grid_checks.json`
