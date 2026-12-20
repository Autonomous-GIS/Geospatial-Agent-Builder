# Decision note — Pima County OPEN hospital facilities

**Decision: PASS for faithful record preservation; geographic membership caveat.** Created `validated_facilities.gpkg` (layer `validated_facilities`), projected to **EPSG:32612 — WGS 84 / UTM zone 12N (metres)**. The input was `hospitals.csv` (SHA-256 `c6f9ec3e40f763a66e29af61d1cf8fb21db2466ff2c2165cf1fc22338f193444`) and the boundary reference was `counties.geojson`.

Selection was the exact recorded-field filter `state=AZ`, `county=Pima`, `county_fips=4019`, `status=OPEN`; it yielded **21 of 1703** source rows. The output is considered record-faithful only if the validation checks pass: count, `hospital_id` key set, all original attribute values and parsed field types by key, declared CRS, point geometry, and inverse-projection coordinate comparison (1e-8 degrees). Result: **0 failed checks**; see `validation.csv` for the machine-readable results. No source records were modified.

**Geographic caveat:** the supplied county polygon covers 20/21 selected point locations. 1 record(s) fall outside that polygon: hospital_id(s) 7885739. This is a warning, not an automatic deletion: the requested population is explicitly *recorded* Pima OPEN facilities, so all attribute-qualified records were retained. Review the outlier's source coordinate/county attribution before asserting physical location in Pima County.

The CSV does not declare a CRS. Latitude/longitude were interpreted as WGS84 based on the field names, plausible ranges, and alignment with the supplied EPSG:4326 county polygon (20/21 points covered); this remains an assumption, not independent CRS confirmation. This establishes structural and source-record preservation against the supplied files, not real-world facility existence/status, positional accuracy, completeness of the source inventory, or authoritative legal/administrative location. Hospital subtype was not further filtered; every row meeting the explicit status/county fields was preserved.

Reproduction: `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set. Runtime versions: Python 3.11.17, pandas 2.3.3, GeoPandas 1.2.0, Shapely 2.2.0, Pyogrio 0.12.1, pyproj 3.7.2.
