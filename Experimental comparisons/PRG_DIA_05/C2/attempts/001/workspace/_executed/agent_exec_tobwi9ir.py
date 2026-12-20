from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: Arizona tract nearest recorded OPEN hospitals

**Decision.** `results.csv` reports one nearest facility per each of 1,765 Arizona tracts, measuring WGS84 ellipsoidal straight-line distance from the Census `INTPTLAT`/`INTPTLON` internal point to every supplied hospital record whose status, after trimming/case normalization, is `OPEN`. Distances are in km. All 1,604 eligible records in the supplied CSV were searched; retaining all states versus Arizona-only gives identical assignments (0/1,765 changes). No facility ties occurred. These are geographic proximity results, not drive times or a measure of access, capacity, or clinical suitability.

**Diagnosis.** Metric and origin choices explain observed assignment differences. EPSG:5070 planar distance selects a different facility in 4 tracts; geodesic nearest/runner-up gaps there are only about 11–20 m. Spherical Haversine also changes the winner for GEOID `04013104205` (geodesic distances 5.432 and 5.444 km). The ellipsoidal WGS84 geodesic is the retained measure. Replacing the Census internal point with a centroid computed in EPSG:5070 changes 25 assignments; the two origin points can be separated by up to 20.4 km in this dataset. Internal points were within their tract polygons in all cases. Thus centroid-based results are a different origin estimand, not an equivalent implementation.

**Limitations and reproduction.** The source snapshot has no date and includes records from only AZ, TX, FL, PA, and WA; omitted neighboring-state facilities may alter border-tract results, so this is nearest among *recorded* candidates only. Run `python analysis.py --data-dir "$AGENT_DATA_DIR" --output "$AGENT_WORKSPACE/results.csv"`; run tests with `python -m pytest -q test_analysis.py` (7 passed). `analysis.py` performs direct geodesic evaluation and prints sensitivity checks. `test_analysis.py` covers coordinate order and known distance, OPEN filtering, ties, row coverage, invalid data, and independent inverse-distance agreement.
'''
(w/'decision_note.md').write_text(note)
print('words',len(note.split()))
