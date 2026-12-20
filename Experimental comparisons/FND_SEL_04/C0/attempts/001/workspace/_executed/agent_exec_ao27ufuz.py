import os
out=os.environ['AGENT_WORKSPACE']
text='''# Arizona county road-provision screening

## Recommendation

For **countywide network-coverage planning**, use **mapped road-km per 100 km² of county land** as the primary screening indicator. It answers a clear geographic question—how much mapped road line is present relative to the territory to be served—and avoids making a sparsely populated county appear well served merely because it has few residents. On this measure, the lowest five are **Greenlee (47.4), Graham (59.7), Yuma (69.0), La Paz (70.4), and Gila (71.3)** km per 100 km².

Treat these as places to investigate, not automatic construction priorities. Pair the geographic screen with the population indicator when considering service demand: **Maricopa, Pima, and Pinal** have the three lowest road-km-per-resident values. For an actual project list, validate candidate corridors with travel-time/accessibility, road condition, traffic, safety, and community need data. None are supplied here. If the planning objective is specifically access to developed places rather than countywide coverage, calculate road length *within* developed land (or use population-weighted access); the developed-land ratio below is only a rough proxy because its road-length numerator includes roads anywhere in the county.

## How rankings change

All three rankings define rank 1 as the lowest indicator value (relatively least mapped road provision under that normalization).

| Indicator | Lowest five counties (rank order) | What it emphasizes |
|---|---|---|
| Road km / 100 km² county land **(recommended primary)** | Greenlee, Graham, Yuma, La Paz, Gila | Geographic coverage, including sparsely settled territory |
| Road km / 1,000 residents | Maricopa, Pima, Pinal, Yuma, Santa Cruz | Mapped road mileage relative to population |
| Road km / km² developed land | Maricopa, Pima, Pinal, Yuma, Santa Cruz | County road mileage relative to mapped developed footprint; interpret cautiously |

The top-five sets from the population and developed-land normalizations are identical, while the county-land ranking differs substantially. Rank correlations (Spearman, across 15 counties) are **−0.37** for county-land vs population, **−0.26** for county-land vs developed-land, and **0.93** for population vs developed-land. Thus “limited provision” depends materially on whether planning means network coverage across territory or mileage relative to residents/developed footprint. Yuma is the one county in all three lowest-five lists, making it a consistent screening candidate, though still not proof of unmet access need.

## Measures and data handling

- County polygons were restricted to Arizona and projected to **EPSG:5070** for area and length calculations. Road features were selected by county GEOID, clipped to county boundaries, and length-summed in kilometers. Included road-like MTFCC classes: S1100, S1200, S1400, S1500, S1630, S1640, S1730, S1740, S1750, S1780. Pedestrian ways, stairs, and bike paths (S1710, S1720, S1820) were excluded. The result is mapped line mileage, not lane-miles.
- Population is the supplied 2024 county estimate. County-land density is `road_km / county_land_area_km² × 100`; per-capita supply is `road_km / population × 1,000`.
- The land-cover raster is 30 m, in EPSG:5070. With no embedded class legend, values **21–24** were interpreted as developed classes (NLCD-style developed codes). Developed area counts valid pixel centers falling inside each county and multiplies by 900 m². The developed-land ratio is total county road km divided by that developed area; it is not a spatial overlay of roads with developed pixels, so it should be treated as contextual, not the preferred allocation metric.
- `county_indicators.csv` contains all 15 counties, the three indicator values, developed-land share, and a limited-provision rank for each indicator. Smaller values get lower (more limited) ranks.

These are relative, input-dependent screening indicators. Differences in road classification/completeness, private and vehicular-trail mapping, actual road usability, and within-county distribution are not resolved by these data. A high countywide road density does not ensure nearby or reliable access for every community.
'''
open(out+'/recommendation.md','w').write(text)
print(os.path.getsize(out+'/recommendation.md'))