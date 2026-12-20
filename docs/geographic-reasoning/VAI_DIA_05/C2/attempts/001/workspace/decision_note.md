# 2024 Miami-Dade–Broward PM2.5: decision note

## Decision
The observations support a **monitored-site difference**, not a countywide air-quality contrast. In the primary like-duration comparison (24-HR BLK AVG; µg/m³), Miami-Dade’s site-day mean was **7.75** versus **6.93** in Broward: **+0.82 µg/m³**. Giving each monitor site equal weight instead gives **7.79 vs 6.95 (+0.83)**. These are descriptive summaries of the supplied monitors, not resident exposure estimates.

## Coverage and comparability
There are only **2 Miami-Dade sites vs 5 Broward sites**. The primary data contain **678 vs 1,748 site-days**; site coverage is 318 and 360 days in Miami-Dade, versus 313–365 days per site in Broward. A county aggregate exists on all **366** calendar days in each county, but each daily mean represents an average of available monitors (typically about 1.9 Miami-Dade sites versus 4.8 Broward sites). All seven mapped monitor points fall inside their assigned county polygons; that checks attribution, not spatial representativeness. Miami-Dade’s two primary sites use different POCs (3 and 1); the POC-3-only sensitivity leaves just one Miami-Dade site.

## Stability and limits
The direction is fairly stable in these observations: the daily county-monitor mean is higher in Miami-Dade on **280/366** paired dates (82 lower, 4 tied), and in **11 of 12 months** (April is −0.20). A 1-HOUR alternative gives +0.84; equal-site leave-one-site-out contrasts remain positive (+0.29 to +1.38). Excluding Jan 1—when exceptionally high readings occurred at several sites, including a 121.8 µg/m³ Miami-Dade value—reduces the primary site-day contrast to **+0.65**, but does not reverse it. This is a sensitivity check, not a basis to discard the day. Mixed 24-hour duration records give a smaller +0.57 equal-site contrast.

Unequal station counts, differing POCs/coverage and unsampled locations prevent defensible countywide inference; daily records are not independent geographic replicates. The supplied file lacks QA validity flags and population/spatial weighting. Do not infer causes or interpolate over unmonitored areas. `results.csv` contains method, monthly, coverage and leave-one-site-out summaries; rerun `analysis.py` to reproduce it.
