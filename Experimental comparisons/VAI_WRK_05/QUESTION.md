# VAI_WRK_05

**Task family:** Validation & Interpretation

**Reasoning type:** Multi-step Workflow Construction

**Focus:** County road measures versus tract hospital proximity

## Question

Assess whether county-level differences in mapped road provision between King and Pierce counties, Washington, are consistent with tract-level differences in geographic proximity to recorded OPEN hospitals. Identify where county indicators obscure local variation and explain the limits of the comparison. Deliver `results.csv`, `decision_note.md` (maximum 400 words) and `analysis.py`.

## Provided inputs

- `roads_wa.gpkg` — `statewide/transport/roads_2024_wa.gpkg`
- `tracts_wa.gpkg` — `statewide/census/tracts_2024_wa.gpkg`
- `acs_wa.csv` — `statewide/census/acs_2024_5yr_tracts_wa.csv`
- `hospitals.csv` — `Benchmark/pilot/data/core/hospitals_five_states.csv`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`
- `county_population.csv` — `Benchmark/pilot/data/core/county_population_2024.csv`

## Expected outputs

- `results.csv`
- `decision_note.md`
- `analysis.py`
