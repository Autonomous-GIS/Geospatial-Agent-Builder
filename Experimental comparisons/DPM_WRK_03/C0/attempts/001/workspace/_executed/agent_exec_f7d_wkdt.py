import os
w=os.environ['AGENT_WORKSPACE']
note='''# Broward County open hospitals — decision note

## Scope and rule
Used the supplied `hospitals.csv` and `counties.geojson` only. “Recorded OPEN” means the source row has state `FL`, county FIPS `12011` (Broward), and status `OPEN` after trimming/case normalization. This is an administrative-record selection; the county polygon is an independent location QA check, not an alternate inclusion rule. All recorded facility types were retained (no type-based filtering). Coordinates are interpreted as longitude/latitude (EPSG:4326).

## Result and inclusion
Of 1,703 input records, 28 are tagged FL / FIPS 12011; 27 are `OPEN` and included, while one `CLOSED` record is excluded. The 27 included rows comprise 17 general acute care, 7 psychiatric, 2 rehabilitation, and 1 long-term-care records. Their reported bed values total 6,715. These are source-reported capacity figures, not verified staffed or currently available beds.

## Data quality and limitations
All 27 selected records have valid numeric coordinates and positive whole-number bed counts; none has missing beds or coordinates. All 27 point locations are covered by the supplied Broward county geometry. Hospital IDs are unique across the input (and selected records); county names agree with the Broward FIPS. However, every selected `name` value is `Florida`, so the source does not provide facility-specific names here; the records should be distinguished by `hospital_id` and not treated as fully named/independently verified facilities. The data provide no effective/as-of date, so `OPEN` is only the status recorded in this input, not confirmation of present-day operation. Source URL values are retained in the output.

## Deliverables
`facilities.gpkg` contains a `facilities` point layer in EPSG:4326, with source attributes and numeric latitude, longitude, and bed capacity. `audit.csv` contains all 1,703 source rows with inclusion decisions and validation flags. `analysis.py` recreates the outputs from the read-only inputs using `AGENT_DATA_DIR` and `AGENT_WORKSPACE`.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))