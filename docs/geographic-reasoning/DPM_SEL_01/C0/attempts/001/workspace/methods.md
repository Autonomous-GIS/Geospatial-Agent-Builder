# Arizona hospitals GIS dataset — methods

## Deliverables and source inputs
- `az_hospitals.gpkg` contains two EPSG:4326 layers: `hospitals` (point features) and `az_counties` (Arizona county polygons with summaries).
- `import_checks.csv` records input counts and key quality checks.
- Inputs: `hospitals.csv` and `counties.geojson` supplied with the task. The hospital table is mixed-state; only records with state `AZ` were included. 1,559 non-Arizona records were excluded; 144 Arizona records retained.

## Processing
- Source longitude and latitude were used as x/y coordinates without reprojection or coordinate edits; points are stored in EPSG:4326.
- The source `county_fips` numeric values were converted to five-character text (for example, `4013` → `04013`) to preserve join-ready county identifiers.
- County polygons were selected from `counties.geojson` using `STATEFP=04`. All 15 Arizona county polygons are included, including counties with no hospital table records.
- County summary counts use the source-reported padded `county_fips`, not a spatial reassignment. Summary fields are `hospital_count`, `open_count`, `closed_count`, `beds_reported`, `beds_known_count`, `beds_missing_count`, and `coord_mismatch_count`. `beds_reported` sums non-null source bed values; it is NULL if no bed values are reported. Missing values were not converted to zero.
- Hospital source attributes are preserved, with `county_fips` normalized to text and an added Boolean `county_match` indicating whether the point is covered by the polygon for its reported FIPS. Geometry is not moved if this check fails.

## Data-quality notes
- 2 Arizona point(s) fall outside their reported county polygon and are retained as supplied; see `county_match` and `coord_mismatch_count` for review. They were not silently reassigned.
- There are 41 missing bed values. The `staff` field is entirely missing in Arizona rows; trauma data are also incomplete. Nulls remain null.
- The source `name` field has 1 distinct value(s) among Arizona records (value: Arizona). It does not provide usable facility names in this extract. It is preserved as source data and should not be used as a hospital label; `hospital_id` is the available record identifier.
- County summaries describe the supplied table, not necessarily a complete/current inventory. A county with zero records means no matching Arizona source rows, not proof that no hospital exists there. Bed totals are only sums of reported values.

## Validation
See `import_checks.csv` for counts and pass/warn outcomes. Output layer counts and coordinate CRS were checked after writing. No source files were modified.
