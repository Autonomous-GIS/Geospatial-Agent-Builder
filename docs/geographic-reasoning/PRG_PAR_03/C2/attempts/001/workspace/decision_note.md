# Decision note: Travis County OPEN hospitals

`results.csv` contains 27 unique hospital records marked `OPEN` with source attributes `state=TX` and `county=Travis` (out of 28 TX/Travis records; one is marked `CLOSED`). This is a recorded-status/recorded-county selection—not a claim that the source status is current or independently verified. Records are counted by unique `hospital_id`, once each.

The function in `analysis.py` locates Travis County by GEOID `48453`, tests spatial coverage with the supplied county polygon, and computes distance to its boundary after transforming coordinates to UTM 14N (EPSG:32614; metres). The CSV retains all selected records and includes `inside_travis_geometry`, `boundary_distance_m`, and inclusive review flags: distance `<= 0 m` and `<= 10 m`. A flag means proximity to the boundary, not county ownership; `inside_travis_geometry` separately uses boundary-inclusive `covers`.

Results: all 27 selected points are covered by the polygon. Neither threshold flags any record (0 at 0 m; 0 at 10 m); the nearest point is about 3,733.1 m from the boundary. Thus the 10 m sensitivity comparison changes no flags in this dataset.

Assumptions/limits: the hospital latitude/longitude columns are interpreted as WGS84 and the county geometry's declared CRS (CRS84/4326) is trusted. Input dates, boundary vintage/authority, and positional accuracy are not supplied, so this is a geometric screening, not a legal boundary or current operating-status determination. No geometry repairs or record deduplication were applied. The script includes basic boundary-semantics fixture assertions and rejects missing CRS, invalid Travis geometry, or duplicate selected IDs.
