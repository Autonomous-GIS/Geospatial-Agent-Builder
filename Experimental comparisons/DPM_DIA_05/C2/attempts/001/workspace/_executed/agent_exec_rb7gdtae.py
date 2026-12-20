from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
note='''# King County road extract: QA decision

## Decision
**Conditionally usable for documented, feature-based length screening; not trustworthy as a cleaned unique-road mileage inventory or a routable network.** The supplied layer has no date/version or source-method metadata. The inventory is selected by `county_geoid=53033`; the supplied county polygon is a separate boundary diagnostic. No topology was invented.

## Evidence
The King selection contains 66,653 non-empty, valid `LineString` records in EPSG:4326. Every `LINEARID` is unique inside the selection, but each record is a separate feature/segment (median measured length 535 ft; 3,327 are under 100 ft). Exact endpoint coincidence between distinct features occurs at 23,401 coordinate locations involving 43,711 features; this is a candidate adjacency signal, not proof of a junction or route continuity.

At EPSG:2926 (Washington South, US survey feet), record-summed length is **15,157.70 mi**. Exact normalized geometry comparison finds 416 equal-geometry groups (846 rows; 430 excess rows), including 402 pairs and 14 triples. All groups differ in attributes; these may encode aliases, route/class distinctions or duplication, so none were removed. Separately, 90 King `LINEARID`s also occur as exactly equal geometries in another county’s source records (50 in 53061, 26 in 53037, 14 in 53053); county mosaics can double-count them.

Against the supplied King polygon, 65,804 lines are covered, 334 intersect but are not fully covered, and 515 are disjoint. 848 records have more than 1 ft outside; their outside portions total **171.73 mi**. The intersected portion totals **14,985.97 mi**. This mismatch may reflect boundary attribution, transboundary geometry, or boundary/source differences; evidence does not resolve which. Endpoint proximity to the boundary is not a basis for snapping.

## Use and limits
For mapped-area length summaries, explicitly state whether using the county-assigned whole lines or the polygon-intersected length; treat both as record-based estimates, not deduplicated road mileage. Review equal-geometry candidates before any exclusions. Do not use endpoint coincidence or 2D crossings as graph links: grade separation, direction, access and restrictions are absent. No snapping, merging, clipping or repair was applied, avoiding artificial terminals and unsupported connectivity.

## Deliverables
`roads_reviewed.gpkg` preserves source geometries/attributes and adds length, boundary, duplicate-group and endpoint screening fields. `audit.csv` is a row-level companion with source row, hashes and QA metrics. `analysis.py` reproduces both from the supplied inputs. Length overlays are diagnostic fields only; output road geometries remain unmodified.
'''
(W/'decision_note.md').write_text(note)
print('words',len(note.split()))