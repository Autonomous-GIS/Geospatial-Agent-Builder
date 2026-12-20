Created the three deliverables in `AGENT_WORKSPACE`:

- `nearest_hospital.py` — reusable function and command-line runner
- `king_nearest_hospital.csv` — results for **495 King County tracts**
- `test_nearest.py` — four unit tests

The analysis uses tract points-on-surface, projected planar distances in EPSG:32610, and recorded **OPEN Washington** hospitals. Since the inputs did not specify cutoffs, the CSV compares **10 km** and **25 km**; a tract is “near” at or below a cutoff. The results classify 473 tracts as near at 10 km and 493 at 25 km; 20 change classification. All four tests pass.