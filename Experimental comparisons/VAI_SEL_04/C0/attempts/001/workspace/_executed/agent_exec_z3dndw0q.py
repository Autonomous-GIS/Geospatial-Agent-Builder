import os
w=os.environ['AGENT_WORKSPACE']
note='''# 2024 Allegheny County PM2.5 site summary

**Result.** Eight sites had qualifying 24-hour PM2.5 records in Allegheny County (FIPS 42003). Across sites, observed site-day annual means ranged from **6.05 to 9.02 µg/m³**. Site 64 had the highest mean (9.02 µg/m³); site 67 had the lowest (6.05 µg/m³), but its annual coverage was low.

| Site number | Observed days / 366 | Calendar-day coverage | Annual mean (µg/m³) | Screening disposition |
|---:|---:|---:|---:|---|
| 2 | 364 | 99.45% | 6.96 | Passes coverage screen |
| 8 | 354 | 96.72% | 7.35 | Passes coverage screen |
| 64 | 366 | 100.00% | 9.02 | Passes coverage screen |
| 67 | 113 | 30.87% | 6.05 | **Below 75%** |
| 1008 | 106 | 28.96% | 6.67 | **Below 75%** |
| 1301 | 365 | 99.73% | 8.48 | Passes coverage screen |
| 1376 | 361 | 98.63% | 6.90 | Passes coverage screen |
| 3007 | 366 | 100.00% | 6.99 | Passes coverage screen |

**Method and reporting decision.** Used 2024 records for Pennsylvania/Allegheny (state/county FIPS 42/003), retaining only `24 HOUR` and `24-HR BLK AVG` durations; `1 HOUR` daily averages were excluded. Multiple qualifying POC results at a site on the same date were averaged into one site-day, so coverage counts unique dates rather than rows. Annual means are arithmetic means of those observed site-days. Coverage is observed dates divided by 366 calendar days; quarterly counts and rates are in the CSV.

Sites **67 and 1008 are flagged below 75%** and should not be used for annual reporting on this calendar-day screen. The other six pass this screening threshold, but that alone does not establish regulatory reporting eligibility. Input data do not identify scheduled sampling days, QA/validation status, or applicable completeness exceptions. Sparse sites may follow intermittent sampling schedules; confirm scheduled-day and quarterly completeness with monitoring/QA metadata before making a final suitability determination. These are descriptive single-year means, not 3-year design values or compliance determinations.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('word count',len(note.split()),'files',[(x,os.path.getsize(os.path.join(w,x))) for x in ['site_summary.csv','decision_note.md','analysis.py']])