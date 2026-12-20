# DPM_DIA_05

**Task family:** Data Preparation & Management

**Reasoning type:** Diagnosis & Recovery

**Focus:** Geometric fitness of a local road extract

## Question

Assess whether the supplied King County, Washington, road extract is trustworthy for mapped road-length and connectivity-related summaries. Investigate geometry fragmentation, repeated records, and boundary behavior where relevant, and deliver an auditable analysis-ready inventory without asserting unsupported network links. Deliver `roads_reviewed.gpkg`, `audit.csv`, `decision_note.md` (maximum 400 words) and `analysis.py`.

## Provided inputs

- `roads_wa.gpkg` — `statewide/transport/roads_2024_wa.gpkg`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `roads_reviewed.gpkg`
- `audit.csv`
- `decision_note.md`
- `analysis.py`
