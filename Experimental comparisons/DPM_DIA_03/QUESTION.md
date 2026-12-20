# DPM_DIA_03

**Task family:** Data Preparation & Management

**Reasoning type:** Diagnosis & Recovery

**Focus:** Diagnose why two rasters cannot be stacked directly

## Question

Determine whether the supplied Centre County, Pennsylvania, elevation and land-cover rasters can be analyzed together directly, and recommend a suitable joint-analysis setup. Deliver `results.csv`, `decision_note.md` (maximum 400 words), and `analysis.py`.

## Provided inputs

- `elevation_pa.tif` — `statewide/terrain/usgs_3dep_1arcsec_pa_statewide.tif`
- `landcover_pa.tif` — `statewide/landcover/annual_nlcd_2024_pa_statewide_30m.tif`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `results.csv`
- `decision_note.md`
- `analysis.py`
