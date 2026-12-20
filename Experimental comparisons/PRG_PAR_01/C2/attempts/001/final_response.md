**Completed deliverables**

- [nearest_hospital.py](sandbox:/tmp/gis_run_xng5gre0/workspace/nearest_hospital.py)
- [king_nearest_hospital.csv](sandbox:/tmp/gis_run_xng5gre0/workspace/king_nearest_hospital.csv)
- [test_nearest.py](sandbox:/tmp/gis_run_xng5gre0/workspace/test_nearest.py)

The function filters the supplied tract data to King County (FIPS 53033), uses each tract’s Census internal point, and finds the closest hospital with `OPEN` status in the supplied inventory. It calculates WGS84 geodesic distance in miles and includes NEAR/FAR classifications, with the cutoff treated as inclusive.

Since no thresholds were specified, the CSV uses **10 and 25 miles**; both are configurable in the function. Of 495 tracts, 490 are NEAR at 10 miles and all 495 are NEAR at 25 miles. All four tests passed, and a full direct-distance check across the tracts and OPEN hospital records confirmed the selected minima.

These are straight-line proximity results, not travel distances or measures of access. The supplied hospital data has no stated observation date, so the results reflect the inventory provided, not a verified current hospital list.
