# DPM_WRK_05

**Task family:** Data Preparation & Management

**Reasoning type:** Multi-step Workflow Construction

**Focus:** County road and population inventory

## Question

Produce a reproducible, GIS-ready 2024 Washington county inventory combining mapped road infrastructure and population. Ensure county results remain comparable where road features cross administrative boundaries, and report the geographic and data-quality limitations of the inventory. Deliver `county_roads.csv`, `county_roads.gpkg`, `decision_note.md` (maximum 400 words) and `analysis.py`.

## Provided inputs

- `roads_wa.gpkg` — `statewide/transport/roads_2024_wa.gpkg`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`
- `county_population.csv` — `Benchmark/pilot/data/core/county_population_2024.csv`

## Expected outputs

- `county_roads.csv`
- `county_roads.gpkg`
- `decision_note.md`
- `analysis.py`
