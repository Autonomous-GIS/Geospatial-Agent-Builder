# Travis County: poverty and recorded open-hospital proximity

## Decision screen
This is a relative screening exercise, not a clinical-access or facility-capacity assessment. A tract is flagged when its ACS estimated poverty rate (below poverty / poverty universe) is at or above the Travis County tract-level 75th percentile **and** its Census internal-point great-circle distance to the nearest supplied hospital marked OPEN is at or above the county 75th percentile of those nearest-site distances. Percentiles use pandas linear interpolation; ties at each cutoff qualify.

## Results
- Poverty-rate cutoff: **15.0%**; nearest-hospital distance cutoff: **5.77 km**.
- Flagged intersection: **10 of 290 tracts**; estimated population **51,633**.
- Within flagged tracts, estimated people below poverty: **10,743** of a poverty universe of **51,101** (pooled estimate **21.0%**).
- For county context: estimated population **1,330,015**; below-poverty estimate **142,566**.

Flagged tracts (distance descending):
- 48453045800: poverty 34.1%; nearest OPEN hospital 20.50 km (record 51276574).
- 48453002215: poverty 25.4%; nearest OPEN hospital 11.50 km (record 14478744).
- 48453044800: poverty 25.0%; nearest OPEN hospital 10.37 km (record 6778758).
- 48453034400: poverty 18.1%; nearest OPEN hospital 9.23 km (record 139778613).
- 48453034600: poverty 15.8%; nearest OPEN hospital 8.77 km (record 3778759).
- 48453002445: poverty 18.9%; nearest OPEN hospital 8.40 km (record 81678745).
- 48453046300: poverty 20.1%; nearest OPEN hospital 8.13 km (record 82578681).
- 48453034500: poverty 23.7%; nearest OPEN hospital 8.09 km (record 3778759).
- 48453044900: poverty 15.2%; nearest OPEN hospital 7.93 km (record 81578754).
- 48453002222: poverty 22.7%; nearest OPEN hospital 5.95 km (record 81578754).

## Interpretation and limitations
The CSV contains all 290 matched Travis County tracts, including unflagged comparison tracts, the two component flags, nearest recorded OPEN hospital, and both cutoffs. Distances are straight-line kilometers from Census internal points, not road-network travel times; they do not account for barriers, service availability, beds, specialty, or actual operating status beyond the source label. Hospital records are treated as the supplied inventory across all geographies, with invalid-coordinate records excluded; results are conditional on its coverage and accuracy. ACS values are estimates, and the priority population is the sum of tract population estimates (the below-poverty numerator uses the separate poverty universe). This is a prioritization lead, not a claim that a tract lacks care.

## Reproduction
Run `python analysis.py` with the supplied inputs available through `AGENT_DATA_DIR`; it writes `results.csv` and this note to `AGENT_WORKSPACE`. Run `pytest -q test_analysis.py` for geographic, filtering, threshold, and data-integrity checks.
