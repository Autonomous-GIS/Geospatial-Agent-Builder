import os, textwrap, pandas as pd
ws=os.environ['AGENT_WORKSPACE']
review='''# Map review: Coconino County mapped road-line concentration

## Deliverables
- `coconino_road_map.png` — two-panel tract map: unique mapped-line density and total unique mapped-line length, with a Flagstaff detail inset.
- `tract_road_values.csv` — 39 tract records and the mapped values, areas, ranks, and source-feature intersection counts.

## Measure and processing
I treated **concentration** as unique mapped line length per unit of Census tract land area. The comparison representation is **absolute unique mapped line length per tract**. These answer different questions: local linework intensity versus total mapped network footprint.

Inputs were `tracts_az.gpkg` and `roads_az.gpkg`. I selected Arizona/Coconino tracts (`STATEFP=04`, `COUNTYFP=005`; 39 tracts) and road records tagged `state_code=AZ`, `county_geoid=04005` (50,625 line features). All MTFCC classes in the supplied road layer were retained; the result should therefore be read as mapped road-layer linework, not as a verified inventory of public, drivable roads only. The input files did not provide a vintage/date.

Roads and tract polygons were projected from EPSG:4326 to **NAD83 / UTM zone 12N (EPSG:26912)** for length measurement. I dissolved the selected lines into a unique mapped footprint so coincident/overlapping source lines count once, clipped that footprint to the Coconino tract geometry, and allocated linework lying on shared tract boundaries equally to the two adjacent tracts. The allocated tract totals reconcile to **42,793.33 km** of unique linework. Density is `mapped_line_km / (ALAND / 1,000,000)`, where the tract `ALAND` field is in square metres and excludes water. Total land area in the selected tracts is **48,216.13 km²**; the area-weighted county density is **0.888 km/km²**.

The CSV's `source_feature_records_intersecting_tract` is a separate count of source records touching each tract; a source feature that crosses a tract boundary can be counted in both. The length metric itself is dissolved and boundary-adjusted, not a sum of those record counts.

## Classification
Each panel uses its own **five-quantile** classification across the 39 tracts; breaks are data-dependent and independently calculated, so corresponding colors in the two panels do not represent equal numeric values. The plotted rounded breaks are:

- Density, km/km²: **0.17, 1.00, 1.55, 4.67, 7.33, 11.69**.
- Total length, km: **9, 35, 63, 86, 2,179, 6,692**.

The unusually wide upper total-length intervals are a consequence of the strongly skewed tract totals, not a change in scale. The Flagstaff inset uses the same classes as its countywide panel.

## How the second representation changes the interpretation
The density map concentrates its highest values in compact Flagstaff tracts: the five highest are tracts **4 (11.69 km/km²), 8 (10.79), 11.03 (10.74), 3.02 (10.42), and 10 (10.10)**. This is the clearer representation for comparing how tightly mapped lines are packed relative to tract land area.

The total-length map instead emphasizes the county's very large rural tracts. Its highest are **23.01 (6,692 km), 15 (6,587 km), 9451 (5,400 km), 22.01 (4,667 km), and 9450 (4,009 km)**. For example, tract 23.01 has the most mapped linework in total but only **0.67 km/km²**, far below the Flagstaff leaders. There is **no overlap** between the two top-five lists, and the Spearman rank correlation between tract total length and density is **−0.77**. The apparent reversal is largely the effect of tract land-area differences: large tracts can contain more total linework while having low linework density.

For the stated question about *concentration*, the area-normalized density is the more informative primary view; the total-length panel is a useful companion when the question is how much mapped line network lies in each tract. Neither is a measure of road use or service quality.

## Limitations and interpretation cautions
- The road file's date/vintage is not supplied, so currency cannot be assessed. The supplied MTFCC categories are retained without filtering to a narrower public-road definition.
- Dissolving coincident lines avoids counting the same mapped footprint multiple times, but means this is **unique centerline-footprint length**, not lane-kilometres or a count of separately attributed road features.
- Equal sharing of boundary linework is an explicit allocation convention. The source-feature counts can include the same crossing feature in adjacent tracts.
- Density is a geometric land-area rate, not a population-, vehicle-mile-, or lane-adjusted rate. It does not establish access, traffic, condition, safety, or risk; the map contains no exposure denominator.
- Quintiles aid relative comparison within this county but do not imply meaningful policy thresholds. The countywide total can be distorted visually by the enormous range of tract sizes, which is why both representations are shown.
'''
path=os.path.join(ws,'map_review.md')
open(path,'w').write(review)
# validate deliverables
import geopandas as gpd
from PIL import Image
csv=pd.read_csv(os.path.join(ws,'tract_road_values.csv'))
img=Image.open(os.path.join(ws,'coconino_road_map.png'))
print('review bytes',os.path.getsize(path),'csv rows/cols',csv.shape,'img size',img.size,img.mode)
print('files',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['coconino_road_map.png','tract_road_values.csv','map_review.md']])
print('csv columns',csv.columns.tolist())
print('unique geoid',csv.GEOID.nunique(),'nulls',int(csv.isna().sum().sum()),'density minmax',csv.mapped_line_density_km_per_land_km2.min(),csv.mapped_line_density_km_per_land_km2.max())
