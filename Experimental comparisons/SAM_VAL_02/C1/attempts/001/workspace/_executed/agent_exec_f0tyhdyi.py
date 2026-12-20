import os
ws=os.environ['AGENT_WORKSPACE']
text='''# Representative-location sensitivity of nearest-hospital distance

## Findings

Across 1,009 Maricopa County census tracts, the countywide nearest-hospital distance summaries are very similar across the four tract-location choices. The median estimate ranges only from **3.453 to 3.480 km** and the unweighted mean from **4.915 to 4.935 km**. This small aggregate difference hides tract-level changes: the largest absolute change from a centroid estimate is **9.181 km** (pole of inaccessibility), **7.151 km** (Census internal point), or **5.861 km** (point on surface). In each comparison, most tracts change little, but a small set of irregular, large, or remote tracts show material differences.

| Representative location | Mean distance (km) | Median (km) | Mean absolute change vs centroid (km) | Median absolute change (km) | 95th percentile absolute change (km) | Maximum absolute change (km) | Tracts with different nearest facility vs centroid |
|---|---:|---:|---:|---:|---:|---:|---:|
| Centroid | 4.928 | 3.480 | — | — | — | — | — |
| Point on surface | 4.921 | 3.453 | 0.121 | 0.020 | 0.436 | 5.861 | 18 (1.8%) |
| Pole of inaccessibility (50 m tolerance) | 4.915 | 3.456 | 0.187 | 0.018 | 0.878 | 9.181 | 34 (3.4%) |
| Census internal point | 4.935 | 3.454 | 0.078 | 0.000004 | 0.348 | 7.151 | 18 (1.8%) |

Compared with centroids, distance changes exceed 1 km in 20 tracts for point on surface, 45 for the pole of inaccessibility, and 13 for the Census internal point; changes exceed 5 km in 1, 3, and 1 tract(s), respectively. The largest point-on-surface change is an increase of 5.861 km for tract **4013050603**. The largest pole-of-inaccessibility change is a decrease of 9.181 km for tract **4013010102**. The largest Census-internal-point change is an increase of 7.151 km for tract **4013723305**. Nearest-facility identity changes are uncommon, but distance and identity are different measures: a nearby facility boundary can cause the selected facility to switch even when the distance change is small.

**Interpretation:** for a countywide unweighted mean or median, the representative-location choice has little effect in this dataset. For tract-level assignments, rankings, thresholds, or small-area comparisons, the choice can matter—especially in the tails. A centroid is a reproducible area-center convention, but it need not lie inside its tract (one of these 1,009 centroids is outside). If an in-tract point is required, point on surface is a simple choice; Census internal points are another reproducible option when available. The pole of inaccessibility gives a clearance-oriented location, not a population center. No one of these points represents where tract residents actually live.

## Method

- Selected tracts by county FIPS **04013** (Maricopa County) from `tracts_az.gpkg`; retained one output row per source tract.
- Calculated four point locations: planar polygon centroid; Shapely point-on-surface (`representative_point()`); pole of inaccessibility computed per tract with a **50 m** tolerance; and the supplied Census `INTPTLAT`/`INTPTLON` internal point. Polygon calculations used projected **EPSG:26912**; the Census points were transformed from EPSG:4326. All tracts were valid, non-empty polygons. Point-on-surface, polylabel, and Census internal points are covered by their source polygons; one centroid is not.
- Candidate hospitals were all **135 Arizona facilities marked OPEN** in `hospitals.csv`, including facilities outside Maricopa County and all facility types in the source. Allowing nearby Arizona facilities outside the county avoids an artificial county-edge cutoff. For each representative point, selected the nearest candidate by WGS84 ellipsoidal **straight-line (geodesic) distance**. This is not driving distance or travel time.
- Deltas and percent changes are relative to the centroid distance. Percent changes can be unstable for very small baseline distances; use the absolute-kilometre differences for direct comparisons. Summary statistics above are unweighted across tracts.

## Output

`tract_distance_sensitivity.csv` contains tract GEOID/name; for each method, nearest-facility distance in kilometres, nearest hospital ID and name, and representative-point latitude/longitude; plus signed distance delta (km) and percent change relative to centroid for the three alternatives. Hospital IDs and names identify the nearest row in the input facility file.

## Limitations

These are geometric proximity estimates, not measures of access, quality, capacity, affordability, or utilization. The source's OPEN status and facility type classifications are taken as supplied; all open facility types were included, so results would differ under a narrower definition such as general acute-care hospitals only. The dataset does not establish road-network routes, actual operating capability for a particular service, or population-weighted within-tract locations. The tract-level summaries also give every tract equal weight. Use a consistent location definition and a service-appropriate facility set when comparing substantive access across tracts.
'''
path=os.path.join(ws,'interpretation.md')
with open(path,'w',encoding='utf-8') as f:f.write(text)
print(path,os.path.getsize(path))
