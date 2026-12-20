import os, pandas as pd
ws=os.environ['AGENT_WORKSPACE']
audit='''# Audit: Centre County tract road-length method comparison

## Deliverables

- `tract_road_method_comparison.csv` — one row for each of the 41 Centre County census tracts (2020 tract GEOIDs), with road-length estimates in kilometres under three assignment methods and tract-level differences from the clipped baseline.
- This audit documents the inputs, processing choices, checks, and interpretation.

## Inputs and scope

- `tracts_pa.gpkg`, layer `tracts`: selected `STATEFP = 42` and `COUNTYFP = 027` (Centre County; GEOID prefix `42027`). There are 41 unique tracts.
- `roads_pa.gpkg`, layer `roads`: selected `county_geoid = '42027'`; 8,123 LineString features were included. All available line features were retained rather than filtering by road class. Their MTFCC counts are: S1400 6,709; S1740 658; S1200 307; S1630 154; S1500 105; S1780 60; S1750 47; S1730 34; S1100 29; S1710 12; S1640 8. Thus the resulting measure includes ancillary road-related classes such as driveways, trails, walkways/stairs, and parking/service features—not only public, motor-vehicle road centerlines. This broad inclusion is a material caveat if the intended definition is strictly drivable roads.
- `counties.geojson` identifies Centre County as GEOID `42027`; tract polygons define the actual measurement/assignment footprint.
- Geometries were projected from EPSG:4326 to **NAD83 / UTM zone 18N (EPSG:26918)**. Lengths were calculated in projected metres and converted to kilometres.

## Methods

All methods use each source feature's length **within the union of the 41 tract polygons**; portions outside that footprint are not counted. A source road feature may cross several tracts.

1. **Clipped baseline (`clipped_length_km`)** — measure each line's actual intersection length in each tract. A line that crosses a tract boundary is split according to its measured length on either side. Where a line lies on a shared tract boundary, ordinary polygon intersections count it in both tracts. To avoid double-counting the county total, coincident shared-boundary portions were split equally between the adjacent tracts. The raw overlay contained 191.537 km of duplicated boundary length across 164 source features; equal splitting preserves the unique length in the tract union.
2. **Midpoint assignment (`midpoint_assigned_length_km`)** — clip each source feature to the tract-union footprint, find the halfway point by clipped line length, and assign that feature's entire in-footprint length to the tract containing that point. If a point is exactly on a boundary, the smallest GEOID is the deterministic tie-breaker.
3. **Largest-overlap assignment (`largest_overlap_assigned_length_km`)** — assign the feature's entire in-footprint length to the tract with the greatest measured overlap. Shared-boundary lengths use the same equal-split treatment as the baseline. Exact overlap ties are resolved by smallest GEOID.

The midpoint and largest-overlap approaches are whole-feature allocation rules, not additional measurements of only the line physically inside a tract. Their purpose here is to show how a common assignment rule redistributes length relative to geometric clipping. Each method allocates the same in-footprint length countywide.

## Results and interpretation

The unrounded tract-clipped total is **6,719.928 km**. Midpoint and largest-overlap totals each also equal 6,719.928 km before CSV rounding: the countywide total is conserved, while tract-level estimates move between tracts.

- Midpoint assignment changes tract estimates by **−48.074 to +74.869 km**. The largest absolute gain is tract `42027010600` (+74.869 km, +20.78%); the largest loss is `42027010200` (−48.074 km, −7.31%). In relative terms, the largest increase is `42027011302` (+128.98%, from 33.584 to 76.901 km), illustrating the sensitivity of percentages for a small baseline. **32 of 41** tracts change by more than 5% in absolute terms.
- Largest-overlap assignment changes tract estimates by **−50.752 to +128.297 km**. Tract `42027010500` gains 128.297 km (+15.85%); `42027011303` loses 50.752 km (−41.37%). The largest relative decrease is `42027011202` (−47.93%; baseline 9.741 km). **29 of 41** tracts change by more than 5% in absolute terms.

These differences are material for tract-level comparisons even though the county total is invariant. Clipping is the most spatially faithful estimate for length physically within each tract; midpoint and largest-overlap are useful sensitivity cases when features must be assigned to exactly one tract.

## Validation and limitations

- Confirmed 41 unique tract GEOIDs and 8,123 selected road features; all selected features had positive length in the tract-union footprint and were assigned by both whole-feature methods.
- The clipped allocations sum to the length of the road geometries intersected with the tract union. Both whole-feature methods conserve that same total. The CSV stores length/delta values rounded to 0.001 km and percentage changes to 0.01 percentage points, so adding displayed rows can differ slightly (up to a few metres) from the unrounded conserved total.
- A spatial-bbox check of nearby road features tagged to other counties found no positive-length intersections with the Centre tract polygons; no neighboring-county-coded feature contributed measured length.
- Results inherit the source road layer's completeness, classification, segmentation, and geometry quality. Feature-level midpoint/maximum-overlap results depend on how the source has segmented roads: changing segmentation can change these allocations without changing the underlying physical network. The equal split of shared-boundary lines is an explicit neutral convention, not evidence that a boundary road belongs equally to both tracts in reality.
- Lengths are planar projected lengths of the supplied line geometries; they are not travel distance, lane-mile, or a road-network accessibility measure. No adjustment was made for duplicate/parallel centerlines beyond the shared-tract-boundary accounting described above.
'''
with open(os.path.join(ws,'audit.md'),'w') as f: f.write(audit)
# validate deliverables
p=os.path.join(ws,'tract_road_method_comparison.csv'); d=pd.read_csv(p,dtype={'GEOID':str})
print('files',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['tract_road_method_comparison.csv','audit.md']])
print('rows',len(d),'unique GEOIDs',d.GEOID.nunique(),'missing',int(d.isna().sum().sum()))
print('length sums km',d[['clipped_length_km','midpoint_assigned_length_km','largest_overlap_assigned_length_km']].sum().round(3).to_dict())
print('audit chars',len(audit))