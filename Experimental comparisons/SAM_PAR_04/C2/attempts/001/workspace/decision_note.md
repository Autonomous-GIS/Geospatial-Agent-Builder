# Decision note: roads near recorded OPEN Centre County hospitals

## Measure and method
Compared the three `hospitals.csv` records marked OPEN in Centre County, PA. The CSV’s `name` field contains “Pennsylvania,” not facility names, so facilities are identified by hospital ID and type. For each recorded point, mapped road-line lengths were clipped to independent 500 m and 1,000 m Euclidean circles. “Concentration” is clipped road length (km) divided by full circular-buffer area (km²), reported as km/km². Measurements use EPSG:32618 (metres). Included MTFCC classes S1100, S1200, S1400, S1500, S1630, S1640, S1730, S1740, and S1780; pedestrian walkways (S1710) and stairs (S1750) were excluded. Source coincident lines were retained in the primary results; line segments were intersected with each buffer (point-only contacts contribute zero length). Ranks are descending concentration (1 = highest); rank change is 1,000 m rank minus 500 m rank.

## Findings

| Hospital ID (type) | 500 m length | 500 m concentration (rank) | 1,000 m length | 1,000 m concentration (rank) | Rank change |
|---|---:|---:|---:|---:|---:|
| 19316823 (rehabilitation) | 5.651 km | 7.195 (1) | 14.831 km | 4.721 (2) | +1 |
| 20116828 (psychiatric) | 3.419 km | 4.353 (2) | 10.508 km | 3.345 (3) | +1 |
| 22916803 (general acute care) | 3.267 km | 4.159 (3) | 20.702 km | 6.590 (1) | −2 |

The general acute care hospital moves from third at 500 m to first at 1,000 m; the other two each fall one place. All buffers of a given radius have equal area, so concentration and length produce identical rankings at that radius.

## Limits and checks
These are mapped-line quantities, not measures of access, connectivity, traffic, or road completeness; hospital OPEN status is the supplied record, not independently verified. Source dates/completeness are unspecified. Byte-identical eligible line geometries with distinct IDs were preserved (up to two extra records per buffer); a sensitivity counting each byte-identical geometry once leaves rankings unchanged, but lowers concentrations, e.g. rehabilitation 500 m from 7.195 to 6.309 km/km². The two excluded pedestrian/stair features add 0.242 km in rehabilitation buffers and none elsewhere. Synthetic boundary-crossing accounting conserved 2,000 m; sampled projected-vs-geodesic line lengths differed by at most 0.033%.

See `results.csv` for full values and sensitivities; `analysis.py` reproduces the calculation. `analysis_diagnostics.json` contains validation details.
