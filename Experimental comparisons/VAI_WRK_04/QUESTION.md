# VAI_WRK_04

**Task family:** Validation & Interpretation

**Reasoning type:** Multi-step Workflow Construction

**Focus:** Reconcile tract and county raster accounts

## Question

Calculate developed-land statistics for Centre County, Pennsylvania, tracts and a corresponding county footprint, then reconcile tract totals with a direct county result. Deliver `tract_reconciliation.csv`, `decision_note.md` (maximum 400 words), and `analysis.py`.

## Provided inputs

- `landcover_pa.tif` — `statewide/landcover/annual_nlcd_2024_pa_statewide_30m.tif`
- `tracts_pa.gpkg` — `statewide/census/tracts_2024_pa.gpkg`
- `counties.geojson` — `Benchmark/pilot/data/core/counties_five_states.geojson`

## Expected outputs

- `tract_reconciliation.csv`
- `decision_note.md`
- `analysis.py`
