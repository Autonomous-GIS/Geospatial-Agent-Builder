# FND_WRK_03

**Task family:** Foundational GIS Reasoning

**Reasoning type:** Multi-step Workflow Construction

**Focus:** A geographic accounting system

## Question

Produce tract-level and independent countywide accounts of population and developed land in Pennsylvania. Reconcile county totals with the tract aggregates and explain material differences. Deliver `tract_accounts.csv`, `county_reconciliation.csv`, and `workflow.md`.

## Provided inputs

- `tracts_pa.gpkg` — `statewide/census/tracts_2024_pa.gpkg`
- `acs_pa.csv` — `statewide/census/acs_2024_5yr_tracts_pa.csv`
- `landcover_pa.tif` — `statewide/landcover/annual_nlcd_2024_pa_statewide_30m.tif`
- `county_population.csv` — `Benchmark/pilot/data/core/county_population_2024.csv`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `tract_accounts.csv`
- `county_reconciliation.csv`
- `workflow.md`
