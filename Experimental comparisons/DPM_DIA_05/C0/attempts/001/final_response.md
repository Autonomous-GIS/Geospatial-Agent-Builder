The extract is **conditionally usable for mapped road-length summaries after clipping and duplicate review, but not as-is for unqualified county totals or connectivity summaries**. The review found 276.3 km of King-coded linework outside the supplied county polygon, while 314 records attributed to other counties contribute 85.1 km inside it. Exact coincident clipped geometry adds 284.9 km to the gross 24,194.6 km total; that is a sensitivity measure, not an asserted correction.

The analysis-ready inventory clips all intersecting records to the supplied King County boundary, preserves source attribution, and flags duplicates rather than silently removing them. It does not assert network links.

- [roads_reviewed.gpkg](sandbox:/tmp/gis_run_k4288v_u/workspace/roads_reviewed.gpkg)
- [audit.csv](sandbox:/tmp/gis_run_k4288v_u/workspace/audit.csv)
- [decision_note.md](sandbox:/tmp/gis_run_k4288v_u/workspace/decision_note.md)
- [analysis.py](sandbox:/tmp/gis_run_k4288v_u/workspace/analysis.py)