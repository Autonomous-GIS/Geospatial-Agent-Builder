import os
w=os.environ['AGENT_WORKSPACE']
text='''# DFW hospital-location map audit

## Deliverables

- `dfw_hospitals_map.png` — final county-referenced map (2149 × 2045 px).
- `map_comparison.png` — initial/final side-by-side design comparison (2524 × 1454 px).
- `map_audit.md` — this audit.

## Scope and selection

The geographic scope is the 11 Texas counties used here for the Dallas–Fort Worth metropolitan area: Collin, Dallas, Denton, Ellis, Hunt, Johnson, Kaufman, Parker, Rockwall, Tarrant, and Wise. The supplied `counties.geojson` was filtered to those county names and Texas (`STATEFP=48`); all 11 matching polygons were present. Hospital records were restricted to `state=TX`, then selected when their recorded longitude/latitude fell **within** one of those county polygons. This spatial selection avoids relying on the hospital table's county text where it conflicts with the mapped location. It produced **178 records**.

| County (from point-in-polygon) | Records |
|---|---:|
| Dallas | 58 |
| Tarrant | 55 |
| Collin | 29 |
| Denton | 18 |
| Ellis | 3 |
| Hunt | 3 |
| Kaufman | 3 |
| Rockwall | 3 |
| Wise | 3 |
| Parker | 2 |
| Johnson | 1 |
| **Total** | **178** |

## Data checks

- Selected records: **178**; unique hospital IDs: **178**; duplicate IDs: **0**.
- Status: **163 OPEN**, **15 CLOSED**. Both statuses are retained and distinguished on the final map.
- All selected coordinates were numeric and within valid longitude/latitude ranges; no duplicate coordinate pairs were found among the selected records.
- **Three records have a county-name attribute that disagrees with the county polygon containing their coordinate.** They are plotted at their recorded coordinates and assigned geographically for the summary above:

| Hospital ID | Table county | Table county FIPS | Coordinate falls in | Note |
|---:|---|---:|---|---|
| 44275080 | Dallas | 48085 | Collin | FIPS matches mapped county; name differs |
| 53476262 | Denton | 48121 | Tarrant | Name and FIPS differ from mapped county |
| 9675010 | Dallas | 48121 | Denton | FIPS matches mapped county; name differs |

The point geometry, source county names, and FIPS are not perfectly consistent; the map's county-level counts therefore use point-in-polygon results, not the source county text. This choice assumes the supplied coordinates and county polygons are the better basis for geographic assignment; it does not establish which conflicting source attribute is correct.

## Cartographic construction and comparison

Both comparison panels use the same 178 records, extent, and projected coordinate system, so the comparison isolates design changes. The initial representation is a deliberately simple, uniform red point plot over faint county outlines: it gives little orientation/context and does not encode status. The improved version uses a pale county fill and stronger boundaries, county labels, teal circles for OPEN records, rust squares for CLOSED records, a north arrow, a 10-mile scale bar, a clear title/count hierarchy, and a concise source/interpretation caveat. It uses **EPSG:3081 (NAD83 / Texas Centric Albers Equal Area)** for the map display; the supplied GeoJSON is in geographic coordinates and was reprojected for plotting.

**Evaluation:** the final map is easier to orient geographically, identifies county context, and makes status legible while preserving each point. It is not a complete fix for point overlap: the dense Dallas–Tarrant–Collin–Denton cluster obscures some nearby symbols. A future analytical version could add a zoomed inset, interactive selection, or a carefully disclosed aggregation/inset strategy rather than moving the recorded coordinates on the overview map.

## Limitations and provenance

Inputs were the read-only `hospitals.csv` and `counties.geojson` supplied with the task. The hospital table's `source` field lists three Texas sources (167, 10, and 1 selected records respectively), but the inputs provide no common observation date or data dictionary. The map depicts **recorded locations**, not an independently verified or necessarily complete census of hospitals; OPEN/CLOSED status, source currency, positional accuracy, facility definitions, and omissions were not independently verified. County-boundary vintage/authority is not documented in the supplied GeoJSON. The county set is the task's DFW metropolitan-county scope and excludes surrounding counties outside that 11-county definition.
'''
path=os.path.join(w,'map_audit.md'); open(path,'w').write(text)
print(path,os.path.getsize(path)); print(os.listdir(w))