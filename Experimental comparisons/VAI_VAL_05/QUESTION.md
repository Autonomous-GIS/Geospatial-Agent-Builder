# VAI_VAL_05

**Task family:** Validation & Interpretation

**Reasoning type:** Validation & Interpretation

**Focus:** Can monitors represent resident PM2.5 exposure?

## Question

Evaluate the claim that 2024 PM2.5 readings at monitoring sites adequately describe the conditions experienced by King County, Washington, residents. Quantify how monitoring locations relate to populated tracts and developed land, and distinguish the available geographic evidence from unsupported exposure claims. Deliver `results.csv`, `decision_note.md` (maximum 400 words) and `analysis.py`.

## Provided inputs

- `pm25_daily.csv` — `Benchmark/real_data_v1/environment/epa_pm25_daily_2023_2024_five_states.csv`
- `tracts_wa.gpkg` — `statewide/census/tracts_2024_wa.gpkg`
- `acs_wa.csv` — `statewide/census/acs_2024_5yr_tracts_wa.csv`
- `landcover_wa.tif` — `statewide/landcover/annual_nlcd_2024_wa_statewide_30m.tif`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `results.csv`
- `decision_note.md`
- `analysis.py`
