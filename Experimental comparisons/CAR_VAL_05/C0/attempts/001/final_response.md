**All four deliverables are ready:**

- [map.png](sandbox:/tmp/gis_run_j5c1k4sv/workspace/map.png)
- [map_data.csv](sandbox:/tmp/gis_run_j5c1k4sv/workspace/map_data.csv)
- [decision_note.md](sandbox:/tmp/gis_run_j5c1k4sv/workspace/decision_note.md) — 251 words
- [analysis.py](sandbox:/tmp/gis_run_j5c1k4sv/workspace/analysis.py)

Validation found **50 distinct county/site locations** across **32 counties**. All plotted coordinates matched their reported county FIPS when checked against the supplied county polygons. The displayed site means were independently recomputed from the daily observations; every CSV value agreed within **0.000001 µg/m³**.

The summaries resolve paired `1 HOUR` and `24-HR BLK AVG` records by retaining `1 HOUR`, average POCs within each site-day, then average observed days. Coverage ranges from **106 to 366 days** per site. The note explains this method and the key geographic limitation: monitoring points are not county-wide or population-weighted estimates.