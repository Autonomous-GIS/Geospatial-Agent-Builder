# Centre County road-length diagnosis

The input layer is EPSG:4326 linework with a `county_geoid` label; the county polygon is GEOID 42027. Lengths below were measured after projection to UTM zone 18N (EPSG:26918), not in longitude/latitude degrees. No road-class or RTTYP exclusions were applied.

| Method | Length |
|---|---:|
| County tag, complete tagged features | 6,719.928 km (4,175.570 mi) |
| County tag, clipped to county polygon | 6,582.460 km (4,090.151 mi) |
| All intersecting features, clipped to polygon | 6,696.684 km (4,161.126 mi) |

The two common summaries—summing complete records tagged `42027` versus clipping to the county boundary—differ by **137.468 km (85.418 mi; 2.05% of the un-clipped total)** on the same 8,123 records. The tag-selected geometries include 192 wholly outside and 118 partly outside the polygon, accounting for 137.468 km beyond the boundary. Conversely, clipping only tagged records misses 114.223 km of intersecting linework labeled to neighboring counties. Thus the all-feature spatially clipped estimate is 23.244 km (0.35%) below the full tagged-feature total: the larger boundary omissions and inclusions partly cancel.

**Recommendation:** use 6,696.684 km (4,161.126 mi) for road length physically within the supplied Centre County polygon. Use 6,719.928 km only when the intended unit is the county-geoid-assigned inventory (complete source segments), not strict in-county mileage. If reproducing a tagged-only clipped estimate, label it as such; it is not a complete spatial boundary total. These are summed centerline feature lengths, include all available classifications (including null RTTYP), and do not mean unique named routes or lane-miles. Results depend on the county boundary and source vintage.

Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to regenerate the CSV and this note.
