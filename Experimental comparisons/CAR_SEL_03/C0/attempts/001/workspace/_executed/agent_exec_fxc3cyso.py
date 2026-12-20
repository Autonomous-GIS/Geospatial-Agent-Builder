import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Pima County residents below poverty

## Measure and geography
The map colors each of 270 Pima County census tracts by the ACS-supplied `below_poverty_est` count: estimated residents below poverty, not a poverty percentage or rate. I selected Pima County using Arizona FIPS 04 and county FIPS 019, then joined the tract estimates to the supplied tract polygons by the full 11-digit GEOID. The map uses the supplied Arizona tract boundaries and a local metric projection (EPSG:26912); the small Arizona locator highlights Pima County.

## Classification and communication
Counts are right-skewed, so a five-class quantile scheme makes geographic variation visible without allowing a few high-count tracts to compress the rest of the map. The observed class breaks are 0–152, 153–300, 301–521, 522–879, and 880–3,344 estimated people. Darker orange means a larger absolute estimated count. These are data-derived quantile bins, not equal-width intervals; class sizes are approximately equal. Consequently, a darker tract can reflect more residents overall as well as higher poverty prevalence. The map and its legend explicitly identify the measure as a count.

## Files and limitations
`map_data.csv` contains one row per mapped tract, its GEOID and tract name, the below-poverty estimate, poverty-universe estimate, and total-population estimate. No rates are calculated. `analysis.py` recreates the CSV and map from the read-only inputs in `AGENT_DATA_DIR`.

These are survey estimates, not exact headcounts. Supplied files do not identify the ACS vintage or provide margins of error/uncertainty intervals, so neither is inferred here. The poverty estimate pertains to the poverty universe, which can differ from total tract population. Treat close differences between tracts cautiously.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('word count',len(note.split()),'files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['map.png','map_data.csv','decision_note.md','analysis.py']])