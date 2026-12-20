import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Centre County land-cover summary

## Method

`analysis.py` provides the reusable `summarize_classes_by_zone()` function and a command-line run for the supplied data. The run selected Centre County, Pennsylvania (county GEOID `42027`) from `counties.geojson`, reprojected its geometry from EPSG:4326 to the raster CRS, and summarized band 1 of `landcover_pa.tif`. The raster is a 30 m categorical grid in EPSG:5070; value 0 is nodata. Nodata/masked pixels (and non-finite values, if present) are excluded.

Pixel assignment is center-based (`all_touched=False`). Each class percentage is `100 × class pixel count / valid included pixel count`, not the percentage of county geometric area. The CSV contains one row per observed class with its code, count, shared valid-pixel denominator, and percentage. Class codes are retained without names because no authoritative legend was supplied. The reusable function also returns a coverage table to distinguish zones with no valid pixels.

## Results and checks

The county summary contains 15 observed classes across 3,211,251 valid pixels. Deciduous forest (code 41) is the largest class: 1,838,439 pixels (57.2499%). Class counts sum exactly to the valid-pixel denominator and percentages sum to 100% within floating-point rounding. Results are in `results.csv`.

## Caveats / rerunning

The summary describes rasterized, valid pixel coverage; it is not a land-cover area estimate, and the raster's classification date/legend were not available in the supplied inputs. County boundary and pixel-edge conventions can affect results. To include every touched pixel, rerun `python analysis.py --all-touched`; this changes counts and must not be mixed with the default output. The script accepts alternate raster/zone/output paths with `--raster`, `--zones`, and `--output`.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('words',len(note.split()),'files')
for f in ['analysis.py','results.csv','decision_note.md']:
 p=os.path.join(ws,f); print(f,os.path.getsize(p))