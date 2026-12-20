import os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
text='''# Hospital road-context estimate — Travis County, Texas

## Deliverables and scope

`hospital_road_context.csv` contains one row for each of the **27** records in `hospitals.csv` whose state is TX, county is Travis, and status is OPEN (case-insensitive matching; the selected records have county FIPS 48453). Hospital records are kept individually by `hospital_id`, including locations that are close together. The analysis estimates mapped road-line length around each recorded hospital at two circular neighborhood radii: **1 km** and **5 km**. The hospital county filter determines which hospitals are included; roads are not clipped at the Travis County boundary.

## Method

1. Read hospital coordinates from `hospitals.csv` and use the supplied `roads` line layer from `roads_tx.gpkg`. No road-class filter was applied: all mapped line features in the layer are included.
2. Project hospital points and nearby road geometry from WGS 84 (EPSG:4326) to **WGS 84 / UTM zone 14N (EPSG:26914)**, a local metric projection suitable for the Austin area.
3. Around each point, make planar circular buffers of 1,000 m and 5,000 m radius. Spatially select road features that intersect each buffer, intersect (clip) the lines to the buffer, and sum the lengths of the clipped portions. This avoids counting a whole long road feature merely because it touches the neighborhood. Results are in kilometres.
4. Also report road length density (summed clipped length divided by buffer area, in km of road per km²) and the number of source road features with a positive-length intersection. Feature counts are supplementary and depend on how the source represents/segments roads; they are not counts of unique named roads. Length and density values are rounded to six decimal places in the CSV.

## Reading the comparison

Across the 27 hospitals, mean mapped road length is **38.19 km** (median 37.54 km) within 1 km, versus **827.20 km** (median 889.07 km) within 5 km. The larger radius has more total road length, as expected because it covers much more area; mean length is about 21.7 times as large. Mean road-length density is **12.16 km/km²** at 1 km and **10.53 km/km²** at 5 km, showing that total length and local concentration are different comparisons. These are descriptive summaries of mapped linework, not measures of road access, travel time, capacity, or condition.

## Caveats

These estimates reflect only the roads represented in the supplied Texas road layer and its geometry/classification. They may omit unmapped roads and do not distinguish public/private access, road hierarchy, direction, barriers, or passability. Line length is measured in the projected plane, and neighborhoods are straight-line circles rather than network-distance catchments. Nearby hospitals can have overlapping buffers, so their estimates are not independent; each hospital is nevertheless evaluated separately. The source hospital coordinates and OPEN status are used as recorded and were not independently verified. A missing hospital attribute such as beds remains missing rather than being imputed.

## CSV fields

The file retains hospital identifiers and basic supplied descriptors (`hospital_id`, `name`, `state`, `county`, `county_fips`, coordinates, `beds`, `type`, `status`) and adds `road_length_km_1km`, `road_density_km_per_km2_1km`, `road_feature_count_1km`, plus equivalent fields ending in `_5km`.
'''
(W/'methods.md').write_text(text)
import pandas as pd
c=pd.read_csv(W/'hospital_road_context.csv')
print('CSV rows/columns:',c.shape,'unique ids:',c.hospital_id.nunique())
print('outputs:',[(p.name,p.stat().st_size) for p in [W/'hospital_road_context.csv',W/'methods.md']])
