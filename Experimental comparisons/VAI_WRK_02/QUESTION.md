# VAI_WRK_02

**Task family:** Validation & Interpretation

**Reasoning type:** Multi-step Workflow Construction

**Focus:** Validate a multi-raster study-area summary

## Question

Evaluate the geographic area of Coconino County, Arizona, that is represented by both the supplied elevation and land-cover rasters for joint analysis. Deliver `coconino_joint_coverage.json`, `joint_coverage.tif`, and `fitness_for_use.md`.

## Provided inputs

- `elevation_az.tif` — `statewide/terrain/usgs_3dep_1arcsec_az_statewide.tif`
- `landcover_az.tif` — `statewide/landcover/annual_nlcd_2024_az_statewide_30m.tif`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `coconino_joint_coverage.json`
- `joint_coverage.tif`
- `fitness_for_use.md`
