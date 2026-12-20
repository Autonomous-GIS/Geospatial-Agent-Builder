from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'analysis.py'; s=p.read_text(); s=s.replace('axins.set_xticks([]); axins.set_yticks([])','axins.set_xticks([]); axins.set_yticks([])\naxins.set_xlabel(""); axins.set_ylabel("")')
p.write_text(s)
note='''# Decision note — 2024 PM₂.₅ observation completeness

**Result.** Five King County sites occur in the supplied 2023–24 PM₂.₅ record. Four sites are in the **≥75%** class (Sites 30, 57, 69, 80; 346–358 of 366 days, or 94.5–97.8%). Site 2004 is in **<25%** with no qualifying 2024 daily records. No site falls in **25–under 75%**. Site 2004 is retained because it appears in the source inventory but has no 2024 readings; its zero indicates no qualifying records in this file, not confirmed operation or a formal equipment outage.

**Definition.** Completeness is the number of unique 2024 local calendar dates with a numeric PM₂.₅ result recorded at the site divided by 366 (2024 was a leap year). I counted only `24 HOUR` and `24-HR BLK AVG` records; `1 HOUR` rows were not treated as daily observations. Dates are unioned across a site's POCs, so duplicate POC/duration entries on one date count once. Classes follow the requested cutoffs: below 25%; 25% to under 75%; and at least 75%.

**Scope and limitations.** Site inventory is derived from King County records in the supplied file across 2023–24, grouped by state/county/site number. This preserves the historical site with zero 2024 records but is not an authoritative active-site roster. No monitor-type or formal QA/QC flag is supplied; numeric daily-duration records are counted as recorded, without independent validation. Thus the map summarizes source-record completeness, not regulatory completeness, air quality, or site operating status. Main-map dots are shown in county context; the inset labels locations and site IDs. The sites are clustered, so the inset is provided for legibility.

**Reproduction.** Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set. The script reads `pm25_daily.csv` and `counties.geojson`, writes `map.png` and `map_data.csv`, and uses EPSG:32610 for map display.
'''
(w/'decision_note.md').write_text(note)
print('word count',len(note.split()))