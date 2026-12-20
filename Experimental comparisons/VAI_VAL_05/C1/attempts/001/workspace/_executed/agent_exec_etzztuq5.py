import os
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); f=ws/'analysis.py'; s=f.read_text()
s=s.replace("add('summary','2024 unique physical site-days',int(site_summary.site_days_2024.sum()),'site-days',\n    'Sum of unique dates at each physical location, across POCs.')", "add('summary','2024 unique physical-location dates with a record',int(site_summary.site_days_2024.sum()),'location-dates',\n    'Sum of distinct local dates across POCs; a record on a date does not establish 24-hour completeness.')")
s=s.replace("('Unique 2024 dates','site_days_2024','days','Unique local dates across POCs.'),\n        ('Annual day coverage','coverage_pct','percent','Unique dates / 366 calendar days.'),", "('Unique 2024 local dates with a record','site_days_2024','dates','Distinct local dates across POCs.'),\n        ('Calendar-date presence','coverage_pct','percent','Dates with >=1 record / 366; not 24-hour completeness; sample_duration varies.'),")
s=s.replace("'site days:',site_summary", "'site dates:',site_summary")
f.write_text(s)
nf=ws/'decision_note.md'; note=nf.read_text()
note=note.replace("The supplied PM2.5 file contains 2,991 2024 records, but these represent four physical locations (site numbers 30, 57, 69 and 80), not 2,991 independent sites or site-days. Each location has 351–361 distinct observed dates (95.9–98.6% of leap-year days); multiple POCs can contribute records at one location. All four sites fall in different, populated tracts and sample developed-class land-cover pixels.", "The supplied PM2.5 file contains 2,991 2024 records with nonmissing values in one reported unit, but these represent four physical locations (site numbers 30, 57, 69 and 80), not 2,991 independent sites or location-dates. Each location has a record on 351–361 distinct dates (95.9–98.6% of leap-year dates); multiple POCs can contribute records at one location. Sample durations vary, so date presence does not establish full 24-hour completeness. All four sites fall in different, populated tracts and sample developed-class land-cover pixels.")
nf.write_text(note)
print('words',len(note.split()))
