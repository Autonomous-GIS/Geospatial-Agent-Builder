Implemented and verified the estimator. `results.csv` contains 495 unique King County tracts, with no missing shares; the center and all-touched shares differ for 343 tracts. The synthetic tests pass, including checks for NoData exclusion and a sliver with no center-included cells.

- [results.csv](sandbox:/tmp/gis_run_6oqpqpc5/workspace/results.csv)
- [decision_note.md](sandbox:/tmp/gis_run_6oqpqpc5/workspace/decision_note.md) — 285 words
- [analysis.py](sandbox:/tmp/gis_run_6oqpqpc5/workspace/analysis.py)
- [test_analysis.py](sandbox:/tmp/gis_run_6oqpqpc5/workspace/test_analysis.py)

The note recommends `center_share` for comparative reporting and `all_touched_share` for sensitivity analysis. Class codes 21–24 are treated as developed, but that interpretation—and the raster’s vintage—cannot be confirmed from the supplied raster metadata.