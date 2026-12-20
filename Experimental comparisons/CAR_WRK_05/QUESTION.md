# CAR_WRK_05

**Task family:** Cartography & Visualization

**Reasoning type:** Multi-step Workflow Construction

**Focus:** Monitor geography and surrounding land cover

## Question

Prepare coordinated maps showing recorded 2024 PM2.5 monitoring sites in King County, Washington, and the surrounding developed-land context. Make geographic gaps in monitoring legible without depicting unobserved areas as having low pollution, and document the displayed values and limitations. Deliver `monitor_map.png`, `landcover_context_map.png`, `mapped_values.csv`, `decision_note.md` (maximum 400 words) and `analysis.py`.

## Provided inputs

- `pm25_daily.csv` — `Benchmark/real_data_v1/environment/epa_pm25_daily_2023_2024_five_states.csv`
- `landcover_wa.tif` — `statewide/landcover/annual_nlcd_2024_wa_statewide_30m.tif`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `monitor_map.png`
- `landcover_context_map.png`
- `mapped_values.csv`
- `decision_note.md`
- `analysis.py`
