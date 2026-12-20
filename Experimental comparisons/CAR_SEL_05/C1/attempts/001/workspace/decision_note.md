# Decision note — Arizona mapped road provision

## Representation and measure
Use a county choropleth of **mapped road miles per county square mile**, rather than total road miles. The ratio reduces the direct advantage that large counties get from having more land. Line lengths and polygon areas were measured after reprojection to EPSG:5070 (CONUS Albers equal-area); county area is the projected polygon area. The map labels each county rounded to 0.01 mi/sq mi; `map_data.csv` preserves the county-level quantities, including mapped line miles, area, feature count, and a population-normalized comparison. Census-reported area is included as an area cross-check.

All 480,810 line features in the supplied roads layer are counted using its `county_geoid` assignment; no road classes were silently dropped. Thus the inventory includes local and major roads, vehicular trails, private/internal and parking-lot roads, and a small number of mapped pedestrian/bike features. It is a mapped-network indicator, not a count of public paved roads.

## What the map reveals
Density ranges from **0.77** mapped mi/sq mi in Greenlee to **3.49** in Maricopa. The map compares mapped line intensity against county land area; it does not let sheer county size stand in for provision. A different planning question yields a different view: the secondary road-mile-per-1,000-residents column ranges from **6.88** in Maricopa to **377.34** in Apache. Residents are not interchangeable with land area, so the alternative is not a correction to the map; it highlights the denominator choice.

## Limits
County averages conceal within-county gaps and urban/rural variation. Line density alone cannot establish access, connectivity, travel times, road condition, capacity, safety, ownership, service quality, or whether mapped segments are usable/public. Road and polygon vintages are not supplied; the population table is for 2024. A midpoint check found 1,663 features (0.35%) with 651 mapped miles (0.33%) outside the polygon matching their source county key. We retain the supplied county assignments; these boundary mismatches may slightly affect county totals. Results also depend on source completeness. They support screening and comparison, not an investment decision without local network, condition, demand, and access evidence.
