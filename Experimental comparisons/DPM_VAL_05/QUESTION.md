# DPM_VAL_05

**Task family:** Data Preparation & Management

**Reasoning type:** Validation & Interpretation

**Focus:** Tract income and poverty coverage integrity

## Question

Validate a Harris County, Texas, tract dataset for geographic comparison of estimated poverty and income. Account for unmatched geography, unavailable ACS estimates, and the population and land area represented by usable records; assess whether the resulting coverage is sufficient for countywide claims. Deliver `validated_tracts.gpkg`, `coverage_audit.csv`, `decision_note.md` (maximum 400 words) and `analysis.py`.

## Provided inputs

- `tracts_tx.gpkg` — `statewide/census/tracts_2024_tx.gpkg`
- `acs_tx.csv` — `statewide/census/acs_2024_5yr_tracts_tx.csv`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `validated_tracts.gpkg`
- `coverage_audit.csv`
- `decision_note.md`
- `analysis.py`
