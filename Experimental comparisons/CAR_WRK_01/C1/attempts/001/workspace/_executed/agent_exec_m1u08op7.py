import os
W=os.environ['AGENT_WORKSPACE']
note='''# Centre County planning map series — design and methods

## Deliverables
- `centre_poverty_map.png` — tract estimated poverty rate
- `centre_developed_map.png` — tract developed-land share
- `mapped_values.csv` — 41 Centre County tracts with mapped measures and supporting counts

## Geography, sources, and checks
The mapped unit is the Census tract. Inputs were `acs_pa.csv`, `tracts_pa.gpkg`, and `landcover_pa.tif` from the supplied data directory. County and state FIPS (42/027) selected the Centre County tracts. ACS-style estimates were joined to polygons on 11-character GEOID; the join was one-to-one and complete (41 of 41). The poverty universe is zero in tract 42027011202, so its rate is undefined and shown as No data, not zero. The ACS estimate vintage and land-cover product/version were not included in the supplied file metadata; do not infer a reference year from these outputs.

The tract layer is in EPSG:4326 and was transformed to EPSG:5070 for mapping and raster overlay. Both maps use the same projected extent, panel dimensions, County outline, tract boundaries, subdued neighboring-tract context, blue sequential palette, and gray No data treatment.

## Measures and classification
- **Poverty rate (%)** = `below_poverty_est / poverty_universe_est × 100`. This is the ratio of the two supplied tract estimates, not a countywide population-weighted rate. Fixed legend intervals: **0–5, >5–10, >10–20, >20–30, >30** percent.
- **Developed-land share (%)** = pixels coded as developed (codes **21–24**) divided by valid non-water land-cover pixels, ×100, for each tract. Codes **0** (NoData) and **11** (open water) are excluded from the denominator. Raster codes were interpreted according to the standard NLCD-style land-cover code scheme; the input itself did not provide a legend, so this interpretation should be confirmed with the data provider before operational use. Fixed legend intervals: **0–10, >10–25, >25–50, >50–75, >75** percent.

The land-cover raster is 30 m in EPSG:5070. Pixels were assigned to tracts by pixel-center inclusion (`all_touched=False`); these are raster-sample shares, not exact vector area intersections. `mapped_values.csv` includes the numerator/denominator estimate fields for poverty and pixel counts used in the land-cover share. Rates are stored as percentages (not proportions), to four decimal places in the CSV.

## Interpretation notes
The bins are fixed separately for the two measures and are not intended to imply that the same numeric cutoffs apply across maps. Both use the same light-to-dark blue progression to consistently indicate lower-to-higher values. Tract 42027012100 has a poverty-universe estimate of only 20 and a resulting estimated rate of 100%; that value is mapped but is especially unstable and should be interpreted cautiously. A tract with zero poverty universe is explicitly missing. Small geographic areas and raster sampling can also affect the developed-land share. These are planning-screening maps, not parcel-level measurements or causal comparisons.
'''
with open(os.path.join(W,'design_note.md'),'w') as f:f.write(note)
# concise final validation
from PIL import Image
import pandas as pd
for fn in ['centre_poverty_map.png','centre_developed_map.png']:
 im=Image.open(os.path.join(W,fn)); print(fn,im.size,im.mode,os.path.getsize(os.path.join(W,fn)))
df=pd.read_csv(os.path.join(W,'mapped_values.csv')); print('CSV rows',len(df),'columns',df.columns.tolist(),'nulls',df.isna().sum().to_dict())
print('note bytes',os.path.getsize(os.path.join(W,'design_note.md')))