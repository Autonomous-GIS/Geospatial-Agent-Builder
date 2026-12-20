Implemented and validated the estimator. `results.csv` contains estimates for 495 King County tracts using both cell-inclusion settings. The decision note recommends center-based inclusion for comparative reporting and summarizes its sensitivity relative to all-touched inclusion.

- [results.csv](results.csv)
- [decision_note.md](decision_note.md)
- [analysis.py](analysis.py)
- [test_analysis.py](test_analysis.py)

Validation: `pytest -q test_analysis.py` passed (2 tests).