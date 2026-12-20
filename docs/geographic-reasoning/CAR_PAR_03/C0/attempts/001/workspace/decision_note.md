# Decision note: Pinal County tract poverty vs. 20%

## Finding
Most Pinal County tracts are below the 20% reference: 81 of 95 tract estimates are below it, 13 are above, and one has no computable rate. The county-wide poverty-universe-weighted estimate is 11.1%. Tract rates range from 0% to 42.1% (median 9.6%), so the countywide average hides substantial local variation. The 20% value is used as a comparison benchmark, not as a policy or eligibility threshold.

## Map and data
`map.png` colors each tract by its estimated poverty rate; the color scale is centered on 20%, with lower rates in blue and higher rates in warm colors. `map_data.csv` provides the tract GEOID, poverty-universe and below-poverty estimates, computed rate, percentage-point difference from 20%, and comparison category. `analysis.py` reproduces both outputs from the supplied `acs_az.csv` and the `tracts` layer in `tracts_az.gpkg`, joining on full Census GEOID and projecting to UTM zone 12N for mapping.

Rates are calculated as below-poverty estimate divided by poverty-universe estimate. The 11.1% county figure is the sum of estimated persons below poverty divided by the sum of the tract poverty-universe estimates (not an unweighted average of tract rates). One tract's poverty-universe denominator is zero, so its rate is unavailable and it is shown in gray.

## Caution
The provided inputs do not identify an ACS vintage or estimate period, so none is inferred here. These are estimates; no margins of error or significance tests were supplied. A tract above or below 20% should not be interpreted as statistically different from that reference without uncertainty analysis. Tracts are not equal in population, and this descriptive map does not establish causes or identify individual circumstances.
