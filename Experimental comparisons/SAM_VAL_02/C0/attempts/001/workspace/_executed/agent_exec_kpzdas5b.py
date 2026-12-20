import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'interpretation.md'
text='''# Tract representative-location sensitivity: Maricopa County, Arizona

## Deliverables and scope

`tract_distance_sensitivity.csv` contains one row for each of **1,009** Maricopa County census tracts (GEOID prefix `04013`). For every tract it reports the nearest-hospital straight-line distance and nearest facility ID/name/type using three tract locations:

- **Centroid** — geometric centroid of the tract polygon.
- **Point on surface** — an interior point generated from the tract polygon (a robust alternative when a centroid lies outside an irregular polygon).
- **Census internal point** — the supplied `INTPTLAT`/`INTPTLON` location.

Each method's representative longitude/latitude, nearest distance in kilometers, and nearest-facility attributes are included. The final columns give signed distance differences from centroid (alternative minus centroid) and the within-tract maximum-minus-minimum distance across the three methods.

Distances are planar straight-line distances in kilometers after projecting locations to **NAD83 / UTM zone 12N (EPSG:26912)**. Nearest facilities were selected from the **135 Arizona hospital records marked OPEN** in the supplied hospital file, including facilities outside Maricopa County. This avoids artificially limiting candidates at the county border. All listed facility types were retained; see caveats below.

## Findings

- The countywide mean/median estimate is **4.93 / 3.48 km** from tract centroids, **4.92 / 3.45 km** from point-on-surface locations, and **4.93 / 3.45 km** from Census internal points. At the countywide level, representative-point choice has little effect on the typical estimate.
- For point-on-surface versus centroid, the median absolute distance change is **0.020 km** (20 m), and the 90th percentile is **0.268 km**. For Census internal point versus centroid, the median absolute change is effectively **0 km** (4 m), and the 90th percentile is **0.173 km**. About **95.5%** and **97.3%**, respectively, differ from the centroid estimate by no more than 0.5 km.
- Across all three methods, the median within-tract range is **0.045 km**; the 90th percentile is **0.389 km**. The maximum range is **9.713 km**, in tract **04013723305** (Census Tract 7233.05): the estimates range from 82.041 km (point on surface) to 91.754 km (Census internal point). This is a pronounced outlier relative to the small typical changes.
- The nearest facility identity is unchanged across all three locations in **975 of 1,009 tracts (96.6%)**. At least one method selects a different nearest facility in **34 tracts (3.4%)**. Comparing each alternative separately with the centroid, the selected facility changes in 18 tracts for each alternative. In 30 of the 34 tracts with any identity change, the spread in distance estimates is still at most 0.5 km: near ties can change the identity without much changing the measured distance.
- The largest centroid-to-point-on-surface distance change is **5.861 km** in tract **04013050603** (506.03); the largest centroid-to-Census-internal-point change is **7.152 km** in tract **04013723305**. The geometric centroid falls outside the polygon in one tract (**04013816502**), underscoring why an interior point can be preferable for point-in-tract operations.

## Interpretation and limitations

For countywide summaries, the location rule makes only a modest difference to nearest-facility distance. It matters more for a small set of spatially extensive or irregular tracts, and it can alter which facility is labeled nearest in a few percent of tracts. Thus, the representative point should be stated explicitly when reporting tract-level proximity, especially for outliers or nearest-facility assignments. The results do not support treating all methods as interchangeable for every tract.

These are **straight-line proximity estimates**, not driving distance, travel time, or measures of access. The hospital file contains several facility types (for example, psychiatric, long-term-care, and rehabilitation facilities); all records marked OPEN were included rather than limiting the analysis to general acute-care hospitals. Facility classification, coordinates, and status are taken as supplied and were not independently verified. Distances are not population-weighted, and the three representative locations do not represent where residents live within a tract. For service-access analysis, consider restricting facilities to the relevant service category and using a road network or travel-time model, ideally with population-weighted origins.
'''
p.write_text(text,encoding='utf-8')
print('wrote',p,'bytes',p.stat().st_size)
csv=Path(os.environ['AGENT_WORKSPACE'])/'tract_distance_sensitivity.csv'
print('csv bytes',csv.stat().st_size,'rows',sum(1 for _ in csv.open())-1)
print('files', sorted(x.name for x in Path(os.environ['AGENT_WORKSPACE']).iterdir() if x.is_file()))