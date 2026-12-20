import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
text='''# Travis County hospital proximity: does one countywide statistic suffice?

## Finding

**No.** A single countywide number is useful as a headline, but it does not adequately represent tract-to-tract differences in straight-line proximity to the modeled acute-hospital inventory. Across 290 census tracts, nearest-facility distance ranges from **0.13 to 14.73 miles**. The tract median is **2.95 miles** (interquartile range **1.59–4.66 miles**); the 90th percentile is **7.08 miles**. The population-weighted mean is **3.97 miles**, but that average hides the long-distance tail: **9.5%** of the ACS-estimated population lives in tracts whose representative point is more than 10 miles from the nearest qualifying facility. This is a descriptive distance threshold, **not** a healthcare adequacy standard.

Thus, report a county statistic only alongside the tract-level distribution (at minimum median, interquartile range, upper tail and population-weighted summaries) and a map or tract table. The supplied CSV provides the tract-keyed detail. These results concern **potential geographic proximity**, not actual access, travel time, utilization, capacity adequacy or health outcomes.

## Measure and population

- **Study units:** all 290 Travis County census tracts (GEOID prefix `48453`) in `tracts_tx.gpkg`.
- **Representative origin:** Census tract internal point (`INTPTLAT`, `INTPTLON`), not each resident's location or a population-weighted residential point.
- **Population weights:** `total_population_est` from `acs_tx.csv`, joined one-to-one by 11-digit GEOID. All 290 tracts matched; the estimates sum to **1,330,015**. The supplied files do not identify the ACS estimate vintage. A separate `county_population.csv` lists 1,363,767 for Travis County in 2024; because dates/definitions are not aligned or documented, that figure was not substituted for tract weights and the difference should not be interpreted as a reconciliation failure.
- **Qualifying service locations:** hospital records in Texas with `status=OPEN` and type `GENERAL ACUTE CARE` or `CRITICAL ACCESS` (443 records: 378 and 65, respectively). All supplied qualifying records had plausible Texas coordinates; no exact duplicate coordinate pairs were found. The facility file's reference date, completeness, and whether coordinates indicate usable entrances are not documented. Its statewide entries were used so the nearest facility could lie outside Travis County; inventory completeness is not independently verified.
- **Impedance:** minimum WGS84 ellipsoidal (geodesic) straight-line distance from each tract internal point to any qualifying supplied Texas facility, reported in miles. This is a proximity-screening measure, not a routed trip distance or travel time.

For tract *i*, the reported measure is `min_j geodesic_distance(internal_point_i, eligible_hospital_j)`. There is no capacity or demand competition term: bed counts are not used. Consequently, this is not a 2SFCA measure and says nothing about how many beds, appointments, or services are available to residents.

## County distribution

| Summary of nearest acute-hospital distance | Miles |
|---|---:|
| Minimum / maximum across tracts | 0.13 / 14.73 |
| 25th percentile / median / 75th percentile | 1.59 / 2.95 / 4.66 |
| 90th / 95th percentile | 7.08 / 8.64 |
| Unweighted mean across tracts | 3.57 |
| Population-weighted mean / median | 3.97 / 3.18 |

The population-weighted share at or below selected distances is **26.2% within 2 miles**, **72.8% within 5 miles**, **94.5% within 10 miles**, and 100% within 15 miles. These cut points are provided only to make the distribution interpretable; they are not clinical, policy, or adequacy benchmarks. The 2.95-mile tract median and 3.97-mile population-weighted mean answer different summary questions and should not be treated as interchangeable.

The longest-distance tracts are mostly on the county fringe: GEOIDs `48453002217` (14.73 mi; population estimate 6,512), `48453002218` (13.69 mi; 5,304), and `48453045800` (12.70 mi; 5,692). The latter's estimated population density is about 55 people/km², consistent with a rural-fringe contrast, although density and straight-line distance alone do not establish travel difficulty or service need. The nearest-provider location is outside Travis County for **21 tracts (7.2%; 96,721 population estimates)**. This is a direct geographic reason not to restrict a proximity calculation to facilities inside the reporting boundary.

## Sensitivity, checks, and interpretation limits

A broad alternative that treats **every open Texas hospital type** as equivalent changes the population-weighted mean from 3.97 to **3.09 miles**; the nearest listed provider changes in all 290 tracts. This is not a preferred estimate—the broad set includes unlike services (for example, psychiatric, rehabilitation and long-term-care facilities). It demonstrates that the answer depends materially on what “hospital service” means and supports using an explicit, service-relevant facility definition rather than an unqualified countywide number.

A limited location-support check compared projected polygon-centroid distances (EPSG:26914) to distances from the Census internal points for 25 sampled tracts. Absolute differences had a median of about **0.001 miles** and maximum **0.181 miles** in that sample. This suggests the representative-point choice did not produce large distance changes in the checked cases; it does not show that either point represents where residents live, and it is not a complete sensitivity analysis.

Checks completed: tract geometries were filtered from the EPSG:4326 source by county/state codes; 290 tract records joined to 290 ACS records one-to-one by GEOID; target geometries were nonempty; all calculated distances were finite and nonnegative; and a small hand-calculable nearest-distance case passed. No independent route/network benchmark or external validation dataset was supplied. No map-based inspection of barriers or roads was possible from the provided inputs.

Important unmodeled factors include road layout and travel mode, rivers/barriers, congestion, entry/egress, facility service eligibility, hours, capacity, quality, appointment availability, affordability, language and individual mobility. The inputs do not establish facility or population reference dates. Straight-line distances can understate actual journeys; tract internal points can also obscure within-tract variation, particularly in large or sparsely settled tracts. The observed tract differences should therefore be described as **modeled potential spatial proximity** only.

## Deliverables

- `travis_health_geography.csv` — one row per tract, with GEOID, population estimate and density, representative point, nearest qualifying facility ID/name/type/county and geodesic distance, plus broader-facility and centroid sensitivity fields.
- `skill_task_state.json` — compact reproducibility and validation record.

'''
(w/'assessment.md').write_text(text)
# update state material completion
statep=w/'skill_task_state.json'; s=json.loads(statep.read_text()); s['completed_operations'].append('Wrote decision-focused assessment with summary statistics, definition sensitivity, boundary diagnostic, assumptions, and limitations'); s['next_action']='Validate requested deliverables exist and key claims reconcile to saved CSV and calculations.'; statep.write_text(json.dumps(s,indent=2))
# verify files and key CSV figures
import pandas as pd
c=pd.read_csv(w/'travis_health_geography.csv')
assert len(c)==290 and c.GEOID.nunique()==290 and c.nearest_hospital_distance_miles_geodesic.notna().all()
print('assessment bytes', (w/'assessment.md').stat().st_size, 'csv bytes',(w/'travis_health_geography.csv').stat().st_size)
print('tracts',len(c),'median',c.nearest_hospital_distance_miles_geodesic.median(),'max',c.nearest_hospital_distance_miles_geodesic.max(),'csv population',c.population_est.sum())
print('files', [x.name for x in w.iterdir() if x.name in ('assessment.md','travis_health_geography.csv','skill_task_state.json')])