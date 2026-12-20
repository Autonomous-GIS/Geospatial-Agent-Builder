# 2024 Travis County physical PM2.5 monitoring-site inventory

## Scope and method

Source: `pm25_daily.csv` (daily PM2.5 records) and `counties.geojson` (Travis County, GEOID 48453). Included records dated in calendar year 2024 whose longitude/latitude point is covered by the county polygon; boundary points are included. GeoJSON coordinates were treated as WGS84 longitude/latitude. All selected records' recorded FIPS agree with Travis County (48/453).

Physical site identity was represented by the recorded state/county/site number (`state_fips-county_fips-site_num`); POC was treated as a monitor designation, not a separate physical site. Coordinate identity was tested independently by latitude/longitude rounded to four decimal places. The CSV contains one row per recorded site ID, its POC and observation summary, rounded coordinate key(s), the number of IDs sharing those keys, and discrepancy flags. Daily record counts are input rows, not necessarily unique samples.

## Findings

The inventory contains **3 identifier-defined sites** in **2151 daily records**, and **3 distinct four-decimal coordinate keys**. No identifier/coordinate grouping discrepancies were found at four-decimal rounding. Therefore the two approaches yield the same number of groups; inspect row-level flags and key membership rather than treating rounded coordinates as authoritative identity. The inventory is limited to sites represented in this input during 2024; it is not evidence of all operating physical monitors or of continuity beyond the year.

## Identity caveat

A rounded-coordinate match is a comparison proxy, not proof that records are the same site: rounding can merge nearby facilities, and coordinate changes can reflect reporting precision or relocation. The available file has no site names, explicit crosswalk, accuracy metadata, or relocation history. Preserve source identifiers and review any flagged cases before merging.
