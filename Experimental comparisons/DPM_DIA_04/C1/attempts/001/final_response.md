LINEARID is unique across all **8,152** road records intersecting Centre County in the supplied snapshot. However, **492 exact-geometry groups (994 records)** have different LINEARIDs and different FULLNAME values; **56 groups** also differ in RTTYP. These coincident records warrant review if the inventory is meant to represent unique physical centerlines rather than distinct source records.

Recommend **LINEARID** as the key for source records in this snapshot; for a longitudinal inventory, namespace it with the source dataset and vintage. The decision note documents the scope and limitations.

- [results.csv](sandbox:/tmp/gis_run_bhudfrp7/workspace/results.csv) — all intersecting records, with validation flags and geometry-group IDs
- [decision_note.md](sandbox:/tmp/gis_run_bhudfrp7/workspace/decision_note.md)
- [analysis.py](sandbox:/tmp/gis_run_bhudfrp7/workspace/analysis.py)