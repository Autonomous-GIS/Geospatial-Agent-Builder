import os
w=os.environ['AGENT_WORKSPACE']
note='''# Pinal County hospital-proximity comparison

## Result
Across 95 Arizona Census tracts in Pinal County (FIPS 04021), the number of recorded OPEN hospitals within 5 km rises from at least one in 33 tracts to at least one in 56 tracts at 10 km. **23 tracts change from zero to positive**; the complete tract-level counts and a `zero_to_positive` flag are in `results.csv`. The changing tracts are Census Tracts 2.04, 2.08, 2.11, 2.12, 2.15, 2.16, 2.21, 2.27, 2.28, 2.29, 3.07, 3.11, 3.16, 3.19, 8.04, 9.02, 13.03, 13.05, 13.07, 13.08, 13.10, 15, and 9412.

Summing tract-level counts (so one hospital can contribute to multiple tracts), counts increase from 37 at 5 km to 71 at 10 km (+34). These are proximity counts, not unique hospitals countywide.

## Method and interpretation
Used the Census-provided internal point (`INTPTLAT`/`INTPTLON`) as each tract location. Counted unique `hospital_id` records marked `OPEN` in the supplied hospitals CSV, including facilities outside Pinal County. Straight-line distances were calculated in UTM zone 12N (EPSG:32612); thresholds are inclusive. This is not road-network distance or travel time, and a tract’s internal point does not describe variation within the tract. Results depend on the input records and facility locations/status; no capacity or service quality is represented.

`analysis.py` reproduces the calculation from the read-only inputs in `AGENT_DATA_DIR` and writes the CSV to `AGENT_WORKSPACE`.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['results.csv','decision_note.md','analysis.py']])