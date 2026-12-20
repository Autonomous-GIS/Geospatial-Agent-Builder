**Completed and validated:** all 1,765 tracts have a nearest assignment among the 1,604 recorded OPEN hospitals. The final test suite passes (**7 passed**).

- [results.csv](results.csv)
- [decision_note.md](decision_note.md) — 318 words
- [analysis.py](analysis.py)
- [test_analysis.py](test_analysis.py)

The analysis uses Census internal points and WGS84 ellipsoidal distances. Independent checks found that raw degree-based ranking changes 110 assignments; a spherical approximation changes one close assignment. The note explains these metric sensitivities and the limits of the supplied inventory.