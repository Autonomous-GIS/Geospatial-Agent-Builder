import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'analysis.py'; s=p.read_text().replace('"daily_records_2024": len(g),','"record_rows_2024": len(g),').replace('result["daily_records_2024"].sum()','result["record_rows_2024"].sum()');p.write_text(s)
n=ws/'decision_note.md'; note='''# 2024 Travis County PM2.5 site inventory

## Result
The supplied 2024 extract contains **3 recorded site IDs** in Travis County and **3 site–POC assignments** (POC values 1, 4, and 2; POC is site-specific). The site ID—not the POC—is the operational proxy for one physical monitoring location. There are 2,151 measurement rows in the extract. Travis County scope was checked by both state/county FIPS (48/453) and point-in-polygon against GEOID 48453; all 2,151 records passing either test also passed the other. Site IDs preserve leading zeros.

| Recorded site ID | POC | Extract rows | Coordinates (lat, lon) | Rounded to 4 decimals |
|---|---:|---:|---|---|
| 48-453-0014 | 1 | 720 | 30.354934, -97.761737 | 30.3549, -97.7617 |
| 48-453-0021 | 4 | 732 | 30.263207, -97.712885 | 30.2632, -97.7129 |
| 48-453-1068 | 2 | 699 | 30.353840, -97.691587 | 30.3538, -97.6916 |

## Identity comparison and limits
No discrepancy was found: each recorded site ID has exactly one coordinate key after rounding to four decimal places, and no rounded coordinate key is shared by different site IDs. Both grouping methods therefore yield three groups for this extract. The source contains both `1 HOUR` and `24-HR BLK AVG` sample-duration labels; row counts are extract-row counts, not counts of unique site-days. This is a consistency check, not independent proof of physical-site continuity or registry adjudication; no site names, histories, positional-accuracy metadata, or authoritative identity crosswalk were supplied. The analysis assumes CSV latitude/longitude values are geographic coordinates compatible with the supplied CRS84 county polygon; the CSV has no explicit CRS metadata. County selection required both FIPS and polygon agreement. POC and sample-duration values are retained as context, not used to split sites.

`results.csv` is the site-level inventory/comparison; `analysis.py` reproduces it from the read-only inputs. Discrepancy flags indicate record-key inconsistencies only, not confirmed physical merges or splits.
'''; n.write_text(note)
