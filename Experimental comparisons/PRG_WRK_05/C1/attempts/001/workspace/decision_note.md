# Travis County tract vulnerability screen

## Decision and results
Use the 10 tracts flagged in `results.csv` as a **relative review shortlist**, not as a finding of unmet need. The analysis covers 290 Travis County tracts. “High poverty” means tract estimated below-poverty count divided by the poverty-universe estimate is at or above the county tract 75th percentile (15.014%). “Limited proximity” means the nearest recorded OPEN hospital is at or above the 75th percentile of county tract distances (5.769 km). Both conditions are required; ties at the threshold qualify.

The 10 shortlisted tracts have estimated total population 51,633 (3.9% of the county tract total), with 10,743 estimated people below poverty among a poverty universe of 51,101 (aggregate rate 21.0%). Across all tracts, the corresponding estimates are 1,330,015 population and 142,566 below poverty among 1,304,589 (aggregate rate 10.9%). These are tract-level estimates, not exact counts of individuals. All 290 tract rows, rates, distances, nearest-facility identifiers, cutoffs and flags are in `results.csv`.

## Method, evidence and limits
`analysis.py` joins the supplied `tracts_tx.gpkg` and `acs_tx.csv` on 11-digit GEOID; validates unique/matching IDs; uses the supplied ACS poverty counts and denominator; and measures WGS84 ellipsoidal straight-line distance from each tract’s projected (EPSG:26914) representative point to the nearest facility in `hospitals.csv` whose status is OPEN and coordinates are valid. The entire supplied facility inventory is considered, not only Travis County (36 tracts’ nearest recorded facility is in another county). No hospital-type/capability, bed, network-route or travel-time filter is applied. One zero-population tract has a zero poverty denominator; its poverty rate remains missing and it cannot qualify on poverty.

The input files provide no estimate/reference date, so vintage and current operational status are unverified. Straight-line proximity is not road access; the screen says nothing about capacity, service availability, quality, or actual need. Treat it as a prioritization for follow-up, not a service-access conclusion.

## Reproduction and validation
Run `python analysis.py` (with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set) and `pytest -q test_analysis.py`. Tests cover GEOID matching, poverty-rate arithmetic and missing denominators, thresholds/flags, an outside-county nearest facility, distance behavior, and fixed dataset population/result totals. Validation: 4 tests passed.
