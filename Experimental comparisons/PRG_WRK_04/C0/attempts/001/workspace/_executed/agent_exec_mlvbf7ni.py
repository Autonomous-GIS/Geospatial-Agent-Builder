import os, pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Land-cover summary: Centre and Allegheny counties, Pennsylvania

## Result
The raster contains 3,211,251 valid pixels inside Centre County and 2,176,133 inside Allegheny County. Centre is predominantly deciduous forest (1,838,439 pixels; 57.2499%), followed by mixed forest (13.6598%) and pasture/hay (9.1349%). Allegheny is also led by deciduous forest (732,171; 33.6455%), with developed open space (20.8142%) and developed low intensity (19.2159%) next. `results.csv` reports counts and shares for all 15 classes observed in either county (30 county-class rows); shares use each county's valid-pixel total as denominator.

## Method and decisions
`analysis.py` reads `landcover_pa.tif` and `counties.geojson` from `AGENT_DATA_DIR`, selects Centre (GEOID 42027) and Allegheny (42003), reprojects county polygons to the raster CRS, and masks each county separately. Raster cells are selected using the default pixel-center rule (`all_touched=False`); cells outside the county and raster NoData (0) are excluded. Counts are raster cells, not independently measured land area; at this raster's 30 m resolution they represent nominal equal-area cell coverage. Percent shares are rounded to six decimal places in the CSV.

Raster codes are named using the standard NLCD class legend. The input raster has no product/year metadata tags, so its exact source product and vintage cannot be confirmed from the supplied files. Boundaries and raster resolution/classification accuracy also constrain the result; the summary should not be read as field-verified land cover.

## Reproduce
Run `python analysis.py` with `AGENT_DATA_DIR` pointing to the supplied read-only inputs and `AGENT_WORKSPACE` set to the desired output directory. The script writes `results.csv` there.
'''
(w/'decision_note.md').write_text(note)
print('word count',len(note.split()),'files',[(p.name,p.stat().st_size) for p in [w/'results.csv',w/'decision_note.md',w/'analysis.py']])