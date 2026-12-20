**Deliverables** are saved in `AGENT_WORKSPACE`:

- [results.csv](sandbox:/tmp/gis_run_1w4q6is6/workspace/results.csv)
- [decision_note.md](sandbox:/tmp/gis_run_1w4q6is6/workspace/decision_note.md)
- [analysis.py](sandbox:/tmp/gis_run_1w4q6is6/workspace/analysis.py)
- [test_analysis.py](sandbox:/tmp/gis_run_1w4q6is6/workspace/test_analysis.py)

The results cover 1,765 unique tracts. The analysis uses Census internal points and WGS84 ellipsoidal straight-line distance to all supplied OPEN hospital records. Sensitivity checks found four planar-versus-geodesic assignment changes and one Haversine-versus-geodesic change; the decision note explains the close competitor distances and origin-proxy effects. **All 7 tests pass.**

Distances are not travel times. The undated hospital input includes records from only five states, so results represent nearest among the supplied records, not necessarily every nearby facility.