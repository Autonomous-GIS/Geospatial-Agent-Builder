# Decision note: Maricopa, Pinal, and Pima counties

## Comparable indicators
Population denominators are 2024 values in the supplied county table. OPEN hospital figures count Arizona hospital-file records with status `OPEN`; general acute is the subset labeled `GENERAL ACUTE CARE`. Rates are records per 100,000 residents, not measures of capacity or access. Reported beds sum non-missing bed values only (reporting coverage is shown). Road length is the sum of supplied road-line geometries after clipping to each county polygon, measured in UTM zone 12N; density divides by polygon area and the per-capita measure by population.

| County | OPEN records (rate/100k) | General acute (rate/100k) | Mapped roads (km) | km/km² | km/1,000 residents |
|---|---:|---:|---:|---:|---:|
| Maricopa | 69 (1.48) | 37 (0.79) | 51,660 | 2.16 | 11.05 |
| Pinal | 6 (1.17) | 4 (0.78) | 19,029 | 1.37 | 37.03 |
| Pima | 21 (1.94) | 9 (0.83) | 25,065 | 1.05 | 23.20 |

## What differs, and what follows
Pinal is the clearest divergence: it has the fewest OPEN records and a lower all-record rate than Pima, yet the most mapped road length per resident (despite the lowest road length per land area). Pima has both more OPEN records and a slightly higher general-acute record rate per resident than Pinal; however, general acute care forms a larger share of Pinal's smaller OPEN-record total (4/6 versus 9/21). Maricopa has by far the largest totals and the densest road network by area; its per-resident road length is lowest, and its general-acute record rate is not highest. Thus totals, land-area density, and population-normalized indicators tell distinct stories. These data support describing recorded facility counts and mapped network extent only—not travel-time access, service quality, usable road condition, capacity, demand, or adequacy. Bed totals are incomplete: non-missing bed values cover 55/69 Maricopa, 3/6 Pinal, and 16/21 Pima OPEN records, so they should not be treated as complete county capacity.

## Scope
Inputs: `hospitals.csv`, `county_population.csv`, `counties.geojson`, and `roads_az.gpkg`. Counts represent source records; mapped road length reflects the supplied line dataset and its coverage/classification, not a verified inventory of passable public roads.
