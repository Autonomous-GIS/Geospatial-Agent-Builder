from pathlib import Path
import os,json
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Travis County tract screen — decision note

**Result.** Using the operational screen below, 9 of 290 Travis County tracts qualify. They contain an estimated 48,340 residents (county total: 1,330,015); their combined poverty universe is 37,185, with 10,903 estimated below poverty. This is a geographic screening result, not an individualized or causal risk finding.

**Rule and comparison.** “Relatively high” means a tract poverty rate at or above the 75th percentile (15.014%) among 289 tracts with valid ACS estimates. Rate = below-poverty estimate / poverty-universe estimate, not total population. “Limited proximity” means more than 10 km in straight-line distance from an in-tract representative point to the nearest record marked OPEN in the Texas inventory. Distances use EPSG:26914; nearest facilities anywhere in Texas are considered, so county borders do not truncate opportunity. Both criteria must hold. `results.csv` reports every tract, estimates, nearest record, distance, criteria and status.

| Scenario (poverty percentile; distance rule) | Qualifying tracts | Estimated population |
|---|---:|---:|
| 50th; >10 km | 14 | 71,412 |
| 75th; >5 km | 23 | 98,549 |
| **75th; >10 km (primary)** | **9** | **48,340** |
| 75th; >15 km | 4 | 16,162 |
| 90th; >10 km | 5 | 26,858 |

**Data and limits.** Inputs: `acs_tx.csv`, `tracts_tx.gpkg`, `hospitals.csv`, and `counties.geojson`; the files provide no vintage or ACS margin-of-error metadata. One tract (48453980000) has a zero poverty universe and is marked `MISSING_DATA`, not zero poverty. Tracts were selected by county GEOID; three representative points are outside the supplied county polygon, suggesting boundary-vintage/edge inconsistency. Hospital selection uses all 739 Texas records marked OPEN and does not filter service type. Every included hospital name is the generic value “Texas”; IDs/coordinates drive the match, but inventory identity, current operating status and clinical service suitability cannot be verified here. Straight-line proximity is not travel time, capacity, referral eligibility or observed use. Treat this as a parameterized screening approximation.

**Reproduction/validation.** Run `python analysis.py --input-dir "$AGENT_DATA_DIR" --output "$AGENT_WORKSPACE/results.csv" --summary "$AGENT_WORKSPACE/run_summary.json"`; run `pytest -q test_analysis.py`. Five tests passed, including numerical validity, boundary-origin/cross-boundary nearest geometry, no-facility handling and end-to-end population reconciliation.
'''
(ws/'decision_note.md').write_text(note)
print('words',len(note.split()))
# Inspect sensitivity output / note files
