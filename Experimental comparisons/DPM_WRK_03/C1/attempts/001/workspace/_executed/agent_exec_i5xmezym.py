from pathlib import Path
import os, subprocess, sys
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py'; s=p.read_text(); s=s.replace('boundary = counties.loc[counties["GEOID"].astype(str).eq("12011")].to_crs("EPSG:4326").geometry.unary_union','boundary = counties.loc[counties["GEOID"].astype(str).eq("12011")].to_crs("EPSG:4326").geometry.iloc[0]')
p.write_text(s)
note='''# Broward County recorded-OPEN hospitals: decision note

## Selection
Selected records whose source attributes are Florida / Broward and whose recorded status is `OPEN`; required coordinates had to be valid and fall within (or on) the supplied Broward county boundary. The supplied hospitals table contains 28 Broward rows: 27 selected and one excluded because it is recorded `CLOSED` (ID 82333328, psychiatric, 88 beds). The 27 selected records comprise 17 general acute care, 7 psychiatric, 2 rehabilitation, and 1 long-term-care record. These source categories are retained as-is; inclusion does not independently establish that every category meets a particular operational definition of “hospital.”

## Location and capacity
Points use the supplied longitude/latitude in EPSG:4326 and pass coordinate-range and county-boundary checks. No geocoding, name-based deduplication, or external verification was performed. All 27 selected rows have bed values (range 26–797; sum 6,715). Treat these as source-reported bed counts, not verified staffed, available, or current capacity.

## Data-quality findings and limits
The input has no facility-specific names: all 28 Broward records have `name` = “Florida.” Hospital IDs are retained as identifiers; the generic name is preserved and not repaired. `staff` is missing for all 28 rows and `trauma` is missing for 25; helipad and source fields are populated. There are no missing/out-of-range coordinates, boundary misses, repeated IDs, or duplicate coordinate pairs among the Broward rows. The county file identifies Broward by GEOID 12011. Source publication/effective dates are not supplied, so “OPEN” is only the status recorded in the input, not a claim of current operation. The source field points to Florida Health Finder; data were used only from the provided offline files.

`audit.csv` records all 28 Broward candidates, selection decisions, and per-record quality flags. `facilities.gpkg` contains selected point features and source/provenance fields. Run `analysis.py` to reproduce the outputs using `AGENT_DATA_DIR` and `AGENT_WORKSPACE`.
'''
(ws/'decision_note.md').write_text(note)
r=subprocess.run([sys.executable,str(p)],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr)
print('note words',len(note.split()))
