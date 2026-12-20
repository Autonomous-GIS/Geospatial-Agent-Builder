Created **[pm25_key_audit.csv](sandbox:/tmp/gis_run_u2eoupxm/workspace/pm25_key_audit.csv)**.

The CSV retains one row per Pennsylvania source record and adds source-row lineage, monitoring-location and location-day keys, a source-observation key, key multiplicities, and an identity assessment. It is grouped by location and day for audit, but it does **not** average multiple measurements into one daily value.

**Record counts and identity findings**
- The input contains **278,056** rows; **91,805** have Pennsylvania state FIPS 42.
- Those Pennsylvania records cover **50 monitoring locations** and **32,537 location-days**, from 2023-01-01 through 2024-12-31.
- There are **no identical Pennsylvania records** under the source fields.
- A key using location + day + POC alone repeats for **43,149 pairs**. Each pair contains one `1 HOUR` record and one `24-HR BLK AVG` record. These are different-duration summaries, so proximity of values does not establish duplicate identity; both are retained.
- The remaining **5,507** records are unique by location + day + POC in this file. All **91,805** rows are unique under the audit key, which also includes sample duration.

The input does not provide a separate authoritative observation or sample ID. Accordingly, the audit distinguishes records using the available fields and flags same-location/day/POC records with different durations as **not confirmed duplicates** rather than removing them.