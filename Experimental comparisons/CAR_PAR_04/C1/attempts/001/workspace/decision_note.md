# Decision note: OPEN hospitals in Pima County

## Selection and measure
Selected source records with state AZ, county FIPS 4019 (Pima), and status OPEN. County FIPS is used to define record membership; the supplied county polygon is used for geographic context. The map contains 21 records: 16 with positive recorded bed capacity, 5 with missing/unknown capacity, and 0 with a recorded zero.

## Encoding
Positive bed counts are circles whose **area is proportional to recorded beds** (linear area scale; maximum nominal diameter 34 pt). Missing capacity is shown as an orange X, not as zero. A hollow diamond is reserved for recorded zero; no selected record has zero beds, so none appears on the map. This prevents unknown and zero from being conflated. No capacity is inferred or imputed.

## Geography and data checks
Coordinates and county boundary were reprojected to UTM zone 12N (EPSG:32612). Hospital points were retained at their supplied coordinates. 1 point(s) fall outside the supplied Pima boundary despite being recorded under Pima County FIPS: 7885739. The point is not relocated or silently dropped; it is flagged on the map and in `map_data.csv` (`within_pima_boundary`). Facility IDs are retained in the CSV for lookup.

## Inputs and limitations
Inputs are the provided `hospitals.csv` and `counties.geojson`; no external data or corrections were applied. The source files provide no date-of-record metadata here, so the map should be read as the supplied snapshot, not as a claim of current operating status or current capacity.
