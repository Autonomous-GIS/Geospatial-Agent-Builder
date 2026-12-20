# DFW hospital locations — map audit

## Deliverables
- `dfw_hospitals_map.png` — final map with county boundaries, county labels, status symbols, and county totals.
- `map_comparison.png` — initial point scatter and improved map using the same records.

## Scope and method
- **Study geography:** the 11-county Dallas–Fort Worth metropolitan grouping used here: Collin, Dallas, Denton, Ellis, Hunt, Johnson, Kaufman, Parker, Rockwall, Tarrant, and Wise counties.
- **Record selection:** `hospitals.csv` rows with `state == TX` and the reported `county` in that list. No status filter: open and closed facilities are both shown.
- **Selected records:** 178 (from 1703 rows in the supplied CSV); 163 marked OPEN and 15 marked CLOSED. Hospital IDs are unique in the selection; repeated coordinates: 0.
- **Coordinates:** all selected rows have coordinates; longitude range -97.787743 to -95.896044, latitude range 32.306725 to 33.231285. The counties GeoJSON declares EPSG:4326. CSV coordinates were treated as EPSG:4326 based on the latitude/longitude columns and plausible values; the CSV itself does not provide a CRS declaration.
- **Analysis/display CRS:** EPSG:32614 (UTM zone 14N), suitable for this local DFW extent. County boundaries and points were projected for mapping.
- **County totals:** computed by point-in-polygon assignment against the supplied county geometry, not from the CSV's county text. Each selected point matched exactly one of the 11 polygons; unassigned: 0; total assigned: 178.

| County | Geographically assigned locations |
|---|---:|
| Collin | 29 |
| Dallas | 58 |
| Denton | 18 |
| Ellis | 3 |
| Hunt | 3 |
| Johnson | 1 |
| Kaufman | 3 |
| Parker | 2 |
| Rockwall | 3 |
| Tarrant | 55 |
| Wise | 3 |

## Quality checks and findings
- All 178 selected coordinate pairs fell within the 11 target county polygons; there were no missing or empty point geometries. No boundary point was left unassigned by the `within` test.
- The CSV county field disagrees with the county containing the coordinate for **3 records**. The `county_fips` field disagrees with the spatial county GEOID for **2 records**. The map retains the selected rows and uses geographic assignment for county totals, so such cases are placed according to their coordinates rather than silently removed.
- County counts sum to 178, reconciling to the selected-record total. Status summary reconciles to 163 OPEN + 15 CLOSED = 178 records.

## Comparison / evaluation
- **Initial representation:** a single-color scatter of longitude/latitude points. It communicates a broad pattern, but has no administrative context, does not distinguish operating status, and can obscure how many records fall in each county.
- **Improved representation:** projected point map with county outlines and labels, distinct markers for OPEN vs CLOSED, plus a horizontal count chart. The comparison holds the filtered dataset constant; the improvement is explanatory context, not a change in the observed records.
- The count bars are **record counts**, not population-adjusted rates. The point map is a display of recorded locations, not KDE, a statistically tested hotspot map, service accessibility, capacity, or health risk. Marker overlap can still hide nearby sites.

## Limitations
- No observation date or reference period is provided in the inputs, so these are records as supplied, not a time-stamped current inventory.
- County selection relies on the CSV's state/county fields, while displayed county totals rely on geometry. Data-field disagreements are noted above.
- The CSV coordinate reference system is assumed from its fields; no independent positional-accuracy or facility identity validation was possible from the supplied files alone.
- Counts do not account for beds, facility size, population, travel time, health-service demand, or completeness of reporting. Interpret the map descriptively only.
