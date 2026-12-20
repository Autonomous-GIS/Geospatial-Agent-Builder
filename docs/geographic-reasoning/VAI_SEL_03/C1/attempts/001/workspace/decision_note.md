# Tract location comparison: Maricopa County, Arizona

## Method

Analyzed 1,009 tracts (GEOID county prefix 04013) from `tracts_az.gpkg`. Computed geometric area centroids and Shapely interior representative points after projecting tract polygons to EPSG:26912 (NAD83 / UTM zone 12N). Each point's containment was checked against its own projected tract with `covers`. For each point, selected the closest row marked `OPEN` in the supplied `hospitals.csv` (all counties; 1,604 valid open records), using WGS84 ellipsoidal straight-line distance. Distances are kilometres, not road/network travel distances. Hospital records remain as supplied; no external validation was performed.

## Findings

- Centroids lie within their tract for **1,008/1,009 (99.9%)**; representative points lie within **1,009/1,009 (100.0%)**.
- The nearest recorded hospital differs between the two point methods in **18/1,009 (1.8%)** tracts.
- Representative-point nearest-hospital distance minus centroid distance: median **+0.000026 km**, mean **-0.006863 km**; median absolute difference **0.020 km**, maximum absolute difference **5.861 km**.

## Decision

Use the interior representative point when the location must be inside its tract (as verified here). Use the centroid when the area-weighted geometric center is the intended measure, while retaining an explicit outside-tract flag; it is not a safe default for an in-polygon marker. Distance differences are point-to-record straight-line comparisons and should not be interpreted as changes in access by road or as evidence of hospital service availability.
