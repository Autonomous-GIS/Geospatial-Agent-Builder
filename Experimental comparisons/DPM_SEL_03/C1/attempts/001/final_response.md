Completed and validated the three deliverables:

- [results.csv](sandbox:/tmp/gis_run_v1b_vanb/workspace/results.csv) — one row per feature selected by either method, with selection flags, disagreement class, and length diagnostics.
- [decision_note.md](sandbox:/tmp/gis_run_v1b_vanb/workspace/decision_note.md) — 263 words.
- [analysis.py](sandbox:/tmp/gis_run_v1b_vanb/workspace/analysis.py) — reproduces the outputs from the read-only inputs.

**Comparison:** county-code selection returned 8,123 features; mapped intersection returned 8,152. They agree on 7,930 and disagree on 415: 193 code-only and 222 mapped-only.

**Recommendation:** For county length reporting, select by mapped intersection, clip to the county boundary, then measure in a suitable projected CRS. The raw clipped feature-length total is 6,696.45 km. The note flags exact-geometry repeats that should be reviewed before reporting unique-road mileage.