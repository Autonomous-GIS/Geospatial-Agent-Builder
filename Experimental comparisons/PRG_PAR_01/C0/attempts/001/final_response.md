Implemented the requested deliverables in the workspace:

- [nearest_hospital.py](sandbox:/tmp/gis_run_nn2lz0lh/workspace/nearest_hospital.py) — reusable function with configurable thresholds; defaults to 5 and 10 miles.
- [king_nearest_hospital.csv](sandbox:/tmp/gis_run_nn2lz0lh/workspace/king_nearest_hospital.csv) — results for 495 King County tracts.
- [test_nearest.py](sandbox:/tmp/gis_run_nn2lz0lh/workspace/test_nearest.py) — four tests; all pass.

The function assigns each tract to the nearest recorded OPEN Washington hospital using great-circle distance from the tract’s Census internal point. “Near” includes distances equal to the threshold. With the default cutoffs, 447 tracts are Near within 5 miles and 490 are Near within 10 miles.