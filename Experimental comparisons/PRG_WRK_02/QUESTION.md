# PRG_WRK_02

**Task family:** Programming & Implementation

**Reasoning type:** Multi-step Workflow Construction

**Focus:** Terrain analysis by land-cover context

## Question

Build a reusable GIS Python workflow comparing terrain steepness between developed and other land-cover areas in Travis County, Texas. Deliver `terrain_cover_pipeline.py`, `travis_terrain_cover.csv`, `grid_metadata.json`, and lightweight unit tests.

## Provided inputs

- `elevation_tx.tif` — `statewide/terrain/usgs_3dep_1arcsec_tx_statewide.tif`
- `landcover_tx.tif` — `statewide/landcover/annual_nlcd_2024_tx_statewide_30m.tif`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `terrain_cover_pipeline.py`
- `travis_terrain_cover.csv`
- `grid_metadata.json`
