import geopandas as gpd, pandas as pd, os, numpy as np, textwrap
w=os.environ['AGENT_WORKSPACE']; csv=os.path.join(w,'tract_road_inventory.csv')
df=pd.read_csv(csv)
df.to_csv(csv,index=False,float_format='%.6f')
notes='''# Maricopa County tract-level mapped-road inventory

## Deliverables

- `maricopa_roads_by_tract.gpkg` — GeoPackage layer `roads_by_tract`, projected line pieces with road and tract lineage.
- `tract_road_inventory.csv` — one row per included Maricopa County tract, with piece counts and summed mapped-road lengths.
- This file — processing and validation record.

## Inputs and scope

Read-only inputs used (layer names in parentheses):

- `tracts_az.gpkg` (`tracts`): 1,765 Arizona tract polygons; source CRS EPSG:4326.
- `roads_az.gpkg` (`roads`): 480,810 Arizona road LineStrings; source CRS EPSG:4326.

Scope was defined from the supplied data, not by an external boundary or supplemental road source. Tracts were selected where `GEOID` begins with `04013`; road features were selected where `county_geoid` equals `04013` (Maricopa County FIPS 04013). This yielded 1,009 tracts and 124,908 road features. Every selected road had a nonempty, valid LineString geometry. No road class, name, or route-type filtering was applied, and no source records were deduplicated.

The vintage/authoritativeness of the supplied files was not specified in the inputs; results therefore describe only these supplied mapped features and polygons.

## Processing method

1. Read the named GeoPackage layers and retain the above county subsets. Preserve all source road attributes (`LINEARID`, `FULLNAME`, `RTTYP`, `MTFCC`, `state_code`, `county_geoid`). Add `source_row_id` as the one-based source-file row position to retain lineage independently of `LINEARID`.
2. Reproject road lines and selected tract polygons from EPSG:4326 to EPSG:26912 (NAD83 / UTM zone 12N). Lengths are planar meters in this projected CRS.
3. Spatially match road features to tract polygons using `intersects`, then intersect each matched road geometry with its tract polygon. Keep positive-length line components; point-only touches do not produce inventory pieces. Normalize saved geometries to MultiLineString. A saved row represents one source road-feature/tract assignment and may contain multiple disjoint line components.
4. Handle linework coincident with shared tract boundaries so the same mapped line is not counted twice in countywide totals: for each source road feature, candidate tract intersections are ordered by ascending tract GEOID. Any line geometry already attributed to a lower GEOID is removed from subsequent tract clips. Thus a shared boundary portion is assigned to the lexicographically first (lowest) GEOID among intersecting tracts. This deterministic tie rule affects only overlapping intersection linework; it does not snap or otherwise alter road geometry. This adjustment removed about 4,311,730 m of duplicated tract-intersection length relative to summing all raw polygon intersections.
5. `road_piece_id` is a sequential output-row ID. The GeoPackage includes tract GEOID/name fields and `length_m`, measured from the saved clipped geometry. The CSV includes all selected tracts, including any with zero pieces, and reports `road_piece_count`, distinct `LINEARID` count within the tract, and summed lengths in meters, kilometers, and miles (1 mile = 1,609.344 m). CSV numeric values are written to six decimal places.

A reproducible implementation uses GeoPandas spatial join with predicate `intersects`, Shapely geometry intersection, and the sorted per-source-geometry difference rule above. Source row positions are those returned by reading the input GeoPackage in its stored feature order. No input files were modified.

## Results and checks

- Output road pieces: **132,261**; selected tracts: **1,009** (all have at least one piece).
- Sum of tract-assigned road length: **51,780,617.830 m** (about **32,174.984 mi**).
- The summed tract length equals the total projected length of selected source road features to floating-point precision after shared-line assignment; the source total is also 51,780,617.830 m.
- The GeoPackage was reopened after writing: layer `roads_by_tract`, 132,261 features, EPSG:26912, MultiLineString geometries, no invalid geometries. The stored `length_m` values matched reopened geometry lengths exactly in the validation check.
- The CSV was checked for 1,009 distinct tract GEOIDs, non-null summary values, and piece counts totaling 132,261. CSV lengths are rounded to 0.000001 of their stated unit, so sums may differ from unrounded GeoPackage totals by a very small amount.

## Interpretation and limitations

Lengths are mapped line-geometry lengths allocated to tract polygons, not lane-miles, traffic-route mileage, unique physical-road mileage, or a proof of network connectivity. The countywide total counts each retained source feature's geometry once; separate coincident source records, if present, are retained rather than deduplicated. Shared boundary linework is assigned by the documented GEOID tie rule, so that portion will appear in one tract only. The intersection process does not infer at-grade connectivity: grade-separated crossings, directionality, access restrictions, and turn rules are not modeled. No snapping, topology repair, or road segmentation at network junctions was performed.

## Software used

Python GeoPandas 1.2.0, Shapely 2.2.0, pandas 2.3.3, and pyproj 3.7.2. CRS authority/database behavior is that available in the execution environment.
'''
open(os.path.join(w,'preparation_notes.md'),'w').write(notes)
print('written csv precision 6, notes',os.path.getsize(os.path.join(w,'preparation_notes.md')))