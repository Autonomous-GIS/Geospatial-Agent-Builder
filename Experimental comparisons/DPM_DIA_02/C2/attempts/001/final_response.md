Created **[`pm25_key_audit.csv`](sandbox:/tmp/gis_run_vqtjbqoi/workspace/pm25_key_audit.csv)**. It preserves one row per Pennsylvania source record and adds the working-key group size and member row IDs, duration and observation-count details, and location/day counts. It contains 91,805 rows; no source rows were removed.

### Record counts

The input has 278,056 records across five state FIPS values. The Pennsylvania subset (`state_fips = 42`) has **91,805 records**, covering **2023-01-01 through 2024-12-31** (731 dates), **50 monitoring locations** and **32,537 location/day combinations**.

Using location (state, county, site), POC, and local date as a *working audit key* gives **48,656 key groups**:

- **5,507** groups have one source row.
- **43,149** groups have two source rows, accounting for **86,298** records.

None of the 91,805 records is an exact copy across all supplied source fields. Each two-row group contains one `1 HOUR` and one `24-HR BLK AVG` record, with different observation counts. Their PM2.5 values differ in **41,251** groups and are equal in **1,898**. These records are therefore not exact copies; whether they are alternate reporting supports or distinct products cannot be established from the available fields. Both are retained and flagged for review rather than collapsed.

The source has no authoritative observation/event identifier, replicate or QA/QC metadata, or data dictionary. Dates parse without failures and the PM2.5 units are consistent, but the working key does not prove scientific identity. The CSV is a source-row audit with location/day inventory counts—not a single selected or aggregated daily series.
