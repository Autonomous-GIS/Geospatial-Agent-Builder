# PRG_WRK_05

**Task family:** Programming & Implementation

**Reasoning type:** Multi-step Workflow Construction

**Focus:** Reproducible poverty and hospital proximity screen

## Question

Build a reproducible Python workflow identifying Travis County, Texas, census tracts combining relatively high estimated poverty with limited geographic proximity to recorded OPEN hospitals. Report a tract-level comparison and population summary, with tests for the geographic and numerical results. Deliver `results.csv`, `decision_note.md` (maximum 400 words), `analysis.py` and `test_analysis.py`.

## Provided inputs

- `tracts_tx.gpkg` — `statewide/census/tracts_2024_tx.gpkg`
- `acs_tx.csv` — `statewide/census/acs_2024_5yr_tracts_tx.csv`
- `hospitals.csv` — `Benchmark/pilot/data/core/hospitals_five_states.csv`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `results.csv`
- `decision_note.md`
- `analysis.py`
- `test_analysis.py`
