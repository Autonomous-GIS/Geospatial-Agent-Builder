# FND_SEL_03

**Task family:** Foundational GIS Reasoning

**Reasoning type:** Selection & Method Choice

**Focus:** Population near hospitals

## Question

Estimate the number of Centre County, Pennsylvania, residents living within 10 km of a recorded OPEN hospital, including facilities outside the county. Compare defensible population bounds with a point estimate and assess its reliability. Deliver `population_reach.csv`, `coverage.gpkg`, and `decision_note.md`.

## Provided inputs

- `tracts_pa.gpkg` — `statewide/census/tracts_2024_pa.gpkg`
- `acs_pa.csv` — `statewide/census/acs_2024_5yr_tracts_pa.csv`
- `hospitals.csv` — `Benchmark/pilot/data/core/hospitals_five_states.csv`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `population_reach.csv`
- `coverage.gpkg`
- `decision_note.md`
