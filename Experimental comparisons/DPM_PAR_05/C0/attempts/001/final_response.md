Created and validated the four deliverables in `AGENT_WORKSPACE`:

- [facilities.gpkg](facilities.gpkg) — 29 retained OPEN records, with original source attributes, analysis fields, and a King County boundary layer.
- [audit.csv](audit.csv) — one row per retained record, with proximity-group assignments and scenario metrics.
- [decision_note.md](decision_note.md) — 333 words; explains the location and unknown-bed sensitivity analyses.
- [analysis.py](analysis.py) — regenerates the deliverables from the read-only inputs.

The location scenarios yield 29 groups with no exact-coordinate repeats, 28 groups at 100 m, and 27 at 200 m. Of the 29 records, 25 report beds; their recorded total is 5,433. The four unknown values remain missing, not zero-imputed.