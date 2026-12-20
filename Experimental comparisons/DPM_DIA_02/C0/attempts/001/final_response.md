Created **`pm25_key_audit.csv`**: [Download the audit](sandbox:/tmp/gis_run_ewdnwnva/workspace/pm25_key_audit.csv)

The file has **32,537 rows**, one per Pennsylvania monitoring-location/day key (`state-county-site` + local date). It retains the source observations for each day in a JSON field, including POC, sample duration, PM2.5 value, units, and observation count; it does not average across POCs or sample durations.

**Record counts and identity findings**
- The input contained **278,056** rows overall; filtering to Pennsylvania (state FIPS **42**) retained **91,805** rows, covering **50** monitoring locations in **32** counties from 2023-01-01 through 2024-12-31.
- Those rows comprise **43,739** `1 HOUR`, **43,149** `24-HR BLK AVG`, and **4,917** `24 HOUR` observations.
- A key that omits sample duration—location + POC + date—would show **43,149 repeated key groups**. Each is a paired `1 HOUR` and `24-HR BLK AVG` record, so treating those as duplicate observations would discard distinct source records.
- With sample duration included, the source identity key (location + POC + date + sample duration + units) has **91,805 distinct identities and zero duplicate identities**.
- Of the location-days, **31,688** contain multiple source rows and **849** contain one. Multiple rows are retained and explained by POCs and/or durations, not collapsed into a single reading.

The CSV reports these counts and the identity assessment per location-day.