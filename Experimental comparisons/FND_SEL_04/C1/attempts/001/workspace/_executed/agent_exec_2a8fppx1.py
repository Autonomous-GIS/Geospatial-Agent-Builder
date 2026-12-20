from pathlib import Path
import os,pandas as pd
w=Path(os.environ['AGENT_WORKSPACE'])
text='''# Arizona county mapped-road provision: indicator choice and planning recommendation

## Recommendation

For **county-level screening of mapped road supply within developed places**, use **mapped road centerline km per km² of developed land** as the primary indicator (`road_km_per_km2_developed_land` in `county_indicators.csv`). It avoids treating vast undeveloped county acreage as if it were all a road-service area, which makes total-land road density answer a different question. On this measure, the lowest four counties are **Maricopa (14.91), Pima (22.21), Pinal (29.87), and Yuma (35.40) km/km² developed land**. Rank 1 is the lowest value / highest relative screening priority.

Use this as a **screen, not an allocation formula**. It describes mapped linear road supply relative to a developed-land footprint; it does not establish that roads are inadequate, accessible, safe, in good condition, or congested. For an equity question about resident-normalized supply, inspect road km per 1,000 residents as a companion diagnostic. If the planning goal is rural coverage or remoteness, total-land road density may instead be relevant. If the actual goal is access to services, none of these length ratios is sufficient: use population-weighted network travel time/accessibility to destinations.

## Why the county priority list changes

The three indicators use the same mapped road-length numerator but very different denominators:

| Indicator (lower = less mapped road provision) | Lowest four Arizona counties |
|---|---|
| Road km per 1,000 residents | Maricopa, Pima, Pinal, Yuma |
| Road km per km² of total county land | Greenlee, Graham, Yuma, La Paz |
| Road km per km² of developed land | Maricopa, Pima, Pinal, Yuma |

The population and developed-land measures produce the same bottom four here, and their county rankings are strongly aligned (Spearman rank correlation **0.94** across 15 counties). They are not interchangeable, but in this dataset both highlight the large-population / extensive-developed-footprint counties. The total-land ranking is substantially different: it elevates **Greenlee and Graham** (ranks 1 and 2 on low total-land density) and **La Paz** (rank 4), while Maricopa ranks last-lowest (15th) by that indicator. This is the expected consequence of dividing by all county land, including large sparsely developed areas. Yuma is consistently in the bottom four under all three denominators.

## Definitions and processing

- **Study area and population:** the 15 Arizona counties. County population is the supplied `population_2024` value.
- **Road numerator:** sum of projected centerline lengths in kilometres from `roads_az.gpkg`, clipped to county boundaries. Included MTFCC classes: S1100, S1200, S1400, S1500, S1630, S1640, S1730, S1740, S1750, and S1780 (major, secondary, local, vehicular-trail, ramp, service, alley, private/internal, and parking-lot road classes). Pedestrian-path and bicycle-path classes S1710, S1720, and S1820 were excluded. Exact repeated geometries within the same county assignment were deduplicated; county clipping prevents a boundary-crossing record from contributing length outside its county.
- **Measurement CRS:** EPSG:5070 (metres), appropriate for measuring the Arizona-wide lines and areas.
- **Total-land density:** road km divided by supplied county `CENSUSAREA`, converted from square miles to km² (land area).
- **Developed-land density:** road km divided by 30 m raster area in classes 21–24, interpreted as developed open space, low, medium, and high intensity. Counties were rasterized to the land-cover grid; pixel area is 900 m². The input raster has no supplied class legend or vintage metadata, so the NLCD class interpretation is an assumption to verify against source documentation before operational use.
- **Resident-normalized supply:** road km / population × 1,000.
- **Ranks:** ascending values, so rank 1 means lowest mapped road supply relative to that denominator. The `bottom_quartile_*` columns flag the four lowest-ranked counties (4 of 15; a descriptive screen, not a statistical significance threshold).

## Interpretation and caveats

The roads are a mapped snapshot with no source date identified in the supplied files, while the population field is explicitly 2024 and the land-cover raster's date is not provided. MTFCC and coverage choices affect length; a mapped centerline is not lane-kilometres, capacity, condition, public access, network connectivity, or realized travel time. The included road classes also include vehicular trails and private/internal road types, which may not be equally usable by the public. County averages hide within-county gaps and can obscure where people, roads, and development are located. Before committing funds, validate source dates and classes, inspect local road coverage, and supplement this screen with network connectivity/accessibility, population distribution, road condition, and access restrictions relevant to the planning objective.

## Deliverable

`county_indicators.csv` contains all 15 counties, the three comparable indicators, units encoded in column names, county inputs/denominators, low-is-limited ranks, and bottom-quartile flags.
'''
(w/'recommendation.md').write_text(text,encoding='utf-8')
# verify artifacts and fields
x=pd.read_csv(w/'county_indicators.csv')
assert len(x)==15 and x.county_geoid.nunique()==15 and not x.isna().any().any()
assert sorted(x.rank_low_per_developed_land.tolist())==list(range(1,16))
assert sorted(x.rank_low_per_total_land.tolist())==list(range(1,16))
assert sorted(x.rank_low_per_resident.tolist())==list(range(1,16))
assert (x.filter(like='bottom_quartile_').sum().tolist()==[4,4,4])
print('validated',len(x),'rows; files:',[(p.name,p.stat().st_size) for p in [w/'county_indicators.csv',w/'recommendation.md']]); print('CSV columns',x.columns.tolist())