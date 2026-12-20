# Washington county roads and population inventory (2024)

## Decision and method
One record per Washington county (39), keyed by five-digit Census GEOID. The supplied 2024 population table is joined to `counties.geojson` by GEOID. All 374,761 WA line records in `roads_wa.gpkg` (`state_code=WA`) are retained; the source `county_geoid` is not used for allocation. Each line is intersected with county polygons, and only its in-county portion contributes to that county. Length is measured geodesically on the WGS84 ellipsoid (km). The rate is road km per 1,000 residents; it is descriptive, not an accessibility or connectivity measure.

## Results and checks
The inventory totals 276,307.083 km and 7,958,180 residents. County totals range from 1,128.164 km (Wahkiakum) to 24,195.662 km (King). Rates range from 10.339 km/1,000 (King) to 1,306.948 (Ferry). All 39 GEOIDs matched uniquely; county geometries are valid. County clipping reconciles with the line length inside the county-polygon union within 0.00002 m; no county overlap greater than 1 m² was detected. About 393.6 km (0.142%) of source line length is outside the supplied county union and is excluded. The GPKG contains the county polygons and inventory attributes in EPSG:4326; CSV contains the same attributes without geometry.

## Limitations
Inputs are supplied local files, not independently verified. The road layer has no documented as-of date, and the population table does not document its estimation method or exact reference date; “2024” is the supplied field label, not proof of temporal alignment. `RTTYP` is missing on 153,851 records (41.1%); 354 records repeat `LINEARID` and were retained because feature-level duplicates were not established. Thus totals represent supplied centerline geometry—not unique roads, lane-km, road condition, capacity, access, or network connectivity. Small-scale geometry/positional error, boundary vintage differences, and omitted linework are not quantified.

## Reproduce
Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set; requires GeoPandas, pandas, Fiona, Shapely and PyProj. The script validates keys, geometry and length reconciliation before writing outputs.
