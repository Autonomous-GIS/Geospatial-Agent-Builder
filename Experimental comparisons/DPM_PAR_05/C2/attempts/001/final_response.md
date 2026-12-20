Created in `AGENT_WORKSPACE`:

- `facilities.gpkg` — `open_records` layer with all 29 selected source records and original attributes preserved.
- `audit.csv` — scenario metrics, jurisdiction check, and nearby-location pair details.
- `decision_note.md` — 335 words.
- `analysis.py` — script to reproduce the outputs.

The supplied county polygon contains all 29 selected points. There are 29 distinct source IDs and 29 exact-coordinate groups; a 100 m proximity rule gives 28 location groups, not a verified facility count. Reported beds sum to 5,433 across 25 records; 4 records (13.8%) have unknown beds and remain missing. The source provides no status reference date, so `OPEN` is recorded status, not independently confirmed current operation.