from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note — 2024 Pennsylvania PM₂.₅ site map

**Result: validated with an explicit daily-record deduplication rule.** The supplied file yields 40,693 Pennsylvania 2024 rows, 50 distinct county/site-number locations (82 site/POC combinations), across 32 of 67 counties. Each site has one stable coordinate in the observations. All 50 points fall within the Pennsylvania county polygon matching their reported county FIPS; no location, site-count, or county-assignment discrepancy was found.

The plotted value is the **arithmetic mean of observed site-day means** (µg/m³), not a county mean. To avoid counting paired records twice, for each site/POC/date I keep `1 HOUR` in preference to the paired `24-HR BLK AVG`; unpaired records, including `24 HOUR`, are retained. POC readings are averaged within each site/date, then observed days are averaged equally. This reduces 40,693 rows to 21,347 unique site/POC-days and 17,160 site-days. An independent recomputation agrees with every CSV site mean within 0.000001 µg/m³. Site means range from 4.97 to 10.10 µg/m³; observed coverage ranges from 106 to 366 days. `map_data.csv` contains the plotted coordinates, reported and spatially matched county codes, counts, and summary statistics.

**Geographic limits:** dots are monitoring locations, not county-wide samples. Coverage is uneven and sparse (32 counties, with metropolitan clusters); no interpolation or population weighting was applied. A site mean cannot establish conditions between monitors or personal exposure. Annual means use available observations only (no completeness qualification), and POCs/durations represent different monitoring series. County boundaries provide orientation, not exposure zones. The plotted geography is validated against the supplied GeoJSON, not independently surveyed coordinates.
'''
(ws/'decision_note.md').write_text(note)
print('words',len(note.split()))
import pandas as pd
from PIL import Image
print('files',[(n,(ws/n).stat().st_size) for n in ['map.png','map_data.csv','decision_note.md','analysis.py']])
print('image',Image.open(ws/'map.png').size)
d=pd.read_csv(ws/'map_data.csv')
print('csv rows',len(d),'columns',d.columns.tolist(),'match',d.county_match.all(),'missing',d.isna().sum().sum())