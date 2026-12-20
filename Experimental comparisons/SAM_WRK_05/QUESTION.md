# SAM_WRK_05

**Task family:** Spatial Analysis & Modeling

**Reasoning type:** Multi-step Workflow Construction

**Focus:** Contiguous poor-access tract clusters

## Question

Identify geographically connected groups of Pinal County, Arizona, tracts that combine relatively high estimated poverty with limited geographic proximity to recorded OPEN hospitals. Summarize the populations and locations of these groups, and assess whether the pattern is robust enough for local field review. Deliver `clusters.gpkg`, `cluster_summary.csv`, `decision_note.md` (maximum 400 words) and `analysis.py`.

## Provided inputs

- `tracts_az.gpkg` — `statewide/census/tracts_2024_az.gpkg`
- `acs_az.csv` — `statewide/census/acs_2024_5yr_tracts_az.csv`
- `hospitals.csv` — `Benchmark/pilot/data/core/hospitals_five_states.csv`

## Expected outputs

- `clusters.gpkg`
- `cluster_summary.csv`
- `decision_note.md`
- `analysis.py`
