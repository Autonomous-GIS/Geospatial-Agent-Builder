# DPM_SEL_05

**Task family:** Data Preparation & Management

**Reasoning type:** Selection & Method Choice

**Focus:** Data model for monitoring sites and observations

## Question

Prepare a reusable 2024 Pennsylvania PM2.5 dataset that distinguishes physical monitoring locations from their daily observations and supports reliable county comparisons. Decide how uncertain site identities and inconsistent geographic assignments should be represented, and document the records that remain usable. Deliver `sites.gpkg`, `observations.csv`, `decision_note.md` (maximum 400 words) and `analysis.py`.

## Provided inputs

- `pm25_daily.csv` — `Benchmark/real_data_v1/environment/epa_pm25_daily_2023_2024_five_states.csv`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `sites.gpkg`
- `observations.csv`
- `decision_note.md`
- `analysis.py`
