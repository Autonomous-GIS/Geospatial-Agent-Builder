# Pinal County hospital proximity comparison

## Result
For 95 Arizona census tracts in Pinal County, 33 tract locations have at least one recorded OPEN hospital within 5 km, versus 56 within 10 km. Across tract rows, counts sum to 37 at 5 km and 71 at 10 km (+34 tract–hospital incidences; facilities near multiple tract locations are counted more than once). **23 tracts change from zero at 5 km to positive at 10 km**: 20 have one hospital and 3 have two within 10 km. Another 39 remain at zero within 10 km; 31 tracts have any increase in count.

## Method and interpretation
Each tract location is its supplied Census internal point (`INTPTLAT`/`INTPTLON`), not its polygon centroid. For each point, the analysis counts unique hospital IDs with status exactly `OPEN` at inclusive WGS84 ellipsoidal geodesic distances ≤5,000 m and ≤10,000 m. It uses every OPEN record in the supplied multi-state inventory, including out-of-county providers; none outside Arizona is within 10 km of a Pinal tract location. Hospital latitude/longitude are treated as WGS84 because the CSV does not specify a datum. Results describe geometric proximity, not road travel/access time, service eligibility, capacity, quality, or realized access.

## Data and limits
Inputs: `tracts_az.gpkg` (layer `tracts`) and `hospitals.csv`. The tract layer yields 95 unique Pinal GEOIDs. The hospital inventory has 1,604 OPEN rows with unique IDs and coordinates across multiple states; the closest non-Arizona OPEN record is about 392 km from a Pinal tract location. The provided files do not establish an observation/vintage date, so OPEN status and inventory completeness are only as recorded in those inputs. The WGS84 datum assumption and use of tract internal points are limitations.

See `results.csv` for one row per tract, counts, change flag, and counted hospital IDs; run `analysis.py` to reproduce it.
