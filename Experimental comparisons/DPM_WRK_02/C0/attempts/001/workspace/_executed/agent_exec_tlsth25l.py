import os
notes='''# Maricopa County tract-level mapped-road inventory

## Deliverables

- `maricopa_roads_by_tract.gpkg` — GeoPackage in **EPSG:26912 (NAD83 / UTM zone 12N; metres)** with two layers:
  - `road_segments`: road geometries clipped to tract polygons, tagged with tract GEOID/name and original road attributes (`LINEARID`, `FULLNAME`, `RTTYP`, `MTFCC`, `state_code`, `county_geoid`), plus clipped length in metres and miles.
  - `tract_inventory`: all 1,009 tract polygons with total and MTFCC-specific feature counts and lengths.
- `tract_road_inventory.csv` — one row per tract (1,009 rows), including tract GEOID/name and source land/water area fields; total and per-MTFCC counts, metres, and miles.
- `build_maricopa_roads_by_tract.py` — reproducible build script used to create the GeoPackage and CSV.

## Inputs and method

The read-only inputs are `tracts_az.gpkg` (layer `tracts`) and `roads_az.gpkg` (layer `roads`) in `AGENT_DATA_DIR`; both are EPSG:4326. The build selects tracts with `STATEFP=04` and `COUNTYFP=013`, and road records with `county_geoid=04013` (Maricopa County). It reprojects both to EPSG:26912, spatially joins road/tract candidates, and intersects each candidate road geometry with the tract polygon. Point-only contacts and empty results are excluded. Length is the planar geometry length in the projected CRS; miles are metres divided by 1,609.344.

Each stored road feature represents one source road record intersected with one tract. Where an intersection yields separated line pieces, they are retained together as a MultiLineString feature. The road count is therefore a count of clipped road-record/tract features, not a count of unique `LINEARID`s. All mapped records are retained regardless of `MTFCC`; this includes the source's 12 observed classes (`S1100`, `S1200`, `S1400`, `S1500`, `S1630`, `S1640`, `S1710`, `S1730`, `S1740`, `S1750`, `S1780`, `S1820`). Some codes describe paths, private/internal roads, ramps, or parking-lot roads as well as ordinary streets. Use the MTFCC-specific fields to restrict the inventory if a narrower definition of road is needed. Null `RTTYP` values in the input are preserved.

## Reproduction

Run in an environment with GeoPandas, Shapely, pandas, and a GeoPackage-capable GDAL/pyogrio installation:

```bash
python "$AGENT_WORKSPACE/build_maricopa_roads_by_tract.py"
```

The script reads the two source files from `AGENT_DATA_DIR` and writes/replaces the deliverables in `AGENT_WORKSPACE`. The processing environment used here had Python 3 with GeoPandas 1.2.0, Shapely 2.2.0, pandas 2.3.3, pyogrio 0.12.1, and GDAL 3.12.3.

## Checks and interpretation

The resulting layers contain 135,058 clipped road/tract features and 1,009 tract polygons; all 1,009 tracts have mapped road features. The sum of tract-level road lengths is **34,948.258 miles**. This is a sum of clipped tract inventories, not a unique county-wide road mileage: road centerlines coincident with shared tract boundaries can be represented in both adjacent tracts. The source county assignment filter also means records assigned to neighboring counties are not pulled in merely because their geometry touches a Maricopa tract. The clipped geometries were checked to be non-empty, valid MultiLineStrings, and their stored lengths agree with geometry lengths in EPSG:26912.

The input files do not provide a documented data vintage in the supplied metadata, so no vintage is asserted here. These are lengths of mapped centerlines, not road surface area, lane-miles, or a measure of road condition/accessibility.
'''
open(os.path.join(os.environ['AGENT_WORKSPACE'],'preparation_notes.md'),'w').write(notes)
print('notes created')