import os, geopandas as gpd, pandas as pd
from pathlib import Path
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Centre County tract joint screen — methods

## Purpose and interpretation

This is a tract-level screen identifying Centre County, Pennsylvania census tracts whose **estimated poverty rate** and **developed-land share** are each strictly greater than the corresponding county median across tracts. It is a descriptive, relative screen—not a measure of causation, probability, need, suitability, or regulatory compliance.

## Inputs and spatial unit

- `acs_pa.csv`: tract-level estimates, including the below-poverty estimate and poverty-universe estimate.
- `tracts_pa.gpkg`: census tract boundaries and GEOIDs; Centre County was selected as state FIPS `42`, county FIPS `027`.
- `landcover_pa.tif`: categorical land-cover raster, EPSG:5070, 30 m pixels; value `0` is NoData in the raster.
- Analysis unit: all 41 Centre County census tracts, joined by 11-digit GEOID. Geometries in the output GeoPackage remain in the source boundary CRS (EPSG:4326); raster calculations used EPSG:5070.

The supplied raster has no descriptive metadata identifying its product or vintage. Its class codes are treated as NLCD-style codes: developed classes `21`, `22`, `23`, and `24`; open water `11`. This interpretation is an assumption based on the code values, and should be checked against authoritative raster lineage before use beyond screening.

## Indicator calculations

1. **Estimated poverty rate (%)** = `100 × below_poverty_est / poverty_universe_est`, calculated separately for each tract. A zero or missing poverty universe produces an undefined rate, not zero. The county tract median is the ordinary median of valid tract rates; 40 of 41 tracts had a valid rate.
2. **Developed-land share** = number of raster pixels in developed classes `21–24` / number of land pixels assigned to the tract. The land denominator includes non-NoData classes except open water (`11`); the numerator is a subset of that denominator. Raster class `0` is excluded as NoData. Pixel counts use 30 m raster cell centers: tract polygons were rasterized on the source raster grid with the default center-based rule (`all_touched=False`). Thus each included cell contributes equally, and the share is a raster-based area approximation. The county median is the ordinary median of the 41 tract shares.

No weights or composite score were applied. The two medians were calculated independently. A tract passes each indicator only when its value is **strictly greater than** the median; equality does not pass. The joint screen is the logical AND of those two flags. The invalid poverty-rate tract remains in the output and has `poverty_data_valid=false`; it is not selected.

## Results

- Poverty-rate median: **8.660613%** (40 valid tract rates).
- Developed-land-share median: **0.368656716** (about **36.87%**, 41 tracts).
- Tracts above both medians: **14**.

The CSV and GeoPackage include all 41 tracts, indicator values, thresholds, and flags so the selection can be audited. Set `jointly_above_median=true` to retrieve the selected tracts.

## Limitations

The input files do not supply the land-cover product vintage, provenance, or accuracy metadata; these are therefore not asserted here. Rates and shares are estimates at tract scale and should not be interpreted as individual-level characteristics. The poverty numerator/universe estimates are used as supplied, without uncertainty intervals. Raster edge assignment and class interpretation affect developed-share estimates; no sensitivity analysis across alternate rasterization rules or class definitions was performed. This screen does not establish why poverty and developed land co-occur.
'''
(out/'methods.md').write_text(text)
# Reload and perform basic output validation
csv=pd.read_csv(out/'tract_joint_screen.csv',dtype={'GEOID':str})
g=gpd.read_file(out/'tract_joint_screen.gpkg',layer='tract_joint_screen')
print('csv',csv.shape,'gpkg',g.shape,'crs',g.crs,'unique geoid',csv.GEOID.is_unique,g.GEOID.is_unique)
print('selected counts',int(csv.jointly_above_median.sum()),int(g.jointly_above_median.sum()))
print('match selected IDs',set(csv.loc[csv.jointly_above_median,'GEOID'])==set(g.loc[g.jointly_above_median,'GEOID']))
print('invalid geometries',int((~g.geometry.is_valid).sum()),'null geom',int(g.geometry.isna().sum()))
print('CSV valid headers',csv.columns.tolist())
print('methods bytes',(out/'methods.md').stat().st_size)
print('files',[(x.name,x.stat().st_size) for x in [out/'tract_joint_screen.csv',out/'tract_joint_screen.gpkg',out/'methods.md']])