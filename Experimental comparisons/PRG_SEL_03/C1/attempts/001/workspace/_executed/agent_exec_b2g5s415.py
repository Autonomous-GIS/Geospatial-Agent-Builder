import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Centre County roads

## Method and choices

- Selected the county feature where `STATEFP=42` and `NAME=Centre` (GEOID `42027`).
- Used the county envelope only to prefilter the statewide roads layer; then tested exact geometry intersection and cut each candidate by the county boundary. Road lengths are the lineal lengths of those clipped geometries, not the full source-feature lengths.
- Reprojected geometries to **EPSG:26918 (UTM zone 18N, metres)** before intersection/length calculation. This is a suitable local projected CRS for Centre County.
- Included only roads whose intersection has positive line length. A boundary-only point contact is not a road segment with measurable within-county length. County-boundary line portions count.
- Kept the source `LINEARID`, `state_code`, and source-recorded `county_geoid` unchanged. `intersected_county_geoid` separately identifies the extraction county; these codes are not interchangeable. `within_county_length_m` is reported in metres, rounded to 0.001 m in CSV.

## Result and validation

`results.csv` contains **8,153** source features (8,153 distinct LINEARIDs), with a total within-county length of **6,696,683.6 m** (about 6,696.7 km). The source-recorded `county_geoid` differs from the intersected county GEOID on 222 rows; these rows were retained rather than relabeled, preserving the source attribution as requested. All output lengths are positive and non-null.

## Re-run

With GeoPandas, Pyogrio, pandas, and Shapely installed, run `python analysis.py`. By default it reads `roads_pa.gpkg` and `counties.geojson` from `AGENT_DATA_DIR` and writes `results.csv` in `AGENT_WORKSPACE`; `--data-dir` and `--output` override those paths. Inputs are not modified.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()),'files',[(x,os.path.getsize(os.path.join(w,x))) for x in ['results.csv','decision_note.md','analysis.py']])