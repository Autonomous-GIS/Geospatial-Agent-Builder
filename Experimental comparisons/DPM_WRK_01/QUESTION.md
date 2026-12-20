# DPM_WRK_01

**Task family:** Data Preparation & Management

**Reasoning type:** Multi-step Workflow Construction

**Focus:** County health-service summary pipeline

## Question

Create a reproducible dataset for every Texas county combining recorded hospital-service statistics with 2024 population estimates. Deliver `tx_county_services.csv`, `tx_county_services.gpkg`, and `build_services.py`.

## Provided inputs

- `hospitals.csv` — `Benchmark/pilot/data/core/hospitals_five_states.csv`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`
- `county_population.csv` — `Benchmark/pilot/data/core/county_population_2024.csv`

## Expected outputs

- `tx_county_services.csv`
- `tx_county_services.gpkg`
- `build_services.py`
