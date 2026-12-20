Completed the sensitivity analysis and saved both requested deliverables:

- [Download `miami_facility_sensitivity.csv`](sandbox:/tmp/gis_run_yur9txxg/workspace/miami_facility_sensitivity.csv)
- [Download `methods.md`](sandbox:/tmp/gis_run_yur9txxg/workspace/methods.md)

The CSV contains 2,828 rows: 707 tract internal points evaluated under four eligibility definitions. Median nearest distance ranges from **2.742 km** for all recorded hospital types and statuses to **3.149 km** for the open general-acute scenarios. Restricting eligibility from all records to open general-acute-only hospitals increases nearest distance in **241 of 707 tracts**.

I exhaustively recalculated nearest destinations and geodesic distances for all tract-scenario rows. These are straight-line distances, not travel times or population-weighted estimates; the methods note documents the facility definitions, input limitations, validation, and interpretation boundaries.
