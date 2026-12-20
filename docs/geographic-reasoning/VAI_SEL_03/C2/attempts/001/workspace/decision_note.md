# Tract point and hospital-distance comparison

Analyzed **1,009 Maricopa County tracts** (STATEFP 04, COUNTYFP 013). Centroids and Shapely point-on-surface representative points were computed from the tract polygons in NAD83 / UTM zone 12N (EPSG:26912); output point coordinates are longitude/latitude (EPSG:4326). Centroids are planar geometric centers, not population centers. Representative points are guaranteed in-feature locations, not population or label anchors.

For each location, the nearest hospital was selected from the **135 valid-coordinate records marked OPEN in Arizona**, including Arizona counties beyond Maricopa. The supplied inventory spans multiple states, so it was not treated as a national competitor set. Distances are projected straight-line kilometres, not road-network distance, travel time, or an access measure. No inventory date was supplied; OPEN is the recorded status, not an independently verified current status.

**Containment:** all 1,009 representative points are strictly inside their tracts. 1,008 centroids are strictly inside; the remaining centroid (tract GEOID 04013816502) is outside and is not covered by its tract. This is why centroid should not be used when point-in-tract is required.

**Distance comparison:** median centroid-to-nearest-hospital distance is 3.479 km; median representative-point distance is 3.452 km. The median signed change (representative minus centroid) is effectively zero (+0.00003 km); median absolute change is 0.020 km. Changes range from −3.820 to +5.861 km, and the nearest hospital record differs between methods for 18 tracts. Thus the overall median is similar, but feature-level differences can be material, especially for outlying tracts.

Use the representative point for an in-tract geometric anchor. Neither method establishes where residents live or how they reach care; population-weighted origins and network travel analysis are needed for access conclusions. See `tract_location_check.csv` for coordinates, containment flags, facility IDs/names/counties, both distances, and signed differences. Reproduce with `analysis.py` (input paths from AGENT_DATA_DIR; outputs to AGENT_WORKSPACE).
