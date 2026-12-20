import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County residents within 10 km of recorded OPEN hospitals

## Result

**Point estimate: 116,604 residents** of the **158,576** residents represented by Centre County's 41 census tracts (**73.5%**), within 10 km straight-line distance of at least one recorded OPEN hospital. The defensible tract-support bounds are **95,351–143,449** (**60.1%–90.5%**).

These are estimates for **unique residents covered by the union** of facility buffers: residents in overlapping hospital buffers are counted once. The interval is an identification range arising from tract-level population totals and unknown within-tract residence locations—not a statistical confidence interval.

| Measure | Residents | Share of source county population | Meaning |
|---|---:|---:|---|
| Lower bound | 95,351 | 60.1% | Counts people in tracts entirely within the 10 km buffer union; assigns zero to partially covered tracts. |
| Area-weighted point estimate | 116,603.8 (about 116,604) | 73.5% | Allocates each tract's population in proportion to its area covered. |
| Upper bound | 143,449 | 90.5% | Counts the full population of every tract touched by the buffer union. |

## Method and scope

- **Population geography:** the 41 Pennsylvania tract polygons with GEOID prefix `42027`, matched one-to-one to `acs_pa.csv` on GEOID. Their `total_population_est` values sum to 158,576. The tract-code population geography defines the resident universe; the overlay was not clipped to a separate county polygon.
- **Facilities:** all records in `hospitals.csv` with status exactly `OPEN`, regardless of facility subtype or county. Four hospital points have 10 km buffers intersecting the Centre County tract geography: three have county FIPS `42027` and one is in **Blair County, PA** (about 7.0 km from the Centre tract union). Thus facilities outside the county were considered. Specialty records (including psychiatric and rehabilitation facilities) were retained because the request specified recorded OPEN hospitals without a subtype restriction.
- **Distance and overlap:** point locations were projected from EPSG:4326 to **EPSG:32618 (WGS 84 / UTM zone 18N)**. Each selected point received a 10,000 m Euclidean buffer (64-segment-per-quadrant circle approximation); buffers were dissolved before population overlay so covered residents are counted once. This is geometric proximity, not road travel distance, access, use, capacity, or clinical service availability.
- **Bounds and point:** lower and upper bounds follow the fully-covered/any-intersection rules in the table. The point estimate uses `tract population × (tract area intersecting buffer union / full tract area)`, assuming uniform population density within each tract. The estimate is fractional before rounding.

## Reliability and limitations

**Overall: a useful broad screening estimate, but not reliable to person-level precision or as a measure of healthcare access.** The 48,098-person spread between bounds is large, and the point estimate depends on an unverified uniform-within-tract assumption. It can misallocate population where settlement is clustered, or where tracts include substantial uninhabited, industrial, or water area. The input population file supplies no reference year/survey period, population margin of error, or additional metadata, so population vintage and sampling uncertainty cannot be quantified. Hospital records also have no snapshot date; their recorded `OPEN` status and coordinates were not independently validated. An OPEN listing does not establish that a facility is currently operating or offers a relevant service.

A geometry QA check found a substantial mismatch between the union of the 41 population tract polygons and the separate Centre County feature in `counties.geojson`: their symmetric difference is **137.3 km²** (74.2 km² in the county polygon but not in the tract union; 63.1 km² in the tract union but not the county polygon). To keep residents, population totals, and coverage on the same support, the calculation uses the county-coded tract polygons and does not clip them to that separate county boundary. The mismatch is a source/geography warning, not evidence that either file is necessarily correct at every edge.

Validation checks passed: tract and ACS GEOIDs matched one-to-one; input tract geometries were valid; tract areas form a non-overlapping partition to numerical precision; estimates lie between the bounds and within the source population total; and area-weighted estimates increased for nested 5, 10, and 15 km buffers. A local UTM-versus-geodesic spot check differed by about 0.04% (at a roughly 45.8 km check distance). These checks validate computation and selected geometry behavior, **not** the accuracy of the source population or hospital records.

Threshold sensitivity, using the same facilities, population surface, and method (scenario results, not uncertainty intervals):

| Radius | Lower | Area-weighted estimate | Upper |
|---:|---:|---:|---:|
| 5 km | 39,528 | 72,690 | 104,927 |
| 10 km | 95,351 | 116,604 | 143,449 |
| 15 km | 115,416 | 129,565 | 147,189 |

The strong radius dependence reinforces that “within 10 km” is a substantive geometric definition. If the decision concerns realistic hospital reachability, use network travel time with a defined travel mode and validated road/access assumptions, rather than interpreting these buffers as accessibility.

## Deliverables

- `population_reach.csv` — three aggregate rows (lower bound, area-weighted estimate, upper bound), with units, source/method definitions, and county-population shares.
- `coverage.gpkg` — layers `open_hospitals_10km`, `catchment_union_10km`, `centre_covered_area`, and `tract_coverage_estimates`, in EPSG:32618. The coverage area is clipped to the union of the county-coded resident tract polygons.
- `skill_task_state.json` — compact audit of definitions, inputs, checks, assumptions, and artifacts.
'''
(w/'decision_note.md').write_text(note)
# Validate delivery files and round-trip layers/CSV
import pandas as pd, geopandas as gpd
csv=pd.read_csv(w/'population_reach.csv')
print('csv rows',len(csv),'estimates',csv[['estimate_type','population_estimate']].to_dict('records'))
print('layers',gpd.list_layers(w/'coverage.gpkg').to_dict('records'))
for layer in ['open_hospitals_10km','catchment_union_10km','centre_covered_area','tract_coverage_estimates']:
    g=gpd.read_file(w/'coverage.gpkg',layer=layer)
    print(layer,len(g),g.crs.to_string(),g.geometry.is_valid.all())
print('decision note bytes',(w/'decision_note.md').stat().st_size)
