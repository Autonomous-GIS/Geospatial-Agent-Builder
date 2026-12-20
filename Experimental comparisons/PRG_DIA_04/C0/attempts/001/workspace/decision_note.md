# Centre County hospital proximity analysis

## Method
All 41 Centre County tracts (GEOID prefix 42027) were joined to ACS estimated population by 11-digit GEOID. Tract locations are polygon centroids calculated after projection to EPSG:5070; hospital points were projected to the same CRS. A link is a recorded hospital with status `OPEN` and a point-to-centroid distance of **10.000 km or less**. All recorded OPEN facilities in the input were eligible regardless of county/state; the radius, not county boundaries, defines proximity. This is straight-line distance, not a travel route. `results.csv` has one row per tract, including those with no qualifying facility. The relationship-level population field repeats a tract's population once per linked hospital.

## Results
- Tracts with at least one OPEN hospital within 10 km: **29 of 41**.
- Qualifying tract-hospital relationships: **37**; distinct recorded facilities represented: **3**.
- Population summed once across covered tracts: **115,416**.
- Population summed across tract-hospital relationships: **156,223**.
- Relationship-level excess due to repeated tract population: **40,807 (35.4% above the distinct covered-tract total)**.

Relationship-level totals are not unique people: each covered tract's population is counted once per qualifying hospital. The tract-level total is the nonduplicated sum for tracts whose centroid is within 10 km of at least one recorded OPEN facility. Estimates are tract-wide and do not mean every resident lives within 10 km.

Qualifying facility records: ID 19316823 (source name: Pennsylvania); ID 20116828 (source name: Pennsylvania); ID 22916803 (source name: Pennsylvania). The supplied name field is recorded as `Pennsylvania` for these facility IDs, so IDs are the unambiguous identifiers in the tract listing.

## Interpretation and caveats
This is a geographic screening analysis, not a measure of access, capacity, quality, or utilization. Results depend on centroid representation, supplied status/coordinates, and the 10-km straight-line threshold. Each link receives the full tract population; no within-tract allocation is attempted. Missing or incorrect source records and facilities outside the supplied hospital file are not captured.
