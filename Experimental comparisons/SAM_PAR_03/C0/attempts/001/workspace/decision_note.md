# Pinal County hospital proximity comparison

## Result

Across **95** Arizona Census tracts in Pinal County, 33 have at least one recorded OPEN hospital within 5 km, compared with 56 within 10 km. Widening the radius therefore makes **23 additional tracts** positive; **23** of those change specifically from zero hospitals at 5 km to at least one at 10 km. At the 10 km threshold, 39 tracts remain at zero.

## Method

Tract locations are the Census internal-point coordinates (`INTPTLAT`/`INTPTLON`) supplied with the tract polygons, not polygon centroids. Distances are WGS84 ellipsoidal geodesic distances to hospital latitude/longitude; a hospital exactly at the threshold is included. All rows in the supplied hospital file whose status, after trimming and case normalization, is `OPEN` are considered. Each record counts once; records lacking coordinates are excluded. Results include all Pinal County tracts and identify 0-to-positive changes with `zero_to_positive` in `results.csv`.

Counts describe proximity to records in the supplied file, not road travel distance or a measure of service capacity. The 10 km set is cumulative (it includes hospitals already within 5 km).
