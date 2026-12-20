# VAI_VAL_04

**Task family:** Validation & Interpretation

**Reasoning type:** Validation & Interpretation

**Focus:** Validate a monitor-neighborhood population claim

## Question

Evaluate the claim that Allegheny County, Pennsylvania, residents within 5 km of a PM2.5 monitoring site have measured exposure. Use 2024 Pennsylvania monitors, including sites outside the county, and tract populations to report defensible bounds. Deliver `population_claim_check.csv`, `decision_note.md` (maximum 400 words), and `analysis.py`.

---

*The side-by-side review CSV retains original prompts for audit; only the revised prompts omit geographic codes.*

## Provided inputs

- `pm25_daily.csv` — `Benchmark/real_data_v1/environment/epa_pm25_daily_2023_2024_five_states.csv`
- `tracts_pa.gpkg` — `statewide/census/tracts_2024_pa.gpkg`
- `acs_pa.csv` — `statewide/census/acs_2024_5yr_tracts_pa.csv`

## Expected outputs

- `population_claim_check.csv`
- `decision_note.md`
- `analysis.py`
