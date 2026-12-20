Implemented and validated the estimator. All requested files are in `AGENT_WORKSPACE`:

- [results.csv](results.csv) — results for 495 King County tracts
- [decision_note.md](decision_note.md) — 307 words
- [analysis.py](analysis.py)
- [test_analysis.py](test_analysis.py)

**Reporting recommendation:** use the cell-center share consistently for tract comparisons; treat all-touched as a sensitivity alternative. Conventional shares use each rule’s own valid-cell denominator. The CSV also includes a paired diagnostic using a shared center/all-touched union denominator.

Across tracts, the median absolute difference between rules is 0.158 percentage points; the maximum is 3.333 points. All three tests pass, and no tract shares are missing.

**Limitation:** the raster has no product, vintage, or class legend in its inspected metadata. Codes 21–24 are treated as developed classes under an NLCD-style assumption, which should be verified before substantive interpretation or temporal comparison.