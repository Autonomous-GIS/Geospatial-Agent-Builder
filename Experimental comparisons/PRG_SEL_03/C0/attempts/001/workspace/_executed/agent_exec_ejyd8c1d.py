import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Centre County roads

## Result
`results.csv` contains **8,153** source road features intersecting Centre County, Pennsylvania (county GEOID **42027**). Each source `LINEARID` appears once. The recorded source `county_geoid` is retained unchanged; it is not substituted with the target county. Seven recorded codes occur: 42027 (7,931 features), 42033 (100), 42035 (63), 42061 (31), 42013 (13), 42087 (10), and 42119 (5). Thus 222 intersecting features are recorded under a different county code, typically reflecting roads that cross county boundaries.

## Method and decision
The target polygon is selected from `counties.geojson` by exact county name and Pennsylvania state FIPS (`STATEFP=42`), yielding `GEOID=42027`. Fiona's bounding-box filter limits reads from the large GeoPackage; every candidate is then tested for an exact geometric intersection. For each intersecting road, the line is intersected with the county polygon after projecting both from EPSG:4326 to **EPSG:26918** (metres). The clipped geometry's line length is the reported within-county length. Output includes metres (three decimals) and kilometres (six decimals); all 8,153 features have positive clipped length. Total measured length is **6,696.684 km**.

`LINEARID` is the source identifier; `county_geoid` and `state_code` are the recorded source attributes. Roads are not dissolved or deduplicated beyond the input features. Lengths are projected planar measurements, not geodesic distances, and are rounded for CSV display.

## Reuse
Run `python analysis.py` from this workspace to recreate `results.csv` with the supplied inputs. Optional `--roads`, `--counties`, `--output`, `--county`, `--statefp`, and `--metric-crs` arguments support other paths/counties. Requires Fiona, Shapely, and pyproj. Inputs remain read-only.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))