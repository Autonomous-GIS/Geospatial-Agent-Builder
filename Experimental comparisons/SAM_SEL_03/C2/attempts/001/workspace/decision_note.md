# Pinal County hospital-proximity comparison

## Result
Among 95 Pinal County census tracts, 6 contain at least one recorded OPEN Arizona hospital point (7 records total); 89 contain none. **50 of those 89 no-internal-hospital tracts have a nearest recorded OPEN Arizona hospital within 10 km** of the tract’s Census internal point. Nearest distances range from 0.830 to 44.223 km across all 95 tracts. See `results.csv` for every tract and its nearest hospital ID, county, and recorded type.

## Definitions and method
Tracts were selected from `tracts_az.gpkg` by state/county FIPS 04/021 (GEOID retained as text). “Within tract” means a hospital coordinate is strictly within the tract polygon. The 135 eligible facilities are all rows in `hospitals.csv` with `state=AZ` and `status=OPEN`, without filtering by hospital type; counts are recorded facility points, not beds or service capacity. The nearest facility search uses the full Arizona eligible set, including hospitals outside Pinal County. Distance is WGS84 ellipsoidal geodesic distance from each tract’s supplied Census internal point (`INTPTLAT`/`INTPTLON`) to the hospital point. The highlight is `internal count = 0` and distance `<= 10 km`.

## Interpretation and limitations
This is a point-proximity screening measure, not road distance or travel time. A tract internal point is a representative location, not every resident’s location; therefore the 10 km flag does not mean all (or any specified share of) tract residents are within 10 km. The hospital count treats all recorded OPEN types equally and does not establish service availability, capacity, eligibility, quality, affordability, or actual use. The supplied files do not identify a reference date/vintage; statuses and coordinates are taken as recorded. Hospital source fields include state, IHS, and VA sources. No population denominator was supplied, so results are tract counts, not population coverage.

Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to regenerate `results.csv`.
