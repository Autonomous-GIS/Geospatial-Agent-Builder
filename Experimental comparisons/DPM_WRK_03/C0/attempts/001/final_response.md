## Deliverables

- [facilities.gpkg](sandbox:/tmp/gis_run_ohctiv1y/workspace/facilities.gpkg) — 27 hospital point features in EPSG:4326
- [audit.csv](sandbox:/tmp/gis_run_ohctiv1y/workspace/audit.csv) — row-level inclusion and data-quality audit for all 1,703 input records
- [decision_note.md](sandbox:/tmp/gis_run_ohctiv1y/workspace/decision_note.md) — selection rationale, findings, and limitations
- [analysis.py](sandbox:/tmp/gis_run_ohctiv1y/workspace/analysis.py) — reproducible workflow

**Findings:** 27 records were included as OPEN; one Broward record marked CLOSED was excluded. All included locations fall within the supplied Broward boundary, and all have valid coordinates and positive whole-number bed counts. Reported beds total 6,715. A key limitation: every included record’s `name` field is `Florida`, so facility-specific names are not available in this source.