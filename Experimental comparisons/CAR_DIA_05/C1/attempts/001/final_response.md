## Deliverables

- [Original map: total mapped road length](sandbox:/tmp/gis_run_00_ymdh3/workspace/original_map.png)
- [Revised map: mapped road length per 1,000 residents](sandbox:/tmp/gis_run_00_ymdh3/workspace/revised_map.png)
- [County data, rates, ranks, and duplicate-geometry sensitivity](sandbox:/tmp/gis_run_00_ymdh3/workspace/map_data.csv)
- [Decision note](sandbox:/tmp/gis_run_00_ymdh3/workspace/decision_note.md) — 308 words
- [Reproducible analysis script](sandbox:/tmp/gis_run_00_ymdh3/workspace/analysis.py)

Total mapped road length is a useful measure of road **stock**, but not a fair stand-alone comparison of provision because counties differ in population and land area. The revised map normalizes the same length measure by 2024 population; the CSV also includes road length per land area as another comparison.

The ranking changes are meaningful but not proof of underserved service: King ranks first by total length and last per resident; Pierce shifts from fourth by total length to third-lowest per resident. Wahkiakum has the lowest total but ranks tenth per resident. High rural per-capita values can reflect sparse populations and long networks, not necessarily good access.

The supplied road vintage is undocumented. Also, exact duplicate line geometries within counties contribute about 12,236 km—4.4% of the feature-sum total. I retained supplied features for the main maps and included a deduplicated sensitivity in the CSV; neither map measures connectivity, quality, capacity, access, or travel demand.