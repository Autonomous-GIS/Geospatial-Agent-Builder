import os
ws=os.environ['AGENT_WORKSPACE']
text='''# Travis County hospital proximity: assessment

## Finding

**No. A single countywide hospital-service statistic is useful context, but it does not adequately represent geographic differences in hospital proximity among Travis County census tracts.** Using the supplied records, Travis County has **12 open general-acute-care facility records and 2,455 reported beds**, or **1.80 reported beds per 1,000 residents** using the supplied 2024 county population (1,363,767). That one rate is identical for every tract and contains no information about where facilities or residents are located.

A tract-level straight-line proximity measure shows substantial variation: distance from a tract interior point to the nearest open general acute care facility ranges from **0.21 km to 25.51 km**; the tract median is **4.75 km** and the 90th percentile is **11.38 km**. Weighting by ACS tract population, the mean distance is **6.42 km**. **246,120 people (18.5% of the summed tract population) live in tracts whose interior point is more than 10 km from the nearest such facility; 17,508 people (1.3%) are more than 20 km away.** Thus, the countywide bed rate masks material differences in spatial proximity. It should be paired with a tract-level geographic measure, not interpreted as an individual tract's access.

## What was measured

- **Hospital definition:** records with `status=OPEN` and `type=GENERAL ACUTE CARE` in `hospitals.csv`. The countywide count and bed total include only records located in Travis County (FIPS 48453). The proximity search uses all geocoded open general-acute-care records in the supplied hospital file (915 records), so a facility just outside the county could count as nearest.
- **Countywide statistic:** sum of the reported beds at Travis County's 12 eligible facility records divided by `population_2024` in `county_population.csv`, multiplied by 1,000. The supplied file reports 2,455 beds; this is a record-based bed count, not a measure of staffed beds, appointment capacity, utilization, or availability.
- **Tract proximity:** planar straight-line distance in kilometres from the Census tract internal-point coordinates (`INTPTLAT`/`INTPTLON`) to the nearest eligible facility point, projected to EPSG:26914 for distance calculation. This is **not** driving distance or travel time.
- **Supplementary context in the CSV:** counts of eligible facility records within 5, 10, and 20 km of each tract point. These are unweighted facility-record counts, not bed capacity or unique service options. Distance bands are descriptive, not clinical or policy thresholds.
- **Population weights:** tract population estimates from `acs_tx.csv`. The 290 Travis tracts sum to 1,330,015, which is 33,752 (2.5%) below the supplied 2024 county population. The two totals are from separate inputs and were not forced to agree; weighted tract summaries use the ACS tract sum, while the county beds-per-1,000 statistic uses the county population file.

## Interpretation and limitations

The analysis supports a geographic-proximity comparison, not a complete assessment of healthcare access. Straight-line distance generally understates actual journey distance and says nothing about road network, traffic, mode, barriers, travel time, service hours, eligibility, insurance, affordability, quality, or whether a site offers a needed specialty. Tract internal points are not population-weighted locations; within-tract variation is not captured. Distances are to facility coordinates and do not verify an appropriate entrance or service availability. Facility records may not represent independent campuses or alternatives, and reported beds may be incomplete or not operationally available. Source dates are not specified in the supplied hospital file, so temporal alignment with the 2024 county population and ACS estimates cannot be confirmed.

The countywide rate remains suitable as a high-level county supply summary. For decisions about geographic equity, supplement it with tract-level proximity; preferably use validated mode-specific network travel times and service-specific facility/capacity data. A supply-to-demand measure such as 2SFCA would be needed to assess competition for capacity, and would still require clear assumptions and validation.

## Deliverable and checks

`travis_health_geography.csv` contains one row for each of the 290 Travis County tracts, its ACS population estimate and Census internal-point coordinates, nearest eligible facility ID and county, straight-line distance, facility-record counts within the stated radii, a descriptive distance band, and the repeated countywide benchmark fields. The tract-to-ACS join had no missing populations; all tract distances were finite; and facility counts were nondecreasing across the 5/10/20 km radii.
'''
path=os.path.join(ws,'assessment.md')
with open(path,'w',encoding='utf-8') as f:f.write(text)
print(path,os.path.getsize(path))