import os
w=os.environ['AGENT_WORKSPACE']
text='''# Travis County hospital geography — assessment

## Finding

**No. A single countywide hospital-service statistic does not adequately represent geographic differences in proximity among Travis County census tracts.** As a countywide capacity benchmark, the available inputs support an estimated **1.80 open general-acute-care beds per 1,000 county residents** (2,455 reported beds at 12 open Travis County general acute care hospitals divided by the 2024 county population of 1,363,767). That average is useful for broad comparison, but it says nothing about how far residents in different parts of the county are from a hospital.

The tract-level proximity results show a clear spread: the distance from a tract's representative point to the nearest open general acute care hospital has a **0.16-mile minimum, 2.91-mile median, 7.17-mile 90th percentile, and 15.65-mile maximum**. Weighting by the tract population estimates, the average distance is about **4.02 miles** and the median is about **3.19 miles**. About **72.1%** of the tract-estimated population is within 5 straight-line miles of a facility, while **27.9% (370,679 people)** is farther than 5 miles; **5.5% (72,728 people)** is farther than 10 miles. These differences are not visible in a countywide beds-per-capita value.

The county boundary is also not the boundary of practical access: for **20 of 290 tracts**, the closest open general acute care hospital in the Texas facility file is outside Travis County (those tracts contain about **91,029** of the ACS tract-estimated population). The CSV reports both the closest facility regardless of county and the closest one within Travis County to make that distinction visible.

## How the files were constructed

- `travis_health_geography.csv` contains one record for each of the **290 Travis County census tracts** in `tracts_tx.gpkg`, joined to tract population estimates in `acs_tx.csv` by 11-digit GEOID.
- Tract locations are interior representative points of the tract polygons. Distances are projected straight-line distances in miles (EPSG:3081), not road-network or travel-time distances.
- A qualifying hospital is a facility in `hospitals.csv` with Texas state, `OPEN` status, and type `GENERAL ACUTE CARE`, and valid coordinates. The closest-hospital calculation considers qualifying facilities throughout Texas, so a nearby out-of-county Texas hospital can be selected. The file also provides an in-Travis-only nearest-facility distance.
- The countywide benchmark is calculated from the **12 open Travis County general acute care facilities** and their reported beds, summed to 2,455, divided by the county's 2024 population of 1,363,767. The statistic and its numerator/denominator are repeated in each tract record for convenience. It is a facility-bed density, not a measure of actual availability, quality, or individual access.
- The tract population estimates sum to **1,330,015**, which differs from the separate county 2024 population denominator. Thus tract population-weighted summaries use the ACS tract estimates, while the countywide bed rate uses the supplied county population file; the figures should not be treated as perfectly aligned estimates for the same reference period.

## Interpretation and limits

Straight-line proximity is a screening indicator, not a travel-access measure. It does not account for road layout, traffic, transit, terrain, facility entry points, service capacity, emergency department availability, specialty suitability, insurance, or patient choice. The bed count also treats reported beds as comparable and available; it cannot show occupancy or whether beds are accessible to a particular population. Facility status, coordinates, bed counts, and population estimates may have different reference dates. The 5- and 10-mile cutoffs are descriptive thresholds, not clinical standards.

Accordingly, retain a countywide statistic for high-level comparison, but pair it with tract-level proximity (and, for planning decisions, drive-time/network access and service-specific capacity). The supplied CSV supports that geographic comparison; it should not be used alone to make claims about actual travel times or adequacy of care.
'''
open(w+'/assessment.md','w').write(text)
print('wrote',os.path.getsize(w+'/assessment.md'),os.path.getsize(w+'/travis_health_geography.csv'))